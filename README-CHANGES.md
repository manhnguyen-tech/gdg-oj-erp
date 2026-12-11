# Thay đổi trên fork GDGoc OJ và GDG ERP

Fork này cập nhật giao diện hai cổng và trang tổng quan cho phụ huynh dựa trên [repo gốc của nhóm](https://github.com/IUsedToHaveALife/gdg-oj-erp).

## Nhận diện chung

- OJ và ERP dùng cùng logo GDG, favicon, phông Archivo, dải bốn màu, bảng màu sáng và tối, cùng quy chuẩn bo góc và Liquid Glass.
- OJ dùng terminal, khối mã, ngoặc nhọn và con trỏ làm điểm nhận diện. ERP dùng biểu tượng lịch và tài liệu. Hai cổng dùng chung các họa tiết lưới chấm, bậc pixel, quỹ đạo, vòng màu và tia sáng.
- Icon điều hướng phụ huynh lần lượt có màu xanh lam, đỏ, vàng và xanh lá. Ba mục chính của OJ dùng ba màu đầu. Icon giữ màu của mục khi được chọn.

## GDGoc OJ

- Đổi tên hiển thị thành **GDGoc OJ** và cập nhật thanh điều hướng, trang tổng quan, màn hình vào hệ thống.
- Trang tổng quan ưu tiên nút **Mở kho bài tập**, kèm lối vào kỳ thi và bài nộp. Thanh điều hướng bỏ dấu đầu dòng và gạch chân mặc định.

## Portal phụ huynh

- Sau khi đăng nhập, phụ huynh vào **Theo dõi con** để xem lớp đang học, nhận xét gần nhất, điểm danh 14 ngày qua và buổi học tiếp theo.
- Nhận xét hiển thị tháng và tác giả, cùng các nội dung gia sư đã nhập về kết quả, khó khăn và việc cần làm tiếp. Phụ huynh có nhiều con có thể đổi giữa các hồ sơ đã liên kết.
- Đường dẫn **Xem bài luyện lập trình** mở thẳng phần luyện tập trong báo cáo. Phần tổng quan đọc dữ liệu ERP và báo cáo chi tiết lấy hoạt động luyện bài từ OJ.

## Tài liệu và trình chiếu

- [Slide bộ nhận diện (.pptx)](docs/Bo-nhan-dien-GDGoc-OJ-va-GDG-ERP.pptx) gồm 10 trang, mô tả từng họa tiết và minh họa cách dùng cho OJ, Portal phụ huynh và slide 16:9. Văn bản và các hình mẫu có thể chỉnh sửa trong PowerPoint.
- [Quy chuẩn nhận diện](docs/BRAND_GUIDELINES.md) ghi mã màu, kiểu chữ, sắc độ icon và cách sử dụng họa tiết.
- [Hướng dẫn chạy dự án](README.md#chạy-trên-máy-mới) và [ngữ cảnh kỹ thuật](docs/PROJECT_CONTEXT.md) ghi cách cài đặt, kiểm tra và các mốc bàn giao.

Biểu đồ luyện bài trong bản xem thử cục bộ dùng dữ liệu giả. Khi triển khai DMOJ trên Debian, dùng quy trình cài đặt của repo để áp dụng giao diện và kiểm tra bộ chấm.
