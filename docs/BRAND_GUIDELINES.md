# Bộ nhận diện GDGoc OJ và GDG ERP

GDGoc OJ là tên hệ thống luyện lập trình và chấm bài. GDG ERP là tên cổng quản lý lớp và báo cáo cho phụ huynh. Hai cổng dùng một hệ hình ảnh để người dùng nhận ra cùng dự án khi chuyển từ làm bài sang xem tiến độ.

## Logo và tên

![Biểu tượng GDG dùng chung](../erp/assets/gdg-mark.svg)

- Dùng biểu tượng bốn màu cạnh tên **GDGoc OJ** hoặc **GDG ERP** ở thanh điều hướng và bìa slide. Dùng riêng biểu tượng cho favicon.
- Dùng [tệp logo gốc](../erp/assets/gdg-mark.svg), giữ tỉ lệ, màu và khoảng trống quanh biểu tượng. Chọn bề mặt đủ tương phản cho cả logo lẫn tên cổng.
- Với ấn phẩm sự kiện, ghi tên dự án và đơn vị tổ chức theo vai trò thực tế. Dùng tài sản thương hiệu Google theo [hướng dẫn sử dụng của Google](https://about.google/brand-resource-center/guidance/).

## Màu sắc

| Vai trò | Sáng | Tối | Cách dùng |
| --- | --- | --- | --- |
| Nền trang | `#F5F7FB` | `#101C34` | Nền cho danh sách, báo cáo và slide |
| Chữ chính | `#192233` | `#EDF4FF` | Tiêu đề, nội dung và số liệu |
| Chữ phụ | `#505D71` | `#B2C3E1` | Chú thích, tác giả và thông tin bổ trợ |
| Thao tác chính | `#1C4FB6` | `#82AAFF` | Nút chính, liên kết và điều hướng đang chọn |
| Nền nhấn | `#DCE9FF` | `#293F62` | Khối chọn, lớp nền minh họa |
| Viền bề mặt | `#CDD9EA` | `#3B5073` | Thẻ, đường phân cách và bề mặt kính |
| Thành công | `#176C38` | `#81DFAC` | Ví dụ «Đã chấp nhận», «Làm đúng» |
| Chú ý | `#8D560B` | `#FFCC80` | Ví dụ «Chờ chấm», mục cần luyện thêm |
| Lỗi | `#B82E28` | `#FFA2A0` | Ví dụ «Sai kết quả», lỗi biểu mẫu |

Dải nhận diện chạy sát mép trên, theo thứ tự xanh lam `#4285F4`, đỏ `#EA4335`, vàng `#FBBC04` và xanh lá `#258448`. Dùng dải màu và các chấm màu làm điểm nhấn. Màu trạng thái luôn đi kèm chữ hoặc ký hiệu có nhãn.

Icon điều hướng dùng thứ tự màu của dải nhận diện. Portal phụ huynh dùng xanh lam cho Theo dõi con, đỏ cho Học sinh, vàng cho Lớp học và xanh lá cho Học phí. OJ dùng ba màu đầu cho Bài tập, Bài nộp và Kỳ thi. Icon giữ màu riêng khi mục được chọn. Sắc độ được điều chỉnh theo nền sáng hoặc tối để icon dễ nhìn.

## Kiểu chữ và nội dung

- Dùng **Archivo** đóng gói sẵn cho giao diện. Tiêu đề dùng trọng lượng 700, nội dung 400 và nhãn thao tác 600–700. Khi thiết bị thiếu Archivo, giao diện lần lượt dùng Segoe UI, Arial hoặc sans-serif.
- Dùng phông monospace cho mã nguồn, lệnh và ký hiệu lập trình. Giữ dấu tiếng Việt đầy đủ. Viết nút bằng động từ rõ nghĩa như «Mở kho bài tập» và «Nộp bài».
- Trên báo cáo, dùng lời văn cụ thể để phụ huynh biết con làm được gì, còn vướng gì và nên làm gì trước buổi tới. Giữ nguyên tên, mốc thời gian và số liệu từ hệ thống.

## Họa tiết và Liquid Glass

| Họa tiết | Dùng cho |
| --- | --- |
| Khối mã `</>`, ngoặc nhọn, terminal | Bìa OJ, banner luyện thuật toán và slide demo |
| Lưới chấm, bậc pixel, vòng màu | Nền phụ và góc ấn phẩm |
| Con trỏ, tia sáng, mạng nút | Điểm nhấn trên poster hoặc slide mở đầu |
| Nhãn AC, thẻ kính, khung ảnh | Mẫu kết quả, vùng tóm tắt và ảnh sự kiện |

- Chọn một cụm họa tiết cho mỗi vùng. Trang chủ OJ dùng khối mã, ngoặc nhọn, terminal và con trỏ. Trang chủ ERP dùng biểu tượng lịch, còn báo cáo phụ huynh dùng biểu tượng tài liệu. Các cụm chia sẻ lưới chấm, quỹ đạo, bậc pixel, vòng vàng và tia sáng. Bảng dữ liệu và nội dung đề ưu tiên nền yên, chữ rõ và khoảng trống đủ đọc.
- Thẻ chính dùng bo góc 18 px, viền 1 px và lớp xanh nhạt hoặc bóng nhẹ. Bề mặt hỗ trợ làm mờ nền dùng `blur(20px) saturate(1.45)`. Giao diện có nền đặc dự phòng và tôn trọng tùy chọn giảm chuyển động.
- Dùng biểu tượng nét mảnh từ [bộ Lucide của dự án](../erp/assets/icons.svg). Biểu tượng trang trí ẩn với trình đọc màn hình. Thao tác và trạng thái vẫn có tên rõ ràng. Chữ cỡ thường đạt tương phản tối thiểu 4,5:1 theo [WCAG 2.2](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum).

## Áp dụng theo kênh

| Kênh | Bố cục |
| --- | --- |
| OJ | Thanh điều hướng bốn màu, một CTA chính vào kho bài và các lối vào kỳ thi, bài nộp |
| Cổng phụ huynh | Tên học sinh ở đầu báo cáo, ba mục nhận xét rõ ràng và phần luyện bài, chuyên cần, học phí ở bên dưới |
| Slide 16:9 | Dải màu sát mép trên. Logo và tiêu đề theo cùng lề. Một ý chính mỗi trang, dùng thẻ kính cho ví dụ hoặc ảnh giao diện |
| Poster và banner | Tên sự kiện nổi bật bên cạnh một cụm họa tiết. Dùng ảnh hoạt động thật và ghi rõ hình minh họa khi trình bày ví dụ giả định |

## Nguồn trong repo

| Nội dung | Tệp |
| --- | --- |
| Màu, bề mặt kính và minh họa chung | [gdg-theme.css](../erp/assets/gdg-theme.css) |
| Phản chiếu tương tác | [gdg-glass.js](../erp/assets/gdg-glass.js) |
| Tài sản OJ và điểm tích hợp DMOJ | [Trang tổng quan](../ui/home.html), [CSS OJ](../ui/gdg.css), [bộ cài UI](../ui/install.py) |
| Minh họa dùng lại trong ERP | [Thành phần hình ảnh ERP](../erp/center/templates/brand_art.html), [Trang chủ ERP](../erp/center/templates/dashboard.html) |
| Báo cáo phụ huynh | [Mẫu báo cáo](../erp/center/templates/practice.html), [CSS báo cáo](../erp/assets/practice.css) |

ERP nạp theme qua `erp.css`. OJ nhận cùng tệp khi chạy `ui/install.py` và `collectstatic` theo quy trình triển khai DMOJ. Khi đổi theme, kiểm tra cả hai cổng ở chế độ sáng và tối, chiều rộng điện thoại và các luồng liên quan.

Tham khảo [Google for Developers và DevFest](https://developers.google.com/community/devfest), [GDG on Campus HUST](https://gdg.community.dev/gdg-on-campus-hanoi-university-of-science-technology-hanoi-vietnam/) và [Material Design 3](https://developer.android.com/codelabs/m3-design-theming). Các thông số và họa tiết trên là quy chuẩn của dự án.
