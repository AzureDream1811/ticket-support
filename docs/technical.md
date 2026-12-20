# Ticket Support System - Technical Document

Phiên bản 1.0 • Cập nhật theo repository hiện tại

## 1. Kiến trúc

Project là modular monolith:

```text
FastAPI
  └── Router
      └── Service
          └── Repository
              └── SQLAlchemy
                  └── PostgreSQL

Redis
  └── Session ID → user ID
```

- API khởi tạo trong `app/main.py`.
- Router nằm trong từng module.
- Service chứa nghiệp vụ.
- Repository thực hiện truy vấn SQLAlchemy.
- PostgreSQL lưu dữ liệu; Redis lưu session.
- Docker Compose hiện chỉ khởi động PostgreSQL và Redis.

## 2. Công nghệ

| Thành phần | Công nghệ |
|---|---|
| Runtime | Python, Uvicorn |
| API | FastAPI |
| Validation | Pydantic v2, EmailStr |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy 2 |
| Migration | Alembic |
| Session | Redis 7 |
| Password | `pwdlib[argon2]` |
| Test | pytest |
| Container | Docker Compose |

## 3. Cấu trúc source

```text
app/
├── core/         # Config, dependencies, exceptions, security
├── db/           # Models, enums, PostgreSQL và Redis
└── modules/
    ├── auth/
    ├── user/
    ├── ticket/
    ├── comment/
    └── statistic/
alembic/
tests/unit/
docs/
.env.example
docker-compose.yml
requirements.txt
Taskfile.yml
```

## 4. Cấu hình

`app/core/config.py` đọc `.env` và biến môi trường.

| Biến | Mặc định |
|---|---|
| `APP_NAME` | `Ticket Support` |
| `DEBUG` | `True` |
| `POSTGRES_HOST` | `localhost` |
| `POSTGRES_PORT` | `5432` |
| `POSTGRES_DB` | `ticket_support` |
| `POSTGRES_USER` | `postgres` |
| `POSTGRES_PASSWORD` | `postgres` |
| `REDIS_HOST` | `localhost` |
| `REDIS_PORT` | `6379` |
| `REDIS_PASSWORD` | trống |
| `REDIS_DB` | `0` |
| `SESSION_TTL` | `86400` |
| `SESSION_COOKIE_NAME` | `session_id` |
| `SESSION_COOKIE_SECURE` | `False` |
| `SESSION_COOKIE_SAMESITE` | `lax` |

Database URL: `postgresql+psycopg://<user>:<password>@<host>:<port>/<db>`.

Redis URL: `redis://:<password>@<host>:<port>/<db>` hoặc không có password.

## 5. Schema database

Migration `1859aa273f8e_init_schema.py` tạo ba bảng.

### `users`

- `id`: UUID primary key
- `email`: varchar(254), unique
- `hashed_password`: varchar(255)
- `full_name`: varchar(100)
- `role`: enum `USER`, `STAFF`, `ADMIN`
- `is_active`: boolean
- `created_at`, `updated_at`: timestamp

### `tickets`

- `id`: UUID primary key
- `user_id`: foreign key đến `users`, RESTRICT
- `assigned_to_id`: foreign key tùy chọn đến `users`, SET NULL
- `title`: varchar(200)
- `description`: text
- `priority`: `LOW`, `MEDIUM`, `HIGH`, `URGENT`
- `status`: `OPEN`, `IN_PROGRESS`, `RESOLVED`, `CLOSED`
- `created_at`, `updated_at`: timestamp

### `comments`

- `id`: UUID primary key
- `ticket_id`: foreign key đến `tickets`, RESTRICT
- `user_id`: foreign key đến `users`, RESTRICT
- `content`: text
- `created_at`: timestamp

## 6. Authentication

### Đăng ký

- Validate email bằng `EmailStr`.
- Password dài 8–128 ký tự.
- Role mặc định `USER`.
- Password dùng Argon2.
- Email trùng trả HTTP 409.

### Đăng nhập

- Tìm user theo email.
- Sai email/password trả HTTP 404 trong implementation hiện tại.
- Tạo session ID bằng `secrets.token_urlsafe(32)`.
- Redis key: `session:<SHA-256(session_id)>`.
- Redis value: UUID của user.
- TTL: `SESSION_TTL`.
- Cookie mặc định: HttpOnly, `SameSite=lax`, `Path=/`.

### Dependency xác thực

`get_current_user`:

1. Đọc cookie `session_id`.
2. Tra Redis bằng session key đã hash.
3. Lấy user từ PostgreSQL.
4. Từ chối user không hoạt động.

`require_role` kiểm tra role cho `ADMIN` hoặc tổ hợp `USER`/`STAFF`.

## 7. API specification

Base path: `/api/v1`.

| Method | Path | Quyền |
|---|---|---|
| `POST` | `/auth/register` | Public |
| `POST` | `/auth/login` | Public |
| `POST` | `/auth/logout` | Cookie tùy chọn |
| `GET` | `/users/me` | Auth |
| `PATCH` | `/users/me` | Auth |
| `GET` | `/users?page=1&size=20` | Admin |
| `PATCH` | `/users/{user_id}/role` | Admin |
| `PATCH` | `/users/{user_id}/active` | Admin |
| `POST` | `/tickets` | Auth |
| `GET` | `/tickets` | Auth |
| `GET` | `/tickets/{ticket_id}` | Auth |
| `PATCH` | `/tickets/{ticket_id}` | Auth |
| `PATCH` | `/tickets/{ticket_id}/assign` | Admin |
| `PATCH` | `/tickets/{ticket_id}/status` | Auth |
| `PATCH` | `/tickets/{ticket_id}/priority` | Auth |
| `GET` | `/tickets/{ticket_id}/comments` | Auth |
| `POST` | `/tickets/{ticket_id}/comments` | Auth |
| `GET` | `/statistics/users` | Admin |
| `GET` | `/statistics/tickets` | Admin |
| `GET` | `/health` | Public |

### Bộ lọc ticket

`GET /tickets` hỗ trợ:

- `page`, mặc định `1`
- `size`, mặc định `20`, tối đa `100`
- `status`
- `priority`
- `search`: tìm trong title và description, không phân biệt hoa thường

Response danh sách:

```json
{
  "tickets": [],
  "total": 0,
  "page": 1,
  "size": 20
}
```

Comment list có cấu trúc tương tự với trường `comments`.

### Request mẫu

```json
{"title": "Không đăng nhập được", "description": "Nhận thông báo tài khoản không hợp lệ"}
```

```json
{"status": "IN_PROGRESS"}
```

```json
{"priority": "HIGH"}
```

```json
{"assigned_to_id": "11111111-1111-4111-8111-111111111111"}
```

## 8. Response và error

`AppException` được chuyển thành:

```json
{
  "message": "Resource not found"
}
```

| HTTP | Ý nghĩa |
|---|---|
| `400` | Request/logic nghiệp vụ không hợp lệ |
| `401` | Thiếu hoặc sai session |
| `403` | Role hoặc trạng thái tài khoản không cho phép |
| `404` | User, ticket hoặc session không hợp lệ |
| `409` | Conflict nghiệp vụ |
| `422` | Pydantic validation |

FastAPI validation mặc định có thể dùng cấu trúc riêng ngoài `app_exception_handler`.

## 9. Giới hạn implementation

- Chưa enforce ma trận đầy đủ cho OPEN → IN_PROGRESS → RESOLVED → CLOSED.
- Chưa có row locking hoặc bảo vệ Admin cuối cùng.
- Chưa có seed Admin.
- Chưa có integration test cho PostgreSQL, Redis và authorization.
- Chưa có JWT hoặc refresh token.
- Chưa có CSRF middleware riêng.
- Docker Compose chưa chạy FastAPI.

## 10. Chạy local

```powershell
Copy-Item .env.example .env
docker compose up -d database redis
alembic upgrade head
uvicorn app.main:app --reload
```

- Swagger: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- Health: `http://127.0.0.1:8000/health`
