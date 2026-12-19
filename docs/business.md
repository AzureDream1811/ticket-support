# Ticket Support System - Business Document

Version 1.1 • 19/12/2026 • Proposed specification

## 1. Tổng quan nghiệp vụ

Hệ thống hỗ trợ khách hàng tập trung các yêu cầu (ticket) vào một nơi, giúp người dùng theo dõi tiến độ và nhân viên xử lý có trách nhiệm rõ ràng. Admin điều phối yêu cầu và quản lý quyền truy cập.

## 2. Mục tiêu và phạm vi

MVP: đăng ký, đăng nhập, quản lý hồ sơ, quản lý tài khoản và vai trò, tạo và cập nhật ticket, phân công, chuyển trạng thái, bình luận, tìm kiếm, lọc, phân trang và thống kê theo trạng thái.

Ngoài phạm vi: tệp đính kèm, email thông báo, SLA tự động, chat thời gian thực, đa tổ chức, tích hợp bên thứ ba và giao diện web hoàn chỉnh.

## 3. Actors và quyền hạn

| **Actor** | **Trách nhiệm**                                                                |
| --------- | ------------------------------------------------------------------------------ |
| User      | Tạo, xem, sửa ticket của mình khi OPEN; bình luận và xác nhận đóng ticket.     |
| Staff     | Xem ticket được giao, xử lý, cập nhật trạng thái và bình luận.                 |
| Admin     | Xem mọi ticket, phân công, quản lý tài khoản/vai trò, xem thống kê; bình luận. |

## 4. Đối tượng nghiệp vụ

Ticket gồm tiêu đề, mô tả, mức ưu tiên (LOW, MEDIUM, HIGH, URGENT), người tạo, người xử lý, trạng thái và thời điểm tạo/cập nhật. Comment là nội dung trao đổi gắn với một ticket và tác giả. Tài khoản có email duy nhất, tên, vai trò và trạng thái hoạt động.

## 5. Functional Requirements

| **ID** | **Chức năng**     | **Kết quả mong đợi**                                                                  |
| ------ | ----------------- | ------------------------------------------------------------------------------------- |
| FR-01  | Authentication    | User đăng ký, đăng nhập, đăng xuất và xem hồ sơ; phiên hết hạn yêu cầu đăng nhập lại. |
| FR-02  | User management   | Cập nhật hồ sơ; Admin xem danh sách, đổi vai trò và kích hoạt/vô hiệu hóa tài khoản.  |
| FR-03  | Ticket creation   | User tạo ticket OPEN, chưa phân công.                                                 |
| FR-04  | Ticket access     | Xem danh sách/chi tiết đúng quyền; User sửa nội dung và ưu tiên khi OPEN.             |
| FR-05  | Assignment        | Admin giao hoặc đổi Staff cho ticket OPEN.                                            |
| FR-06  | Status management | Staff bắt đầu và giải quyết; User xác nhận đóng.                                      |
| FR-07  | Comments          | Người có quyền xem được trao đổi khi ticket chưa CLOSED.                              |
| FR-08  | Search & filter   | Tìm tiêu đề, lọc trạng thái/ưu tiên, phân trang theo quyền.                           |
| FR-09  | Statistics        | Admin xem tổng số ticket và số lượng theo từng trạng thái.                            |

## 6. Non-functional Requirements

| **ID** | **mô tả**                                             |
| ------ | ----------------------------------------------------- |
| NFR-01 | Chỉ người có quyền được truy cập dữ liệu.             |
| NFR-02 | Mật khẩu không được lưu dạng văn bản thuần.           |
| NFR-03 | Các thay đổi phải nhất quán và có thời điểm cập nhật. |
| NFR-04 | Lỗi nghiệp vụ phải có thông báo rõ ràng.              |
| NFR-05 | Có thể chạy và demo API trên môi trường local.        |

## 7. Business Workflow

OPEN → IN_PROGRESS → RESOLVED → CLOSED

| **Chuyển trạng thái**  | **Actor** | **Điều kiện**                             |
| ---------------------- | --------- | ----------------------------------------- |
| Tạo → OPEN             | User      | Tiêu đề và mô tả hợp lệ.                  |
| OPEN → IN_PROGRESS     | Staff     | Ticket đã được giao cho Staff hiện tại.   |
| IN_PROGRESS → RESOLVED | Staff     | Staff đang phụ trách xác nhận xử lý xong. |
| RESOLVED → CLOSED      | User      | Chỉ người tạo xác nhận đóng.              |

Nếu yêu cầu chưa được giải quyết thỏa đáng, User có thể bình luận khi RESOLVED và tạo ticket mới nếu cần; MVP không hỗ trợ mở lại hoặc chuyển lùi trạng thái.

## 8. Business Rules

| **ID** | **Quy tắc**                                                                                                                                |
| ------ | ------------------------------------------------------------------------------------------------------------------------------------------ |
| BR-01  | Đăng ký công khai luôn tạo vai trò USER; không tự nâng quyền.                                                                              |
| BR-02  | Chỉ Admin được phân công Staff đang hoạt động, chỉ khi OPEN.                                                                               |
| BR-03  | User chỉ sửa ticket do mình tạo khi OPEN; không được sửa người phụ trách hoặc trạng thái tùy ý.                                            |
| BR-04  | Staff chỉ xem và xử lý ticket được giao; Admin không thay Staff hoặc User thực hiện chuyển trạng thái.                                     |
| BR-05  | CLOSED là trạng thái cuối; không sửa, phân công hoặc thêm bình luận.                                                                       |
| BR-06  | Không xóa cứng ticket, comment hoặc tài khoản trong MVP.                                                                                   |
| BR-07  | Không vô hiệu hóa/hạ quyền Admin cuối cùng đang hoạt động; không đổi vai trò hoặc vô hiệu hóa Staff còn ticket OPEN/IN_PROGRESS được giao. |
| BR-08  | Tài khoản vô hiệu hóa không được sử dụng chức năng hệ thống.                                                                               |

## 9. Use cases chính

| **Use case**       | **Luồng chính / ngoại lệ**                                                                                                  |
| ------------------ | --------------------------------------------------------------------------------------------------------------------------- |
| UC-01: Tạo ticket  | User đăng nhập → nhập tiêu đề, mô tả, ưu tiên → hệ thống tạo OPEN. Dữ liệu thiếu hoặc không hợp lệ: từ chối.                |
| UC-02: Phân công   | Admin mở ticket OPEN → chọn Staff đang hoạt động → lưu người phụ trách. Ticket không OPEN hoặc Staff không hợp lệ: từ chối. |
| UC-03: Xử lý       | Staff mở ticket được giao → bắt đầu xử lý → bình luận nếu cần → đánh dấu RESOLVED. Sai quyền hoặc sai trạng thái: từ chối.  |
| UC-04: Đóng ticket | User xem ticket RESOLVED của mình → xác nhận → CLOSED. Ticket chưa RESOLVED: từ chối.                                       |
| UC-05: Tra cứu     | Actor chọn bộ lọc/từ khóa → hệ thống trả kết quả đúng phạm vi quyền; không có kết quả thì trả danh sách rỗng.               |

## 10. Acceptance criteria

AC-01: Tạo được ticket và đi hết luồng OPEN → CLOSED bằng ba tài khoản đúng vai trò.

AC-02: User khác và Staff không được giao không thể truy cập ticket.

AC-03: Không thể đóng sớm, phân công sai vai trò, sửa hoặc bình luận ticket CLOSED.

AC-04: Bộ lọc, phân trang và thống kê phản ánh đúng dữ liệu; tài khoản vô hiệu hóa bị chặn. Phiên đã đăng xuất hoặc hết hạn không được truy cập.

AC-05: Demo được toàn bộ nghiệp vụ chính thông qua API documentation.
