# Ngữ cảnh dự án GDG

## Mục tiêu và quyết định đã thống nhất

GDG là demo hackathon kết hợp một hệ thống chấm bài lập trình và một hệ thống vận hành lớp học. Xây chắc OJ và nghiệp vụ ERP cơ bản trước, rồi nối dữ liệu để gia sư xem kết quả học sinh và phụ huynh theo dõi việc luyện bài. DS, ML và AI nằm ngoài phần nền móng hiện tại.

- **GDG OJ** dựa trên DMOJ, gồm website, bridge và worker chấm độc lập. Contest khởi động `gdgkhoidong` có bài `gdgden`. Lượt chấm dùng Python 3 hoặc C++17 khi bài cho phép và worker có runtime tương ứng.
- **GDG ERP** dùng Django và SQLite. Luồng chính gồm hồ sơ học sinh, phụ huynh, gia sư, ghi danh, xếp lịch, điểm danh, học phí, thu tiền và thù lao. Buổi đã điểm danh giữ danh sách và đơn giá tại thời điểm ghi nhận. Có mặt và vắng không phép được tính học phí. Đối soát theo kỳ, lưu riêng điều chỉnh sau khi chốt.
- **ERP ↔ OJ** liên kết một hồ sơ học sinh ERP với một hồ sơ OJ. Cùng một buổi có thể gắn nhiều contest trong từng mục Trên lớp, Bài tập về nhà và Khác. Điểm và lượt nộp đến từ OJ. ERP có thể đồng bộ ngay hoặc chạy nền, giữ bản đọc thành công gần nhất khi mất kết nối và nhận cả điểm giảm sau khi OJ chấm lại.
- **Contest riêng tư** dùng tài khoản đọc OJ theo từng lớp ERP. Bảng điểm yêu cầu quyền `View contest scoreboard`. Đọc lượt nộp cho báo cáo yêu cầu thêm `View contest submissions`. Thiết lập token cục bộ theo [hướng dẫn ERP](../erp/README.md#cấp-quyền-cho-contest-riêng-tư).
- **Báo cáo luyện bài** có tuần, tháng và toàn bộ lịch sử theo giờ Việt Nam. Mặc định tính bài tự chọn ngoài giờ và BTVN. Một bài chỉ được tính một lần trong kỳ. OJ phải chấm chính thức và cho đủ điểm thì mới tính là đúng.
- **Lịch gia sư và nhận xét** có luồng xếp lịch hàng tuần, phát hiện trùng và hủy buổi. Báo cáo học sinh có điểm danh theo tháng và nhận xét tháng do gia sư công bố. Xem các trường hợp đã kiểm tra trong `erp/center/test_tutor_schedule.py` và `erp/center/test_practice.py`.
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
| Theme chung và tài sản ERP | `erp/assets/gdg-theme.css`, `erp/assets/erp.css`, `erp/center/templates/` |

## Vận hành và kiểm tra

- Trên máy gốc, ERP ở `127.0.0.1:18766`. OJ ở `127.0.0.1:18765` qua chuyển tiếp tới Debian cổng `8000`. Lệnh `start-oj.ps1` dùng máy ảo QEMU đã được chuẩn bị riêng. Trên máy mới, cài Debian 12 theo README rồi tạo chuyển tiếp cổng. Điểm nối ERP nằm ở `erp/center/oj.py`.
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
- Một lần chạy trên Windows, kiểm thử đồng bộ OJ `test_rejudge_roster_and_retry` thất bại ở bước ẩn contest riêng tư. Lần chạy lại cả bộ đạt 32/32.
