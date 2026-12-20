# Ticket Support System - Business Document

Phiên bản 1.0 • Cập nhật theo implementation hiện tại

## 1. Tổng quan

Ticket Support là REST API để quản lý yêu cầu hỗ trợ. Người dùng tạo ticket, nhân viên được phân công xử lý, Admin quản lý tài khoản và xem thống kê.

## 2. Actors

| Actor | Vai trò |
|---|---|
| `USER` | Tạo ticket và quản lý hồ sơ của mình |
| `STAFF` | Xử lý ticket được phân công |
| `ADMIN` | Quản lý tài khoản, phân công ticket và xem thống kê |

Đăng ký công khai tạo tài khoản `USER`.

## 3. Đối tượng nghiệp vụ

### Tài khoản

- Email duy nhất
- Mật khẩu được lưu bằng Argon2 hash
- Tên đầy đủ
- Vai trò: `USER`, `STAFF`, `ADMIN`
- Trạng thái hoạt động
- Thời điểm tạo và cập nhật

### Ticket

- Tiêu đề
- Mô tả
- Người tạo
- Người phụ trách tùy chọn
- Mức ưu tiên: `LOW`, `MEDIUM`, `HIGH`, `URGENT`
- Trạng thái: `OPEN`, `IN_PROGRESS`, `RESOLVED`, `CLOSED`
- Thời điểm tạo và cập nhật

### Comment

- Nội dung
- Ticket liên quan
- Tác giả
- Thời điểm tạo

## 4. Quy trình ticket

Luồng trạng thái dự kiến:

```text
OPEN → IN_PROGRESS → RESOLVED → CLOSED
```

- Ticket mới mặc định `OPEN`.
- Admin phân công tài khoản đang hoạt động có vai trò `STAFF`.
- Status và priority có endpoint cập nhật riêng.
- Comment được gắn với một ticket.

Lưu ý: endpoint status hiện chỉ nhận enum trạng thái và chưa enforce đầy đủ ma trận chuyển trạng thái hoặc khóa CLOSED. Luồng trên là quy tắc nghiệp vụ mong muốn và cần được thêm integration test khi triển khai production.

## 5. Quyền truy cập

- `USER` xem danh sách ticket do mình tạo.
- `STAFF` xem danh sách ticket được phân công.
- `ADMIN` xem toàn bộ ticket.
- Cập nhật ticket kiểm tra owner hoặc Staff được phân công.
- Cập nhật status và priority dùng cùng kiểm tra quyền.
- Phân công chỉ cho phép Admin và Staff đang hoạt động.
- Comment yêu cầu tài khoản đăng nhập và ticket tồn tại.

Quyền truy cập chi tiết của từng endpoint nên được xác minh bằng integration test; repository chưa có đầy đủ test cho PostgreSQL và authorization.

## 6. Chức năng chính

| Chức năng | Kết quả |
|---|---|
| Đăng ký | Tạo tài khoản `USER` |
| Đăng nhập/đăng xuất | Tạo hoặc xóa Redis session |
| Hồ sơ | Xem/cập nhật tên đầy đủ và email |
| Quản lý tài khoản | Admin xem danh sách, đổi role hoặc trạng thái active |
| Ticket | Tạo, xem, sửa, phân công, đổi status/priority |
| Comment | Xem và thêm bình luận |
| Thống kê | Thống kê tài khoản và ticket |

## 7. Quy tắc dữ liệu

- Email phải duy nhất.
- Password có độ dài 8–128 ký tự.
- Ticket title và full_name có giới hạn độ dài ở Pydantic/model.
- Không xóa cứng ticket, comment hoặc tài khoản trong implementation hiện tại.
- Tài khoản `is_active=false` bị từ chối trong authentication dependency.
- Không có seed Admin hay script tạo Admin đầu tiên trong repository.

## 8. Ngoài phạm vi hiện tại

- Giao diện web
- JWT và refresh token
- Email hoặc notification
- SLA
- Đính kèm tập tin
- Hệ thống mở lại ticket hoàn chỉnh
- CSRF middleware allowlist chuyên biệt
