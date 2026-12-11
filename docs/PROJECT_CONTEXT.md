# Ngữ cảnh dự án GDG

## Mục tiêu và quyết định đã thống nhất

GDG là demo hackathon kết hợp một hệ thống chấm bài lập trình và một hệ thống vận hành lớp học. Xây chắc OJ và nghiệp vụ ERP cơ bản trước, rồi nối dữ liệu để gia sư xem kết quả học sinh và phụ huynh theo dõi việc luyện bài. DS, ML và AI nằm ngoài phần nền móng hiện tại.

- **GDG OJ** dựa trên DMOJ, gồm website, bridge và worker chấm độc lập. Contest khởi động `gdgkhoidong` có bài `gdgden`. Lượt chấm dùng Python 3 hoặc C++17 khi bài cho phép và worker có runtime tương ứng.
- **GDG ERP** dùng Django và SQLite. Luồng chính gồm hồ sơ học sinh, phụ huynh, gia sư, ghi danh, xếp lịch, điểm danh, học phí, thu tiền và thù lao. Buổi đã điểm danh giữ danh sách và đơn giá tại thời điểm ghi nhận. Có mặt và vắng không phép được tính học phí. Đối soát theo kỳ, lưu riêng điều chỉnh sau khi chốt.
- **ERP ↔ OJ** liên kết một hồ sơ học sinh ERP với một hồ sơ OJ. Cùng một buổi có thể gắn nhiều contest trong từng mục Trên lớp, Bài tập về nhà và Khác. Điểm và lượt nộp đến từ OJ. ERP có thể đồng bộ ngay hoặc chạy nền, giữ bản đọc thành công gần nhất khi mất kết nối và nhận cả điểm giảm sau khi OJ chấm lại.
- **Contest riêng tư** dùng tài khoản đọc OJ theo từng lớp ERP. Bảng điểm yêu cầu quyền `View contest scoreboard`. Đọc lượt nộp cho báo cáo yêu cầu thêm `View contest submissions`. Thiết lập token cục bộ theo [hướng dẫn ERP](../erp/README.md#cấp-quyền-cho-contest-riêng-tư).
- **Báo cáo luyện bài** có tuần, tháng và toàn bộ lịch sử theo giờ Việt Nam. Mặc định tính bài tự chọn ngoài giờ và BTVN. Một bài chỉ được tính một lần trong kỳ. OJ phải chấm chính thức và cho đủ điểm thì mới tính là đúng.
- **Lịch gia sư và nhận xét** có luồng xếp lịch hàng tuần, phát hiện trùng và hủy buổi. Báo cáo học sinh có điểm danh theo tháng và nhận xét tháng do gia sư công bố. Xem các trường hợp đã kiểm tra trong `erp/center/test_tutor_schedule.py` và `erp/center/test_practice.py`.
- **Nhận xét sau buổi học bằng Gemini** do nhóm yêu cầu ngày 11/12/2026. Gia sư nhận bản nháp cho từng học sinh sau buổi đã điểm danh. Bản nháp dựa trên sáu tiêu chí: hoàn thành BTVN (8 tuần), tần suất luyện (14 ngày), tiến bộ (4 tuần gần nhất so với 4 tuần trước), điểm danh (buổi này và 8 buổi gần nhất), contest OJ của buổi và nhận xét cũ. RAG truy xuất số liệu có cấu trúc từ ERP/OJ và đoạn tiêu chí theo mức trong `erp/center/feedback_rubric.md`, không dùng vector DB. Gemini chỉ viết nháp, gia sư sửa rồi mới gửi. Prompt thay họ tên bằng "con" và không gửi số điện thoại hay email. Nhận xét tháng và nút Ollama cũ giữ nguyên.
- **Học sinh giả trên Supabase** được tạo ngày 11/12/2026 trong dự án Supabase mà `.env` trỏ tới. Có hai bảng: `public.students` (30 em, 10 em mỗi lớp Python cơ bản, C++ nâng cao và Thuật toán thi HSG) và `public.student_progress` (số liệu 6 tiêu chí tại mốc 11/12/2026, gồm 10 em giỏi, 12 em trung bình và 8 em đang gặp khó). Mọi dòng có `is_demo = true`. Số điện thoại từ `0900000001` tới `0900000030`, email dùng `@example.com`. Hai bảng bật RLS và không cấp quyền cho `anon`/`authenticated`. Đã kiểm chứng qua Data API: đọc bằng khóa bí mật được 30/30 dòng ở mỗi bảng, đọc bằng khóa publishable bị từ chối với lỗi `42501`. File chạy là `supabase/fake_students.sql`, dán vào SQL Editor. File này được sinh lại y hệt bằng `supabase/make_fake_students.py`. ERP vẫn dùng SQLite và chưa đọc hai bảng này. Lúc tạo dữ liệu, mật khẩu trong `DATABASE_URL` bị từ chối nên SQL được chạy bằng Dashboard. Mật khẩu đã được đặt lại ngày 11/12/2026. Kết nối bằng `DATABASE_URL` (session pooler, cổng 5432, thư viện `psycopg`) đã được xác nhận. Kiểm tra bằng SQL cho kết quả: mỗi bảng 30 dòng, RLS bật, chưa có policy, `anon` và `authenticated` không có quyền SELECT, không có dòng số liệu nào lệch học sinh. Kết nối Supabase của Claude chỉ thấy một dự án khác ("manhnguyen-tech's Project"), nên thao tác với dự án này phải đi qua `DATABASE_URL` hoặc Dashboard.
- **ERP chạy trên Supabase**, quyết định ngày 11/12/2026. Khi `.env` có `DATABASE_URL`, ERP dùng Postgres của Supabase thay cho SQLite, để sửa trên Supabase thì web đổi theo.
  - Bảng của ERP nằm trong schema `erp`, không mở qua Data API, nên `auth_user` cũng không bị lộ. Cấu hình ở `erp/config/database.py`, dùng session pooler cổng 5432, `sslmode=require` và giữ kết nối 60 giây.
  - Lệnh `localerp` tạo schema, chạy migrate, rồi bật RLS và thu quyền `anon`/`authenticated` (`erp/center/postgres.py`). Thư mục trạng thái của bản này là `.local/erp-supabase/`.
  - Bộ kiểm thử luôn dùng SQLite. Bản demo đặt `DATABASE_URL` rỗng nên vẫn dùng SQLite.
  - Lệnh `import_fake_students` nhập 30 học sinh từ `public.students` vào ERP, đi qua `create_lessons` có sẵn. Mỗi lớp có 8 buổi đã điểm danh khớp số liệu và 1 buổi sắp tới. Nhận xét cũ trở thành nhận xét tháng 11. Bảng gốc được ghi chú là ERP không đọc.
  - Kết quả kiểm tra: 26 bảng `erp` đều bật RLS, `anon` và `authenticated` không dùng được schema. Đọc bằng khóa publishable trả `PGRST205` và `PGRST106`. Đổi tên một học sinh trong `erp.center_person` thì trang Học sinh đổi theo, sau đó đã trả lại tên cũ. Mỗi trang tải mất 0,4–0,7 giây.
  - Phần luyện bài lấy từ OJ của 30 học sinh này vẫn trống, vì OJ chưa chạy và chưa ghép tài khoản.
- **Dữ liệu demo** dùng quy mô vừa đủ. Khi trình bày hồ sơ hư cấu hoặc dữ liệu từ bản chụp, ghi rõ nguồn và mốc thời gian. Kho 99 bài CSATOJ lấy từ danh mục ngày 28/10/2026. Mức A–F lấy từ nguồn, nhãn độ khó là giá trị quy đổi trong demo.

## Bản đồ mã nguồn

| Thành phần | Điểm bắt đầu |
| --- | --- |
| Cài OJ, quản lý dịch vụ và cấu hình MariaDB | `deploy/install.sh`, `deploy/local_settings.py` |
| Dữ liệu mẫu, đề và bộ test OJ | `deploy/seed.py`, `deploy/import_sample.py`, `data/problems/`, `data/csatoj-sample/` |
| Giao diện và API bổ sung của DMOJ | `ui/install.py`, `ui/gdg_urls.py`, `ui/gdg.css`, `deploy/gdg_catalog/` |
| Luồng ERP và phân quyền | `erp/config/urls.py`, `erp/center/models.py`, `erp/center/views.py`, `erp/center/access.py` |
| Lớp, lịch, học phí và đối soát | `erp/center/classroom_ops.py`, `erp/center/billing.py` |
| Ghép tài khoản, đọc điểm, báo cáo và nhận xét | `erp/center/oj.py`, `erp/center/oj_views.py`, `erp/center/practice.py` |
| Database Supabase, schema `erp`, nhập học sinh giả | `erp/config/database.py`, `erp/center/postgres.py`, `erp/center/management/commands/import_fake_students.py`, `supabase/` |
| Nhận xét sau buổi học, RAG và Gemini | `erp/center/feedback_ai.py`, `erp/center/feedback_rubric.md`, `erp/center/templates/lesson_feedback.html` |
| Theme chung và tài sản ERP | `erp/assets/gdg-theme.css`, `erp/assets/erp.css`, `erp/center/templates/` |

## Vận hành và kiểm tra

- Trên máy gốc, ERP ở `127.0.0.1:18766`. OJ ở `127.0.0.1:18765` qua chuyển tiếp tới Debian cổng `8000`. Lệnh `start-oj.ps1` dùng máy ảo QEMU đã được chuẩn bị riêng. Trên máy mới, cài Debian 12 theo README rồi tạo chuyển tiếp cổng. Điểm nối ERP nằm ở `erp/center/oj.py`.
- Hai bản ERP chạy trên cùng máy, ví dụ bản chính và bản khôi phục hoặc bản demo, dùng chung tên cookie. Trình duyệt không tách cookie theo cổng, nên đăng nhập bản này sẽ đăng xuất bản kia. Đã kiểm chứng ngày 11/12/2026. Hãy mở mỗi bản bằng một tên máy khác nhau, ví dụ `http://localhost:18766` và `http://127.0.0.1:18767`.
- `python erp/manage.py test center` chạy bộ kiểm tra ERP với cơ sở dữ liệu thử nghiệm. Dùng `GDG_ERP_STATE` để cô lập cả thư mục trạng thái khi chạy thử.
- `python verify_catalog.py` kiểm tra bộ lọc và catalog OJ. `python verify.py` gửi bài thật để kiểm tra worker và bảng điểm, nên chạy trên OJ thử nghiệm. Một lần kiểm tra trước bàn giao đã xác nhận 99 bài mẫu đạt AC. Kiểm tra lại khi thay runtime, bộ test hoặc cơ chế chấm.
- Sau khi sửa giao diện dùng chung, kiểm tra cả OJ và ERP trên desktop và mobile. OJ đồng bộ file trong `ui/` vào DMOJ qua `ui/install.py`. Bản Debian đang chạy và checkout có thể ở các trạng thái khác nhau, nên đối chiếu trước khi kết luận một thay đổi đã được triển khai.
- Snapshot bàn giao ngày 10/12/2026 lấy từ SQLite ERP tại workspace và MariaDB OJ trong máy ảo GDG. Dữ liệu riêng tư và quyền truy cập của môi trường mới cần được cấu hình lại theo [hướng dẫn khôi phục](../database/README.md).
- Đến thời điểm bàn giao, quy trình cài được thiết kế cho Debian 12 chuyên dụng. Chọn VPS, đưa ra Internet hay gắn tên miền là các công việc riêng.

## Bộ nhận diện GDGoc OJ và GDG ERP

- Xem [quy chuẩn nhận diện](BRAND_GUIDELINES.md) để dùng chung logo, màu, kiểu chữ, họa tiết và mẫu bố cục cho web và slide. [Theme dùng chung](../erp/assets/gdg-theme.css) chứa các giá trị triển khai. ERP nạp trực tiếp qua `erp.css` và `ui/install.py` đồng bộ theme sang DMOJ.
- Trang chủ OJ dùng khối mã, terminal kính, ngoặc nhọn và con trỏ. Trang chủ ERP và báo cáo phụ huynh dùng cùng mẫu minh họa cho lịch và tài liệu. Quỹ đạo chấm, bậc pixel, vòng vàng và tia sáng liên kết các màn hình. Ba hàng nhận xét vẫn có nhãn chữ, còn các biểu mẫu, quyền xem, khoảng thời gian và dữ liệu tiếp tục dùng luồng hiện có.
- Đã kiểm tra trang tổng quan dựng từ mẫu DMOJ và báo cáo phụ huynh trên Windows với dữ liệu thử nghiệm ở desktop và chiều rộng 390 px. Kiểm tra chế độ sáng/tối, điều hướng tới kho bài mẫu và đổi kỳ báo cáo. Bộ cài UI chạy lặp thành công trên commit DMOJ đã ghim cho cả cài mới và nâng cấp từ `origin/main`. Cả 30 kiểm thử ERP đạt. Bộ chấm DMOJ cần xác minh trên môi trường Debian.
- Đợt bổ sung họa tiết đã được kiểm tra trên trang chủ ERP, báo cáo phụ huynh và trang tổng quan OJ ở desktop, cùng bố cục OJ ở 390 px. Đã chạy lại 30 kiểm thử ERP và xác nhận bộ cài UI có thể chạy lặp trên bản dựng xem thử.
- Tài khoản phụ huynh vào trang **Theo dõi con** sau khi đăng nhập. Trang hiển thị lớp đang học, nhận xét viết gần nhất của gia sư, điểm danh 14 ngày và buổi học kế tiếp. Có thể đổi giữa các hồ sơ đã liên kết. Trang đọc dữ liệu ERP, còn nút xem bài luyện mở trực tiếp phần luyện tập trong báo cáo. Đã kiểm tra bản demo trên desktop và màn hình 390 px, cùng 32 kiểm thử ERP bao gồm quyền xem hồ sơ và các mốc tính điểm danh.
- Nhận xét sau buổi học (nhánh `feature/gemini-lesson-feedback`) đã được kiểm tra ngày 11/12/2026. Cả 41 kiểm thử ERP đạt, gồm 9 kiểm thử mới trong `erp/center/test_feedback_ai.py`. Khóa Gemini nằm trong tệp `.env` ở thư mục gốc. Git bỏ qua tệp này, mẫu ở `.env.example`. ERP đọc lại `.env` mỗi lần dùng khóa nên không cần khởi động lại. Các kiểm thử mới mô phỏng Gemini và OJ. Trên bản demo `.local/erp-demo` cổng 18767 với dữ liệu giả, đã thử luồng gia sư viết rồi gửi và phụ huynh xem trên trang Theo dõi con cùng báo cáo, khi chưa có OJ và chưa có khóa Gemini. Ngày 11/12/2026 đã gọi Gemini thật bằng khóa của nhóm, dùng thân yêu cầu do ERP tạo cho dữ liệu demo. Kết quả đo được:
  - Khóa AI Studio mới bắt đầu bằng `AQ.` và dài 53 ký tự. Lần đầu bị dính 6 ký tự thừa phía trước nên Google trả `API_KEY_INVALID`.
  - `gemini-3.8-flash` mất 58 giây cho một câu chào và quá 75 giây cho yêu cầu của ERP. `gemini-2.5-flash` không còn cấp cho khóa mới.
  - Với `maxOutputTokens: 800`, phần suy nghĩ dùng hết giới hạn nên JSON bị cắt cụt.
  - Cấu hình chốt: mặc định `gemini-3.5-flash`, `thinkingLevel: low`, `maxOutputTokens: 4096`. Bản nháp đầy đủ trả về trong khoảng 2 giây. `gemini-3.5-flash-lite` cũng đạt, mất 2,2 giây.
  - Prompt đã được siết sau khi đọc bản nháp thật: không tự kết luận tiến bộ khi số liệu không cho thấy, không xưng thầy hay cô, và nêu tên bài con chưa thử.

  ERP báo lỗi riêng cho các trường hợp: khóa sai, mô hình không tồn tại, hết hạn mức, quá thời gian và bản nháp bị cắt.
  - Đã chạy nút **Gợi ý bằng Gemini** trên bản demo bằng khóa hợp lệ. Lần bấm đầu quá 30 giây: ERP báo "trả lời quá lâu" và giữ nguyên chữ trong ô. Lần bấm sau điền đủ bốn ô trong vài giây, đúng số liệu, nêu tên bài chưa thử, không tự khen tiến bộ và không xưng thầy hay cô. Đo riêng 3 lần, `gemini-3.5-flash` mất 2,3–2,4 giây; `gemini-flash-latest` có lần mất 28 giây. Tốc độ của Gemini có lúc dao động.

  **Còn phải xác minh:** chất lượng câu chữ trên dữ liệu thật có OJ. Bản nháp có thể sai chính tả nhẹ (đã gặp "nấc" thay cho "nốt"), nên gia sư vẫn phải đọc lại trước khi gửi.
- Một lần chạy trên Windows, kiểm thử đồng bộ OJ `test_rejudge_roster_and_retry` thất bại ở bước ẩn contest riêng tư. Lần chạy lại cả bộ đạt 32/32.
