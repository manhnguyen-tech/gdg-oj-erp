# GDG ERP

Mở [GDG ERP](http://127.0.0.1:18766/) trên máy Windows của dự án. Tài khoản quản trị là `damn`. Thông tin đăng nhập của bản cục bộ nằm trong [first-admin.json](../.local/erp/first-admin.json). Khi khởi tạo cơ sở dữ liệu mới, ERP sinh mật khẩu riêng. Có thể đổi mật khẩu trong **Phân quyền → Sửa**.

Khi cần bật máy chủ, chạy lệnh sau ở thư mục gốc dự án và giữ cửa sổ PowerShell mở trong lúc sử dụng. Lần đầu cần Python và kết nối PyPI để cài các gói trong `erp/requirements.txt`. Nếu ERP đã chạy nền thì chỉ cần mở đường dẫn trên.

```powershell
.\start-erp.ps1
```

ERP lắng nghe trên loopback cổng 18766. Dữ liệu nằm trong `.local/erp/erp.sqlite3`, khóa phiên nằm trong cùng thư mục. Các lần khởi động tiếp theo sử dụng lại dữ liệu đã lưu. Nếu `.env` có `DATABASE_URL`, ERP lưu dữ liệu trên Supabase, xem [mục bên dưới](#dùng-supabase-làm-database). OJ chạy riêng ở cổng 18765. Logo GDG trong ERP là bản sao của tài sản giao diện OJ.

## Dùng Supabase làm database

Khi tệp `.env` ở thư mục gốc có `DATABASE_URL`, ERP lưu mọi dữ liệu trên Postgres của Supabase. Lấy chuỗi tại **Connect → Session pooler** và thay cả cụm `[YOUR-PASSWORD]`, kể cả hai dấu ngoặc. Sửa dữ liệu trong Supabase thì web đổi theo ngay, và ngược lại.

1. Chạy `.\start-erp.ps1` hoặc `python erp/manage.py localerp`. Lần đầu, ERP tạo schema `erp`, tạo bảng và tạo tài khoản `damn`. Thông tin đăng nhập nằm trong `.local/erp-supabase/first-admin.json`.
2. Để xem hoặc sửa dữ liệu, mở **Table Editor** trên Supabase và chọn schema `erp`:
   - `center_person` là hồ sơ học sinh, phụ huynh và gia sư.
   - `center_classroom` là lớp học.
   - `center_lesson` là buổi học.
   - `center_attendance` là điểm danh.

   Tải lại trang web để thấy thay đổi.
3. Bảng của ERP nằm trong schema `erp`. Data API của Supabase không mở schema này, nên khóa publishable không đọc được, kể cả bảng tài khoản. Mỗi lần khởi động, ERP bật RLS cho mọi bảng trong `erp` và thu quyền của `anon` và `authenticated`.
4. Để nhập học sinh giả, trước hết chạy `supabase/fake_students.sql` trong **SQL Editor**. Sau đó chạy `python erp/manage.py import_fake_students` một lần. Lệnh này tạo 3 lớp, 30 học sinh kèm phụ huynh, 8 buổi đã điểm danh khớp số liệu cùng 1 buổi sắp tới cho mỗi lớp, và nhận xét tháng trước của gia sư. Hai bảng gốc `public.students` và `public.student_progress` không được ERP đọc.

Xóa `DATABASE_URL` khỏi `.env` để quay về SQLite. Một bản chạy riêng có thể đặt biến môi trường `DATABASE_URL` rỗng để vẫn dùng SQLite. Bộ kiểm thử luôn dùng SQLite tạm, kể cả khi `.env` có `DATABASE_URL`. Vì máy chủ Supabase ở Singapore, mỗi trang tải mất khoảng 0,4–0,7 giây.

## Contest và điểm OJ

1. Bật OJ bằng `./start-oj.ps1` và ERP bằng `./start-erp.ps1`. Trong **Học sinh**, mở hồ sơ, chọn **Cập nhật liên kết** và nhập tên đăng nhập OJ. ERP tra cứu mã hồ sơ OJ và kiểm tra trùng trước khi lưu. Chỉ quản trị viên có quyền ghép hoặc gỡ tài khoản.
2. Từ **Lớp học → Lịch học**, mở buổi cần gắn, chọn **Contest và điểm OJ**, nhập mã (ví dụ `gdgkhoidong`) vào mục **Trên lớp**, **Bài tập về nhà** hoặc **Khác** rồi chọn **Gắn contest**. Có thể gắn nhiều contest trong mỗi mục, xem bảng điểm, đồng bộ hoặc gỡ riêng từng contest. Quản trị viên và gia sư được phân công có thể quản lý contest của buổi.
3. Bảng hiển thị tổng điểm chính thức, điểm từng bài và số lượt nộp của học sinh trong buổi. OJ quyết định quyền xem bảng điểm và tên bài. Học sinh chưa ghép tài khoản, chưa tham gia, đã tham gia nhưng chưa nộp hoặc bị loại có trạng thái riêng.
4. Khi ERP chạy, sau mỗi lượt quét hệ thống đợi 60 giây rồi cập nhật các contest của buổi chưa hủy. Nếu OJ đã chấm lại và tính lại bảng xếp hạng, lần đồng bộ sau lấy điểm mới, kể cả khi điểm giảm. Bấm **Đồng bộ ngay** để lấy điểm tức thì hoặc tải lại trang để xem lần đồng bộ nền gần nhất. Khi mất kết nối, ERP giữ điểm và thời gian đồng bộ thành công gần nhất.

### Cấp quyền cho contest riêng tư

Contest công khai dùng được ngay. Với contest riêng tư, quản trị viên thiết lập một tài khoản đọc cho mỗi lớp ERP. Ví dụ, lớp có đường dẫn `/classes/12/` dùng tài khoản OJ `erpclass12`.

1. Trên OJ, tạo tài khoản thường `erpclass12` do quản trị viên giữ. Trong trang sửa hồ sơ của tài khoản này, tạo API token.
2. Trên máy ERP, chạy `python erp/manage.py set_oj_reader 12` rồi nhập token khi được hỏi. Khóa nằm trong thư mục dữ liệu cục bộ của ERP. Nếu thay token trên OJ, chạy lại lệnh để cập nhật.
3. Trong quản trị OJ, mở contest riêng tư, bật hiển thị contest cho người có quyền và thêm `erpclass12` vào danh sách **View contest scoreboard**. Quay lại buổi học của lớp 12 và gắn mã contest. Để thu hồi quyền, bỏ tài khoản khỏi danh sách này.

## Báo cáo luyện bài

Trong **Học sinh → Báo cáo học tập**, phụ huynh chọn tuần, tháng hoặc toàn bộ lịch sử. Mặc định báo cáo tính bài tự chọn ngoài giờ và bài về nhà. Lịch học dùng giờ Việt Nam. Mỗi bài chỉ tính một lần trong kỳ, kể cả khi con nộp lại nhiều ngày. Kết quả đúng yêu cầu OJ đã chấm chính thức và đạt trọn điểm.

Để lấy lịch sử lượt nộp của contest riêng tư, tài khoản đọc của lớp cần có cả quyền **View contest scoreboard** và **View contest submissions** trên contest tương ứng. Báo cáo báo thiếu dữ liệu nếu OJ chưa cho phép đọc contest của lớp.

## Nhận xét học tập theo ngày, tuần hoặc tháng

Trên hồ sơ học sinh, gia sư hoặc quản trị viên chọn **Viết nhận xét học tập**. Trang có ba tab là **Theo ngày**, **Theo tuần** và **Theo tháng**.
- Theo ngày: nhận xét cho một ngày.
- Theo tuần: nhận xét cho cả tuần từ thứ Hai đến Chủ nhật. Chọn một ngày bất kỳ trong tuần là đủ.
- Theo tháng: nhận xét cho một tháng.

Không chọn được kỳ trong tương lai. Mỗi gia sư có một nhận xét cho mỗi kỳ. Công bố lại cùng kỳ thì nội dung cũ được cập nhật, không tạo thêm nhận xét mới.

Nút **Gợi ý bằng Gemini** trên trang này viết bản nháp từ dữ liệu của đúng kỳ đang chọn:
- điểm danh và nội dung các buổi con có mặt;
- điểm contest của các buổi;
- bài về nhà, số ngày luyện và số bài đúng trên OJ, so với kỳ liền trước;
- các nhận xét sau buổi học trong kỳ và nhận xét kỳ trước.

Gemini điền ba dòng nhận xét nhanh và mục **Nhận xét của AI**. Nhận xét thêm của gia sư được giữ nguyên. Trước khi gửi, họ tên được thay bằng "con". Tiêu chí nào không có dữ liệu chỉ được ghi là "không có dữ liệu", không gửi kèm lý do. Biến `GDG_FEEDBACK_MODEL` và Ollama không còn được dùng. Nếu kỳ đang chọn chưa có số liệu nào (buổi chưa điểm danh, chưa có kết quả luyện bài), ERP không gọi Gemini mà báo gia sư điểm danh, chọn kỳ khác hoặc tự viết, để tránh bản nháp khen chung chung và đỡ tốn lượt.

Trang **Theo dõi con** hiện kỳ có nhận xét gần nhất, kèm nhãn như "Tuần 07/12 – 13/12/2026". **Báo cáo học tập** liệt kê mọi nhận xét có thời gian giao với khoảng đang xem, mới nhất trước. Nhận xét tháng cũ vẫn còn nguyên và được xếp vào kỳ "tháng". Đường dẫn cũ dạng `?month=YYYY-MM` vẫn mở đúng trang.

## Nhận xét sau buổi học

Sau khi điểm danh, gia sư phụ trách hoặc quản trị viên chọn **Viết nhận xét** cạnh tên học sinh trên trang buổi học. Trang nhận xét hiển thị sáu tiêu chí, gồm hoàn thành bài về nhà, tần suất luyện tập, tiến bộ theo thời gian, điểm danh, điểm contest OJ và nhận xét cũ. Mỗi tiêu chí có mức đánh giá và số liệu lấy từ ERP và OJ.

1. Bấm **Gợi ý bằng Gemini** để nhận bản nháp ba dòng và nhận xét thêm. ERP gửi bảng số liệu và đoạn tương ứng trong [bộ tiêu chí](center/feedback_rubric.md) sang Gemini. Họ tên học sinh được thay bằng "con". Số điện thoại và email không được gửi.
2. Sửa bản nháp. **Lưu nháp** giữ nội dung mà phụ huynh chưa xem được. **Gửi phụ huynh** công bố nhận xét lên trang **Theo dõi con** và báo cáo học tập. Gemini không tự gửi nhận xét.
3. Khi OJ chưa kết nối hoặc học sinh chưa ghép tài khoản, các tiêu chí luyện bài ghi "Chưa có dữ liệu" và bản nháp bỏ qua phần đó.

Để cấu hình khóa Gemini, chép [`.env.example`](../.env.example) thành `.env` ở thư mục gốc dự án rồi dán khóa vào dòng `GEMINI_API_KEY=`. Git bỏ qua tệp `.env`. ERP đọc lại tệp này mỗi lần cần dùng khóa, nên không phải khởi động lại sau khi sửa. Biến môi trường cùng tên được ưu tiên hơn tệp `.env`. Từ giữa năm 2026, khóa mới của AI Studio bắt đầu bằng `AQ.` và có dấu chấm. Hãy chép bằng nút sao chép và không để ký tự thừa phía trước. Đổi mô hình bằng `GDG_GEMINI_MODEL`, mặc định là `gemini-3.5-flash`. Khi chưa có khóa, gia sư vẫn tự viết và gửi nhận xét.

Gói miễn phí của Gemini chỉ cho **20 lượt gọi mỗi ngày cho mỗi mô hình**. Hạn mức tính riêng theo mô hình. Khi hết lượt, trang báo rõ. Có ba cách xử lý:
- đổi `GDG_GEMINI_MODEL` sang mô hình khác, ví dụ `gemini-3.5-flash-lite`, trả lời trong khoảng 3 giây;
- chờ sang ngày;
- bật thanh toán trong Google AI Studio.

Hãy chạy ERP bằng `.\start-erp.ps1` trong một terminal bình thường. Mỗi cổng chỉ chạy một ERP. Nếu cổng đã có ERP khác, lệnh khởi động sẽ báo lỗi, vì trên Windows hai bản có thể cùng mở một cổng và trả lời lẫn lộn. Khi chạy qua khung xem trước của ứng dụng Claude, các lượt gọi Gemini nhiều lần bị treo quá 30 giây, dù cùng code chạy từ terminal chỉ mất khoảng 3 giây. Nhóm chỉnh ngưỡng diễn đạt và câu mẫu của từng mức trong `center/feedback_rubric.md`. Giữ nguyên mã tiêu chí sau `##` và mã mức sau `###`.

## Tài liệu của trung tâm cho Gemini

Thư mục [`center/knowledge/`](center/knowledge/) chứa tài liệu Markdown của trung tâm. Hiện có giáo trình mẫu của ba lớp (Python cơ bản, C++ nâng cao, Thuật toán thi HSG) và quy ước viết nhận xét. Cách viết:
- Mỗi tệp mở đầu bằng một tiêu đề `#`, đó là tên tài liệu.
- Mỗi mục là một tiêu đề `###`, ví dụ tên một bài học, chứa mục tiêu, lỗi thường gặp và việc nên luyện.

Thêm tệp hay sửa nội dung xong là ERP dùng ngay, không cần khởi động lại.

Mỗi lần gợi ý, cả ở trang nhận xét sau buổi học và trang nhận xét theo kỳ, ERP tìm trong thư mục này:
- tối đa hai mục khớp với nội dung các buổi học, tên lớp và nhận xét cũ;
- một mục hướng dẫn cho mỗi tiêu chí yếu, ví dụ "Khi con vắng học".

Các mục này được gửi kèm cho Gemini và liệt kê dưới bảng dữ liệu để gia sư biết bản nháp dựa vào đâu. Việc tìm kiếm chạy trên máy: so khớp từ khóa (BM25), không phân biệt dấu tiếng Việt, không gọi API nên không tốn lượt Gemini.

Ngoài sáu tiêu chí, ERP còn gửi thêm:
- khối lớp và tên lớp của học sinh;
- ghi chú điểm danh;
- nội dung các buổi con vắng;
- dòng **So với cả lớp**, chỉ gồm tỉ lệ có mặt và tỉ lệ bài contest đã thử của cả lớp, không nêu tên học sinh khác.

## Từ hồ sơ đến học phí

1. Vào **Gia sư**, **Phụ huynh** và **Học sinh** để tạo hồ sơ. Trang chi tiết học sinh có lịch sử ghi danh, điểm danh và giao dịch theo quyền truy cập. Quản trị viên có thể liên kết học sinh từ hồ sơ phụ huynh.
2. Trong **Lớp học**, tạo lớp, chọn gia sư, học sinh, học phí và thù lao mỗi buổi. Trang lớp có thông tin chung, danh sách học sinh và lịch từng buổi. Khi thêm buổi, có thể đặt lịch lặp theo tuần. ERP kiểm tra trùng trước khi lưu cả đợt. Lịch dùng giờ Việt Nam.
3. Trong trang lớp, tab **Học sinh** hỗ trợ ghi danh, đặt học phí riêng và kết thúc ghi danh. Thay đổi ở lớp áp dụng cho các buổi từ hôm nay chưa bắt đầu điểm danh. Mỗi buổi đã ghi nhận giữ danh sách, gia sư và đơn giá riêng. Quản trị viên có thể hủy buổi chưa điểm danh, kèm lý do. Lịch sử lớp giữ lại thao tác ghi danh, thay đổi phân công và trạng thái.
4. Vào **Kế toán** để đối soát dòng tiền, công nợ và thù lao. Các buổi **Có mặt** và **Vắng không phép** tính theo đơn giá của buổi. Quản trị viên ghi nhận khoản thu và hoàn tiền. Sau khi tháng kết thúc, đối soát và chốt kỳ để ghi chi thù lao. Điều chỉnh phải thu sau khi chốt được lưu riêng cùng lý do và người ghi.
5. Trong **Phân quyền**, tạo tài khoản cho người dùng, chọn vai trò và hồ sơ tương ứng. Quản trị viên có thể đặt lại mật khẩu, đổi liên kết hồ sơ và khóa quyền đăng nhập.

| Vai trò | Phạm vi |
| --- | --- |
| Quản trị viên | Quản lý hồ sơ, lớp, lịch, điểm danh, khoản thu và tài khoản. |
| Gia sư | Xem lớp hiện tại, các buổi mình được phân công và thù lao theo tháng. Điểm danh những buổi mình phụ trách trong kỳ còn mở. |
| Phụ huynh | Xem lớp, lịch, điểm danh và học phí của các con đã liên kết. |
| Học sinh | Xem lớp, lịch, điểm danh và học phí của chính mình. |

## Kiểm tra

```powershell
python erp/manage.py test center
```

Bộ kiểm tra dùng cơ sở dữ liệu thử nghiệm riêng cho các luồng hồ sơ, lịch trùng, quyền theo từng người, khóa tài khoản, cập nhật học phí và ghi thu.
