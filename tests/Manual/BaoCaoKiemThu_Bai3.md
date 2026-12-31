# BÁO CÁO KIỂM THỬ BÀI 3

- Người thực hiện: Thành viên Nguyễn Thị Kim Xuyến
- Nhóm: 11
- Dự án: UPUniPortal
- Loại kiểm thử: Kiểm thử thủ công (Manual Testing)
- Môi trường: Localhost, Laravel, MySQL
- Phạm vi: Hồ sơ sinh viên, đăng ký học phần, giấy xác nhận.

## 1. Mục tiêu

Kiểm tra hoạt động của các chức năng hồ sơ sinh viên, đăng ký và hủy học phần, đăng ký giấy xác nhận. Ghi nhận kết quả thực tế, các trường hợp chưa đáp ứng yêu cầu và lỗi phát hiện được.

## 2. Phương pháp

- Thực hiện thao tác trên giao diện ứng dụng.
- Kiểm tra dữ liệu sau thao tác bằng giao diện và Laravel Tinker khi cần.
- Tải lại trang để kiểm tra khả năng lưu dữ liệu.
- Không chỉnh sửa mã nguồn trong quá trình kiểm thử.
- PASS: Kết quả đáp ứng nội dung kiểm tra.
- FAIL: Kết quả không đáp ứng nội dung kiểm tra.
- PARTIAL: Chỉ xác nhận được một phần hoặc còn giới hạn kiểm chứng.

## 3. Kiểm thử hồ sơ sinh viên (PF)

| Mã | Nội dung kiểm thử | Kết quả | Ghi chú |
|---|---|---|---|
| PF01 | Kiểm tra truy cập hồ sơ bằng mã sinh viên trên URL | PASS | Thay đổi tham số student_code không làm hiển thị hồ sơ sinh viên khác. |
| PF02 | Kiểm tra các trường thông tin chỉ đọc và ngày sinh | PARTIAL | Các thông tin định danh hiển thị chỉ đọc; ngày sinh trong dữ liệu đang trống. |
| PF03 | Cập nhật email liên hệ, địa chỉ và thông tin liên hệ khẩn cấp | PASS | Lưu thành công, dữ liệu vẫn tồn tại sau khi tải lại trang. |
| PF04 | Kiểm tra email bỏ trống, sai định dạng, trùng email và phân biệt chữ hoa/thường | PARTIAL | Các trường hợp bỏ trống, sai định dạng và email trùng đều bị từ chối; chưa kiểm chứng đầy đủ email hợp lệ ở đúng biên 254 ký tự. |
| PF05 | Kiểm tra số điện thoại khi email là thông tin ưu tiên | PASS | Số điện thoại có thể để trống; giá trị không hợp lệ bị từ chối. |
| PF06 | Kiểm tra số điện thoại khi điện thoại là thông tin ưu tiên | PASS | Số điện thoại hợp lệ được chấp nhận; bỏ trống bị từ chối. |
| PF07 | Kiểm tra thông tin liên hệ khẩn cấp | PARTIAL | Kiểm tra điều kiện nhập đồng thời tên và số điện thoại, số điện thoại sai định dạng và giới hạn nhập tên trên giao diện; chưa kiểm chứng đầy đủ giới hạn phía máy chủ. |
| PF08 | Kiểm tra địa chỉ bỏ trống và độ dài địa chỉ | PASS | Cho phép bỏ trống và chấp nhận chuỗi 255 ký tự. |
| PF09 | Kiểm tra tính toàn vẹn khi cập nhật nhiều trường có lỗi | PASS | Khi email hoặc số điện thoại không hợp lệ, các thay đổi khác không bị lưu một phần. |

## 4. Kiểm thử đăng ký và hủy học phần (RG)

| Mã | Nội dung kiểm thử | Kết quả | Ghi chú |
|---|---|---|---|
| RG01 | Đăng ký học phần đang mở trong học kỳ hiện tại | PARTIAL | Đăng ký HP101 thành công; chưa kiểm tra đầy đủ các điều kiện về thời gian và học kỳ khác. |
| RG02 | Đăng ký lớp học phần đã đủ sĩ số | PARTIAL | HP102 có sĩ số 2/2 và không cho đăng ký; chưa xác minh đầy đủ các thay đổi dữ liệu liên quan. |
| RG03 | Đăng ký lại học phần sau khi đã hủy | FAIL | Phát sinh HTTP 500 do trùng request_id reg-69-6 tại ràng buộc registrations_request_id_unique. |
| RG04 | Kiểm tra thông tin học phí sau đăng ký | PARTIAL | Đã kiểm tra đăng ký thành công; thông tin hóa đơn chưa được đồng bộ như kỳ vọng. |
| RG05 | Kiểm tra danh sách học phần theo học kỳ | PARTIAL | Danh sách hiển thị học phần đăng ký của học kỳ hiện tại; chưa có dữ liệu nhiều học kỳ để kiểm chứng đầy đủ. |
| RG06 | Hủy đăng ký học phần | PARTIAL | Hủy HP101 thành công, trạng thái chuyển sang CANCELLED và có thời điểm hủy; vấn đề đồng bộ hóa đơn vẫn còn. |
| RG07 | Kiểm tra thông báo khi không thể đăng ký lớp đầy | FAIL | Hệ thống không cho đăng ký HP102 nhưng không hiển thị lý do từ chối rõ ràng. |

### 4.1. Lỗi phát hiện

**BUG-RG03-01 – Lỗi đăng ký lại sau khi hủy**

- Thao tác: Đăng ký HP101, hủy đăng ký, sau đó đăng ký lại.
- Kết quả thực tế: Hệ thống trả về HTTP 500.
- Nguyên nhân thể hiện trong thông báo lỗi: Trùng giá trị request_id `reg-69-6` tại ràng buộc duy nhất của bảng registrations.
- Mức độ: Cần xử lý vì người dùng không thể thực hiện lại thao tác đăng ký.

**BUG-RG04-01 – Nghi vấn đồng bộ học phí**

- Quan sát: Hóa đơn có base_amount = 0, credit_balance = 0, total_amount = 0 và trạng thái paid.
- Sau thao tác đăng ký/hủy, thông tin học phí chưa phản ánh như kỳ vọng.
- Nhận định: Có dấu hiệu hóa đơn không được tính toán lại khi trạng thái đã là paid.
- Lưu ý: Đây là lỗi nghi vấn dựa trên dữ liệu quan sát, cần kiểm chứng thêm trước khi kết luận nguyên nhân cuối cùng.

**BUG-RG07-01 – Thiếu thông báo lý do từ chối đăng ký**

- Thao tác: Thử đăng ký HP102 khi lớp đã đủ sĩ số 2/2.
- Kết quả thực tế: Không đăng ký được nhưng không có thông báo giải thích rõ ràng.
- Ảnh hưởng: Người dùng khó xác định nguyên nhân thao tác thất bại.

## 5. Kiểm thử đăng ký giấy xác nhận (CERT)

| Mã | Nội dung | Kết quả |
|---|---|---|
| CERT01–CERT12 | Các trường hợp kiểm thử giấy xác nhận đã thực hiện | PASS |
| CERT13 | Kiểm tra trường hợp chọn mục đích khác nhưng bỏ trống nội dung mô tả | PASS |
| CERT14 | Kiểm tra hình thức nhận trực tiếp tại phòng công tác sinh viên | PASS |
| CERT15 | Kiểm tra dữ liệu yêu cầu sau khi tải lại trang | PASS |

### 5.1. Ghi nhận chi tiết

- Khi chọn mục đích khác nhưng bỏ trống phần mô tả, hệ thống yêu cầu nhập nội dung từ 10 đến 500 ký tự sau khi bỏ khoảng trắng hai đầu.
- Sau khi nhập nội dung hợp lệ, yêu cầu giấy xác nhận được tạo thành công.
- Lịch sử yêu cầu hiển thị thông tin loại giấy, mục đích, số lượng, email và hình thức nhận trực tiếp.
- Sau khi tải lại trang, các yêu cầu đã tạo vẫn được lưu.

Lưu ý: Các trường hợp CERT01–CERT12 được tổng hợp theo kết quả kiểm thử đã thực hiện; cần bổ sung nhật ký thao tác hoặc ảnh minh chứng riêng nếu cần đối chiếu từng trường hợp.

## 6. Tổng hợp kết quả

| Nhóm kiểm thử | Tổng | PASS | FAIL | PARTIAL |
|---|---:|---:|---:|---:|
| Hồ sơ sinh viên (PF) | 9 | 6 | 0 | 3 |
| Đăng ký học phần (RG) | 7 | 0 | 2 | 5 |
| Giấy xác nhận (CERT) | 15 | 15 | 0 | 0 |
| **Tổng cộng** | **31** | **21** | **2** | **8** |

## 7. Kết luận

Qua 31 trường hợp kiểm thử thủ công, hệ thống đã đáp ứng nhiều thao tác cơ bản về cập nhật hồ sơ và đăng ký giấy xác nhận.

Tuy nhiên, vẫn ghi nhận hai trường hợp FAIL liên quan đến đăng ký lại học phần sau khi hủy và thông báo khi lớp học phần đã đủ sĩ số. Ngoài ra, một số trường hợp cần kiểm chứng bổ sung, đặc biệt là đồng bộ học phí.

Tài liệu này ghi nhận kết quả kiểm thử, không bao gồm việc sửa lỗi mã nguồn. Các lỗi được giữ nguyên để nhóm xem xét và đánh giá.

## 8. Minh chứng

Ảnh chụp màn hình và nhật ký kiểm thử chi tiết được bổ sung riêng nếu cần trong quá trình review Pull Request.
