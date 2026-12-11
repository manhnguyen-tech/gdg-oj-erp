"""Gợi ý nhận xét sau buổi học: truy xuất dữ liệu học sinh + bộ tiêu chí (RAG), rồi nhờ Gemini viết bản nháp."""
import json
import os
import re
from datetime import timedelta
from functools import lru_cache
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from .access import allow, lessons_for, marks_for
from .models import Attendance, LessonFeedback, TUTOR
from .oj import OJError
from .practice import chart, student_activity

RUBRIC = Path(__file__).with_name("feedback_rubric.md")
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
# Measured on 11/12/2026: gemini-3.5-flash answered in about 2 seconds; gemini-3.8-flash took over 75 seconds
# for the same request, and gemini-2.5-flash is no longer offered to new keys.
DEFAULT_MODEL = "gemini-3.5-flash"
TIMEOUT = 30
CRITERIA = {
    "homework": "Hoàn thành bài tập về nhà",
    "practice": "Tần suất luyện tập",
    "progress": "Tiến bộ theo thời gian",
    "attendance": "Điểm danh",
    "contest": "Điểm contest OJ",
    "history": "Nhận xét cũ của gia sư",
}
LEVELS = {"good": "Tốt", "ok": "Đạt", "weak": "Cần cố gắng", "has": "Có", "none": "Chưa có dữ liệu"}
ALL_WORK = {"classwork", "homework", "independent"}
LINES = ("achievement", "difficulty", "next_step")


class FeedbackError(Exception):
    pass


def _ratio_level(value, good, ok):
    return "good" if value >= good else "ok" if value >= ok else "weak"


def _attendance(lesson, student):
    mark = Attendance.objects.filter(lesson=lesson, student=student).first()
    recent = list(Attendance.objects.filter(
        student=student, lesson__cancelled_at__isnull=True, lesson__date__lte=lesson.date,
    ).exclude(status=Attendance.PENDING).order_by("-lesson__date", "-lesson__start")[:8]
        .values_list("status", flat=True))
    if not recent:
        return {"level": "none", "text": "Chưa có buổi nào được điểm danh."}
    present = sum(status == Attendance.PRESENT for status in recent)
    rate = present / len(recent)
    current = mark.get_status_display() if mark else "Không có trong danh sách"
    level = _ratio_level(rate, 0.9, 0.7)
    if mark and mark.status != Attendance.PRESENT:
        level = "weak"
    return {"level": level, "text": f"Buổi này: {current}. Có mặt {present}/{len(recent)} buổi gần nhất.",
            "present": present, "total": len(recent)}


def _contest(lesson, student):
    account = getattr(student, "oj_account", None)
    links = list(lesson.oj_contests.filter(visible=True).order_by("category", "pk"))
    if not account or not links:
        return {"level": "none", "text": "Chưa có bảng điểm contest của buổi này."}
    parts, attempted, problems = [], 0, 0
    for link in links:
        row = link.scores.get(str(account.profile_id))
        label = f"{link.get_category_display()} – {link.name}"
        problems += len(link.problems)
        if not isinstance(row, dict):
            parts.append(f"{label}: chưa tham gia")
            continue
        tried = sum(cell["attempts"] > 0 for cell in row["problems"])
        attempted += tried
        total = "bị loại" if row["total"] == "dq" else f"{row['total']:g} điểm"
        untried = [name for name, cell in zip(link.problems, row["problems"]) if cell["attempts"] == 0]
        parts.append(f"{label}: {total}, đã thử {tried}/{len(link.problems)} bài"
                     + (f" (chưa thử: {', '.join(untried)})" if untried else ""))
    level = "none" if not problems else _ratio_level(attempted / problems, 1, 0.5)
    return {"level": level, "text": "; ".join(parts) + ".", "attempted": attempted, "problems": problems}


def _oj_criteria(student, today):
    account = getattr(student, "oj_account", None)
    if not account:
        missing = {"level": "none", "text": "Con chưa ghép tài khoản OJ."}
        return {key: dict(missing) for key in ("homework", "practice", "progress")}, False
    try:
        rows, partial, homework = student_activity(student, account, today - timedelta(days=55), today)
    except OJError:
        missing = {"level": "none", "text": "Chưa đọc được lịch sử luyện bài từ OJ."}
        return {key: dict(missing) for key in ("homework", "practice", "progress")}, True

    result = {}
    if homework and homework[1]:
        done, given = homework
        result["homework"] = {"level": _ratio_level(done / given, 0.8, 0.5),
                              "text": f"Làm đúng {done}/{given} bài về nhà được giao trong 8 tuần.",
                              "done": done, "given": given}
    else:
        result["homework"] = {"level": "none", "text": "Chưa có bài về nhà để tính."}

    def window(first_day, last_day):
        # chart() does not filter rows by date itself, so keep only the rows inside the window.
        inside = [row for row in rows if first_day <= row[0] <= last_day]
        return chart(inside, "custom", first_day, last_day, ALL_WORK)

    days = window(today - timedelta(days=13), today)["days"]
    result["practice"] = {"level": _ratio_level(days, 5, 2), "text": f"Luyện bài {days}/14 ngày gần nhất.",
                          "days": days}

    now = window(today - timedelta(days=27), today)
    before = window(today - timedelta(days=55), today - timedelta(days=28))
    if not now["total"] and not before["total"]:
        result["progress"] = {"level": "none", "text": "Chưa có bài luyện trong 8 tuần để so sánh."}
    else:
        level = "good" if now["solved"] > before["solved"] else "ok" if now["solved"] == before["solved"] else "weak"
        result["progress"] = {"level": level, "solved_recent": now["solved"], "solved_before": before["solved"],
                              "text": f"Làm đúng {now['solved']} bài trong 4 tuần gần nhất, "
                                      f"so với {before['solved']} bài ở 4 tuần trước đó."}
    return result, partial


def _history(lesson, student):
    notes = []
    for item in LessonFeedback.objects.filter(student=student, published_at__isnull=False).exclude(
            lesson=lesson).select_related("lesson")[:3]:
        lines = " ".join(filter(None, [item.achievement, item.difficulty, item.next_step, item.tutor_note]))
        notes.append(f"Buổi {item.lesson.date:%d/%m}: {lines}")
    monthly = student.monthly_feedback.exclude(achievement="", tutor_note="").order_by("-month", "-pk").first()
    if monthly:
        lines = " ".join(filter(None, [monthly.achievement, monthly.difficulty, monthly.next_step, monthly.tutor_note]))
        notes.append(f"Tháng {monthly.month:%m/%Y}: {lines}")
    if not notes:
        return {"level": "none", "text": "Chưa có nhận xét cũ."}
    return {"level": "has", "text": " | ".join(notes)[:1500]}


def collect_evidence(lesson, student, today=None):
    """Truy xuất số liệu của sáu tiêu chí cho một học sinh sau một buổi học."""
    today = today or timezone.localdate()
    oj, partial = _oj_criteria(student, today)
    evidence = {
        "homework": oj["homework"], "practice": oj["practice"], "progress": oj["progress"],
        "attendance": _attendance(lesson, student), "contest": _contest(lesson, student),
        "history": _history(lesson, student),
    }
    for key, item in evidence.items():
        item["label"] = CRITERIA[key]
        item["level_label"] = LEVELS[item["level"]]
    return {"criteria": evidence, "partial": partial}


@lru_cache(maxsize=4)
def _rubric(mtime):
    sections, criterion, level = {}, None, None
    for line in RUBRIC.read_text(encoding="utf-8").splitlines():
        head = re.match(r"^(#{2,3}) (\w+)", line)
        if head and head.group(1) == "##":
            criterion, level = head.group(2), None
        elif head and criterion:
            level = head.group(2)
            sections[(criterion, level)] = []
        elif criterion and level and line.strip():
            sections[(criterion, level)].append(line.strip())
    return {key: " ".join(lines) for key, lines in sections.items()}


def retrieve_rubric(evidence):
    """Lấy đúng đoạn tiêu chí ứng với mức mà số liệu của từng tiêu chí rơi vào."""
    rubric = _rubric(RUBRIC.stat().st_mtime)
    return {key: rubric.get((key, item["level"]), "") for key, item in evidence["criteria"].items()}


def _anonymize(text, student):
    # Full name first, then the given name (last word), as whole words and case-sensitive so that
    # ordinary Vietnamese words such as "an" are left alone.
    for word in sorted({student.name.strip(), *student.name.split()[-1:]}, key=len, reverse=True):
        if len(word) > 1:
            text = re.sub(rf"(?<!\w){re.escape(word)}(?!\w)", "con", text)
    if student.phone:
        text = text.replace(student.phone, "")
    if student.email:
        text = text.replace(student.email, "")
    return text


SYSTEM = (
    "Bạn là trợ lý viết bản nháp nhận xét của gia sư lập trình gửi phụ huynh sau một buổi học. "
    "Viết tiếng Việt, gọi học sinh là \"con\", giọng ấm áp, cụ thể, tôn trọng. "
    "Chỉ dùng số liệu và tiêu chí được cung cấp; không bịa số liệu, không suy đoán thái độ hay hoàn cảnh gia đình. "
    "Chỉ nói con tiến bộ hoặc đã khắc phục chỗ vướng cũ khi số liệu cho thấy trực tiếp điều đó; "
    "điểm của một buổi chưa đủ để kết luận con tiến bộ. "
    "Không xưng thầy, cô hay em; khi cần nhắc người dạy thì gọi là \"gia sư\". "
    "Tiêu chí ở mức \"Chưa có dữ liệu\" thì bỏ qua, không nhắc tới. "
    "Trả về JSON với bốn trường: achievement (con đã làm được gì), difficulty (con còn vướng ở đâu), "
    "next_step (trước buổi tới con cần làm gì) — mỗi trường một câu, tối đa 200 ký tự; "
    "note (tối đa 3 câu nhận xét thêm cho phụ huynh)."
)


def build_prompt(lesson, student, evidence):
    rubric = retrieve_rubric(evidence)
    lines = [f"Buổi học ngày {lesson.date:%d/%m/%Y}" + (f", nội dung: {lesson.topic}." if lesson.topic else ".")]
    for key, item in evidence["criteria"].items():
        lines.append(f"- {item['label']} [{item['level_label']}]: {item['text']}")
        if rubric[key]:
            lines.append(f"  Hướng dẫn của trung tâm: {rubric[key]}")
    if evidence["partial"]:
        lines.append("Lưu ý: dữ liệu OJ chưa đầy đủ, hãy viết thận trọng.")
    return _anonymize("\n".join(lines), student)


def read_env_file(path):
    """Đọc các dòng KEY=VALUE trong tệp .env, bỏ qua dòng trống, chú thích và giá trị trống."""
    try:
        raw = Path(path).read_bytes()
    except OSError:
        return {}
    # Notepad and PowerShell on Windows may save UTF-8 with a BOM, or UTF-16.
    text = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8-sig", "replace")
    values = {}
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("export "):
            line = line[len("export "):].strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = (part.strip() for part in line.split("=", 1))
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1].strip()
        if key and value:
            values[key] = value
    return values


def config(name, default=""):
    """Biến môi trường được ưu tiên. Nếu không có, đọc lại tệp .env mỗi lần để khỏi phải khởi động lại ERP."""
    return os.environ.get(name, "").strip() or read_env_file(settings.ENV_FILE).get(name, default)


def api_key():
    return config("GEMINI_API_KEY")


def _http_error_message(error, model):
    """Turn a Gemini HTTP error into a concrete next step for the tutor."""
    reasons, message = [], ""
    try:
        detail = json.loads(error.read() or b"{}").get("error", {})
        reasons.append(detail.get("status", ""))
        reasons += [item.get("reason", "") for item in detail.get("details", []) if isinstance(item, dict)]
        message = str(detail.get("message", ""))[:200]
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    google = f" Google báo: {message}" if message else ""
    if "API_KEY_INVALID" in reasons or error.code == 401:
        # Since mid-2026 AI Studio issues keys that start with "AQ."; older keys start with "AIza".
        return ("Khóa Gemini không hợp lệ. Chép lại khóa trong Google AI Studio bằng nút sao chép, dán vào dòng "
                "GEMINI_API_KEY trong tệp .env, không để ký tự thừa phía trước (khóa mới bắt đầu bằng AQ.), rồi thử lại.")
    if error.code == 403:
        return "Khóa Gemini chưa được phép dùng Gemini API. Kiểm tra khóa và dự án trong Google AI Studio."
    if error.code == 404:
        return f"Không tìm thấy mô hình {model}. Kiểm tra dòng GDG_GEMINI_MODEL trong tệp .env.{google}"
    if error.code == 429:
        return "Đã hết hạn mức Gemini. Vui lòng thử lại sau."
    if error.code == 400:
        return f"Gemini từ chối yêu cầu. Kiểm tra khóa API và tên mô hình.{google}"
    return "Gemini đang gặp lỗi. Vui lòng thử lại sau."


def ask_gemini(prompt):
    key = api_key()
    if not key:
        raise FeedbackError("Chưa cấu hình khóa Gemini (GEMINI_API_KEY trong tệp .env). Bạn vẫn có thể tự viết nhận xét.")
    model = config("GDG_GEMINI_MODEL", DEFAULT_MODEL)
    text = {"type": "STRING"}
    body = {
        "systemInstruction": {"parts": [{"text": SYSTEM}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            # Thinking tokens count toward maxOutputTokens: with 800 the JSON came back cut off (11/12/2026).
            # A low thinking level keeps the draft at about 2 seconds instead of 8.
            "temperature": 0.4, "maxOutputTokens": 4096, "thinkingConfig": {"thinkingLevel": "low"},
            "responseMimeType": "application/json",
            "responseSchema": {"type": "OBJECT", "required": [*LINES, "note"],
                               "properties": {name: text for name in (*LINES, "note")}},
        },
    }
    request = Request(GEMINI_URL.format(model=quote(model, safe="-._")), data=json.dumps(body).encode(),
                      headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urlopen(request, timeout=TIMEOUT) as response:
            data = json.load(response)
        candidate = data["candidates"][0]
        if candidate.get("finishReason") == "MAX_TOKENS":
            raise FeedbackError("Gemini dừng trước khi viết xong bản nháp. Vui lòng thử lại.")
        draft = json.loads("".join(part.get("text", "") for part in candidate["content"]["parts"]
                                   if not part.get("thought")))
    except HTTPError as error:
        raise FeedbackError(_http_error_message(error, model)) from error
    except (OSError, HTTPException) as error:
        if isinstance(error, TimeoutError) or isinstance(getattr(error, "reason", None), TimeoutError):
            raise FeedbackError(f"Gemini trả lời quá lâu (hơn {TIMEOUT} giây). Thử lại, hoặc đổi GDG_GEMINI_MODEL "
                                "trong tệp .env sang mô hình nhanh hơn.") from error
        raise FeedbackError("Chưa kết nối được Gemini. Kiểm tra mạng rồi thử lại.") from error
    except (ValueError, KeyError, IndexError, TypeError, AttributeError) as error:
        raise FeedbackError("Gemini trả về nội dung không hợp lệ. Vui lòng thử lại.") from error
    if not isinstance(draft, dict) or not all(isinstance(draft.get(k), str) for k in (*LINES, "note")):
        raise FeedbackError("Gemini trả về nội dung không hợp lệ. Vui lòng thử lại.")
    result = {k: draft[k].strip()[:240] for k in LINES}
    result["tutor_note"] = draft["note"].strip()[:2000]
    return result


@allow("admin", TUTOR)
def lesson_feedback(request, pk, student_id):
    lesson = get_object_or_404(lessons_for(request.user).select_related("classroom"), pk=pk)
    mark = get_object_or_404(marks_for(request.user).filter(lesson=lesson).select_related("student"),
                             student_id=student_id)
    if lesson.cancelled_at or mark.status == Attendance.PENDING:
        raise PermissionDenied
    student = mark.student
    record = LessonFeedback.objects.filter(lesson=lesson, student=student).first()
    evidence = collect_evidence(lesson, student)
    data = request.POST if request.method == "POST" else {}
    fields = {k: data.get(k, getattr(record, k, "")).strip() for k in (*LINES, "tutor_note")}
    ai_used = data.get("ai_used") == "1" or bool(record and record.ai_used)
    error, saved = "", ""
    action = data.get("action")
    if action == "generate":
        try:
            fields = ask_gemini(build_prompt(lesson, student, evidence))
            ai_used = True
        except FeedbackError as exc:
            error = str(exc)
    elif action in ("save", "publish"):
        if any(len(fields[k]) > 240 for k in LINES) or len(fields["tutor_note"]) > 2000:
            error = "Mỗi dòng tối đa 240 ký tự, nhận xét thêm tối đa 2.000 ký tự."
        elif action == "publish" and not all(fields[k] for k in LINES):
            error = "Hãy điền đủ ba dòng trước khi gửi phụ huynh."
        elif not any(fields.values()):
            error = "Hãy nhập nội dung trước khi lưu."
        else:
            record = record or LessonFeedback(lesson=lesson, student=student)
            for key, value in fields.items():
                setattr(record, key, value)
            record.author = request.user
            record.evidence = evidence
            record.ai_used = ai_used
            if action == "publish" and not record.published_at:
                record.published_at = timezone.now()
            record.save()
            saved = "Đã gửi nhận xét cho phụ huynh." if record.published_at else "Đã lưu bản nháp."
    elif request.method == "POST":
        error = "Thao tác không hợp lệ."
    return render(request, "lesson_feedback.html", {
        "title": "Nhận xét sau buổi học", "lesson": lesson, "student": student, "mark": mark,
        "evidence": evidence, "fields": fields, "ai_used": ai_used, "record": record,
        "error": error, "saved": saved, "has_key": bool(api_key()),
    }, status=400 if error and action != "generate" else 200)

