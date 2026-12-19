# Ticket Support System - Technical Document

Version 1.1 • 19/12/2026 • Proposed specification

## 1. Tổng quan kiến trúc

Backend REST API dạng Modular Monolith, triển khai local bằng FastAPI, PostgreSQL và Redis. PostgreSQL lưu dữ liệu nghiệp vụ; Redis lưu phiên đăng nhập.

Client / Swagger UI → Router → Service → Repository → PostgreSQL. Dependency xác thực cookie qua Redis và đọc tài khoản hiện tại từ PostgreSQL. Router validate request; service kiểm tra quyền, nghiệp vụ và transaction.

## 2. Technology stack

| **Thành phần**   | **Công nghệ**                                                                                 |
|------------------|-----------------------------------------------------------------------------------------------|
| API / validation | Python, FastAPI, Pydantic v2                                                                  |
| Persistence      | PostgreSQL, SQLAlchemy 2.x (sync), psycopg, Alembic                                           |
| Security         | Redis session-based authentication, HttpOnly cookie, Argon2 password hashing; redis-py (sync) |
| Infrastructure   | Docker Compose, biến môi trường, Uvicorn                                                      |
| Testing / docs   | Pytest, FastAPI TestClient, Swagger UI                                                        |

## 3. Cấu trúc source code

```text
ticket-support-system/
├── backend/
│   └── app/
│       ├── main.py
│       ├── core/
│       │   ├── config.py
│       │   ├── security.py
│       │   ├── dependencies.py
│       │   ├── exceptions.py
│       │   └── redis_client.py
│       ├── db/
│       │   ├── base.py
│       │   ├── session.py
│       │   └── models/
│       │       ├── user.py
│       │       ├── ticket.py
│       │       └── comment.py
│       └── modules/
│           ├── auth/
│           │   ├── router.py
│           │   ├── service.py
│           │   ├── repository.py
│           │   └── schemas.py
│           ├── user/
│           │   ├── router.py
│           │   ├── service.py
│           │   ├── repository.py
│           │   └── schemas.py
│           ├── ticket/
│           │   ├── router.py
│           │   ├── service.py
│           │   ├── repository.py
│           │   └── schemas.py
│           └── comment/
│               ├── router.py
│               ├── service.py
│               ├── repository.py
│               └── schemas.py
├── migrations/
├── tests/
├── alembic.ini
├── compose.yaml
├── .env.example
├── requirements.txt
└── README.md
```

Quy ước: snake_case cho Python và JSON; URL dùng danh từ số nhiều; API prefix /api/v1; UUID cho ID; thời gian UTC theo ISO 8601.

## 4. Database design

```sql
CREATE TYPE user_role AS ENUM ('USER', 'STAFF', 'ADMIN');
CREATE TYPE ticket_priority AS ENUM ('LOW', 'MEDIUM', 'HIGH', 'URGENT');
CREATE TYPE ticket_status AS ENUM ('OPEN', 'IN_PROGRESS', 'RESOLVED', 'CLOSED');

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(254) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    role user_role NOT NULL DEFAULT 'USER',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE tickets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    assigned_to UUID REFERENCES users(id) ON DELETE RESTRICT,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    priority ticket_priority NOT NULL DEFAULT 'MEDIUM',
    status ticket_status NOT NULL DEFAULT 'OPEN',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE comments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ticket_id UUID NOT NULL REFERENCES tickets(id) ON DELETE RESTRICT,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    content TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

`updated_at` được cập nhật bởi ORM/service khi thay đổi dữ liệu. DDL trên minh họa schema PostgreSQL; sử dụng Alembic để quản lý migration thực tế.

Các trường nghiệp vụ bắt buộc NOT NULL trừ assigned_to. Foreign key dùng RESTRICT; không xóa cứng trong MVP. Email chuẩn hóa lowercase trước khi lưu.

## 5. Quan hệ và index

users 1:N tickets (user_id); users 1:N tickets (assigned_to); tickets 1:N comments; users 1:N comments. Session không lưu trong PostgreSQL.

Index: tickets(user_id, created_at), tickets(assigned_to, created_at), tickets(status, priority), comments(ticket_id, created_at). Unique index email được tạo bởi ràng buộc UNIQUE.

Migration: alembic revision --autogenerate -m "create schema"; kiểm tra revision, sau đó alembic upgrade head. Seed Admin đầu tiên bằng script riêng và mật khẩu từ biến môi trường.

## 6. API specification

Base path: /api/v1. U = User, S = Staff, A = Admin; All = tài khoản hoạt động đã đăng nhập. Quyền đối tượng luôn được kiểm tra ở service.

| **Method / path**            | **Role** | **Request / kết quả**                 |
|------------------------------|----------|---------------------------------------|
| POST /auth/register          | Public   | email, password, full_name → 201      |
| POST /auth/login             | Public   | email, password → 200 + Set-Cookie    |
| POST /auth/logout            | All      | Cookie session_id → 204 + xóa cookie  |
| GET /users/me                | All      | 200 UserResponse                      |
| PATCH /users/me              | All      | full_name → 200                       |
| GET /users                   | A        | page, size → 200                      |
| PATCH /users/{id}/role       | A        | role → 200                            |
| PATCH /users/{id}/active     | A        | is_active → 200                       |
| POST /tickets                | U        | title, description, priority → 201    |
| GET /tickets                 | All      | page, size, q, status, priority → 200 |
| GET /tickets/{id}            | All      | 200 TicketResponse                    |
| PATCH /tickets/{id}          | U        | title, description, priority → 200    |
| PATCH /tickets/{id}/assignee | A        | staff_id → 200                        |
| PATCH /tickets/{id}/status   | U/S      | status → 200                          |
| GET /tickets/{id}/comments   | All      | page, size → 200                      |
| POST /tickets/{id}/comments  | All      | content → 201                         |
| GET /statistics/tickets      | A        | 200 tổng và số lượng theo status      |

Danh sách mặc định page=1, size=20 (tối đa 100); sắp xếp created_at DESC, id DESC; comment theo created_at ASC, id ASC. q tìm chuỗi con trong title, không phân biệt hoa thường.

## 7. Authentication & authorization

Register: validate email và password (8–128 ký tự), hash Argon2, tạo USER. Login: kiểm tra password và is_active; tạo session ID bằng secrets.token_urlsafe(32). Redis SET session:\<SHA-256(session_id)\> với JSON chứa user_id, created_at và TTL 86400 giây (24 giờ, cố định). Trả 200 và Set-Cookie session_id; không trả JWT.

Dependency đọc cookie session_id, hash ID và GET Redis; nếu thiếu/hết hạn trả 401. Đọc user hiện tại từ PostgreSQL để kiểm tra is_active và role. Logout DEL key tương ứng rồi xóa cookie cùng Path; phiên cũ không còn hợp lệ. Hết TTL thì đăng nhập lại; Redis lỗi trả 503, không bỏ qua xác thực.

Cookie: HttpOnly, SameSite=Lax, Path=/, Max-Age=86400, Secure=true khi dùng HTTPS (false chỉ ở local HTTP). Với POST/PATCH/DELETE, kiểm tra Origin hoặc Referer theo allowlist cùng origin để chống CSRF; không chấp nhận nguồn thiếu/không hợp lệ từ trình duyệt. Không log session ID/mật khẩu; không trả password_hash. Redis chỉ truy cập nội bộ, dùng mật khẩu ngoài local.

## 8. Validation và error handling

| **HTTP** | **Ý nghĩa**                                                                          |
|----------|--------------------------------------------------------------------------------------|
| 400      | Tham số nghiệp vụ không hợp lệ (ví dụ Staff không hợp lệ).                           |
| 401      | Sai thông tin đăng nhập, session thiếu/hết hạn/đã xóa hoặc tài khoản bị vô hiệu hóa. |
| 403      | Vai trò không có quyền thực hiện endpoint.                                           |
| 404      | Đối tượng không tồn tại hoặc không thuộc phạm vi truy cập.                           |
| 409      | Email trùng, chuyển trạng thái sai, vi phạm quy tắc Admin/Staff.                     |
| 422      | Request không hợp lệ theo schema.                                                    |
| 500      | Lỗi bất ngờ; không trả stack trace cho client.                                       |
| 503      | Redis không khả dụng; từ chối xác thực.                                              |

Global exception handler chuẩn hóa lỗi:

```json
{
    "code": "INVALID_STATUS_TRANSITION",
    "message": "Cannot close an open ticket",
    "details": null
}
```

Validation error dùng cùng cấu trúc với details chứa lỗi từng field.

Title 1–200, description 1–5000, content 1–2000, full_name 1–100 ký tự sau trim; enum nghiêm ngặt; PATCH phải có ít nhất một field và không nhận field ngoài schema.

## 9. Business logic & transaction

| **Service**               | **Thiết kế xử lý**                                                                                          |
|---------------------------|-------------------------------------------------------------------------------------------------------------|
| ticket.create             | Lấy user_id từ current_user; mặc định OPEN, assigned_to=null.                                               |
| ticket.update             | Khóa row ticket; kiểm tra owner và OPEN; chỉ cập nhật field được phép.                                      |
| ticket.assign             | Khóa Staff và ticket theo thứ tự nhất quán; kiểm tra role, active và OPEN.                                  |
| ticket.change_status      | Khóa ticket; kiểm tra owner/assignee và transition hợp lệ, rồi cập nhật.                                    |
| comment.create            | Khóa ticket; kiểm tra phạm vi truy cập và chưa CLOSED trước khi insert.                                     |
| user.change_role / active | Khóa tuần tự thay đổi quản trị (ví dụ advisory transaction lock), kiểm tra Admin cuối và ticket đang xử lý. |
| ticket.list / statistics  | Áp dụng điều kiện quyền trước lọc/phân trang; thống kê GROUP BY status, bổ sung 0 cho trạng thái thiếu.     |

Mỗi mutation chạy trong một transaction; service hoặc unit of work quản lý commit/rollback, repository không commit. Với SQLAlchemy sync, tránh mở db.begin() sau khi cùng session đã autobegin; xác thực bằng session riêng hoặc thiết lập transaction boundary từ đầu request. Row lock và kiểm tra trạng thái phải nằm cùng transaction.

Transition: OPEN → IN_PROGRESS chỉ assignee; IN_PROGRESS → RESOLVED chỉ assignee; RESOLVED → CLOSED chỉ owner. Không cho phép chuyển khác. Khi thay đổi role/active Staff, khóa user trước khi kiểm tra ticket đang được giao; assignment cũng khóa user trước ticket để tránh race.

## 10. Response schemas

Các ví dụ JSON dưới đây minh họa cấu trúc dữ liệu trả về.

### UserResponse

```json
{
    "id": "11111111-1111-4111-8111-111111111111",
    "email": "user@example.com",
    "full_name": "Example User",
    "role": "USER",
    "is_active": true,
    "created_at": "2026-12-19T03:00:00Z"
}
```

### TicketResponse

```json
{
    "id": "22222222-2222-4222-8222-222222222222",
    "user_id": "11111111-1111-4111-8111-111111111111",
    "assigned_to": null,
    "title": "Cannot log in",
    "description": "Unable to access my account.",
    "priority": "MEDIUM",
    "status": "OPEN",
    "created_at": "2026-12-19T03:00:00Z",
    "updated_at": "2026-12-19T03:00:00Z"
}
```

### CommentResponse

```json
{
    "id": "33333333-3333-4333-8333-333333333333",
    "ticket_id": "22222222-2222-4222-8222-222222222222",
    "user_id": "11111111-1111-4111-8111-111111111111",
    "content": "Please help me resolve this issue.",
    "created_at": "2026-12-19T03:00:00Z"
}
```

### PaginatedResponse (ví dụ danh sách ticket)

```json
{
    "items": [
        {
            "id": "22222222-2222-4222-8222-222222222222",
            "user_id": "11111111-1111-4111-8111-111111111111",
            "assigned_to": null,
            "title": "Cannot log in",
            "description": "Unable to access my account.",
            "priority": "MEDIUM",
            "status": "OPEN",
            "created_at": "2026-12-19T03:00:00Z",
            "updated_at": "2026-12-19T03:00:00Z"
        }
    ],
    "page": 1,
    "size": 20,
    "total": 1
}
```

### StatisticsResponse

```json
{
    "total": 1,
    "by_status": {
        "OPEN": 1,
        "IN_PROGRESS": 0,
        "RESOLVED": 0,
        "CLOSED": 0
    }
}
```

## 11. Testing plan

| **Test**                  | **Expected result**                                                                                             |
|---------------------------|-----------------------------------------------------------------------------------------------------------------|
| Register / login / logout | Email trùng → 409; sai password → 401; cookie sau logout hoặc hết TTL → 401; Redis lỗi → 503; origin sai → 403. |
| Access control            | User khác / Staff không được giao → 404; non-admin phân công → 403.                                             |
| Ticket workflow           | Luồng hợp lệ → 200/201; đóng sớm hoặc chuyển lùi → 409.                                                         |
| Assignment                | Staff inactive/sai role → 400; ticket không OPEN → 409.                                                         |
| Comments                  | Thêm vào CLOSED → 409; không có quyền xem → 404.                                                                |
| Admin safeguards          | Admin cuối không bị vô hiệu hóa; Staff có ticket đang xử lý không bị đổi role/active → 409.                     |
| Search / statistics       | Lọc đúng phạm vi, pagination chính xác, trạng thái trống có count=0.                                            |
| Concurrency               | Hai request đổi trạng thái cạnh tranh: chỉ transition hợp lệ được commit.                                       |

## 12. Deployment & kế hoạch 2 ngày

Thiết lập .env (DATABASE_URL, REDIS_URL, SESSION_TTL_SECONDS=86400, COOKIE_SECURE, ALLOWED_ORIGINS); docker compose up -d postgres redis; pip install -r requirements.txt; alembic upgrade head; seed Admin; uvicorn backend.app.main:app --reload. Demo cùng origin tại http://127.0.0.1:8000/docs; browser tự gửi cookie. Test bằng DB và Redis riêng.

| **Thời gian** | **Deliverable**                                                                             |
|---------------|---------------------------------------------------------------------------------------------|
| Ngày 1        | Khởi tạo PostgreSQL/Redis, migration, session auth, user, ticket create/list/detail/update. |
| Ngày 2        | Assignment, transition, comment, thống kê, error handler, test và README.                   |

Definition of Done: migration chạy trên DB rỗng; seed và demo thành công 3 vai trò; các test quyền, session và workflow chính pass; README đủ hướng dẫn chạy. JWT, refresh token, frontend và notification ngoài MVP.
