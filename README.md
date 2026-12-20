# Ticket Support API

Ticket Support là REST API hỗ trợ quy trình tiếp nhận, phân công và trao đổi khi xử lý ticket. Hệ thống sử dụng FastAPI, PostgreSQL, Redis và SQLAlchemy.

## Tính năng hiện tại

- Đăng ký, đăng nhập, đăng xuất bằng Redis session và cookie HttpOnly.
- Quản lý hồ sơ và danh sách tài khoản.
- Cập nhật vai trò và trạng thái hoạt động của tài khoản.
- Tạo, xem, cập nhật và phân công ticket.
- Cập nhật mức ưu tiên và trạng thái ticket.
- Xem và thêm bình luận cho ticket.
- Thống kê tài khoản và ticket theo vai trò, trạng thái, mức ưu tiên.
- Swagger UI và ReDoc được FastAPI cung cấp.

## Vai trò

| Vai trò | Quyền chính |
|---|---|
| `USER` | Tạo ticket; xem và cập nhật ticket thuộc quyền phạm vi của mình |
| `STAFF` | Xem và cập nhật ticket được phân công |
| `ADMIN` | Quản lý người dùng, phân công ticket và xem thống kê |

Vai trò đăng ký mặc định là `USER`. Không có seed Admin hay script tạo Admin trong repository hiện tại.

## Công nghệ

- Python và FastAPI
- Pydantic v2
- PostgreSQL 16
- SQLAlchemy 2
- Alembic
- Redis 7
- `pwdlib[argon2]` để mã hóa mật khẩu
- Docker Compose cho PostgreSQL và Redis
- Pytest

## Cấu trúc

```text
app/
├── core/         # Cấu hình, authentication dependency và exception
├── db/           # SQLAlchemy models, session, Redis và enum
└── modules/      # auth, user, ticket, comment, statistic
alembic/         # Migration database
tests/unit/      # Unit test bảo mật
docs/            # Tài liệu nghiệp vụ và kỹ thuật
```

## Yêu cầu môi trường

- Python 3.11+ khuyến nghị
- PostgreSQL 16
- Redis 7
- Docker hoặc PostgreSQL/Redis chạy local
- Task (khuyến nghị): <https://taskfile.dev/>

## Cài đặt

Tạo virtual environment và cài dependencies:

```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Tạo file cấu hình:

```powershell
Copy-Item .env.example .env
```

Các giá trị mặc định có thể dùng local:

```dotenv
APP_NAME=Ticket Support
DEBUG=True

POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=ticket_support
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres

REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0

SESSION_TTL=86400
SESSION_COOKIE_NAME=session_id
SESSION_COOKIE_SECURE=False
SESSION_COOKIE_SAMESITE=lax
```

## Khởi động infrastructure

Docker Compose chỉ khởi động PostgreSQL và Redis:

```powershell
docker compose up -d database redis
docker compose ps
```

Nếu đổi thông tin database trong `.env`, cập nhật cùng `POSTGRES_DB`, `POSTGRES_USER` và `POSTGRES_PASSWORD`.

## Migration database

Áp dụng migration hiện tại:

```powershell
alembic upgrade head
```

Hoặc khi cài Task:

```powershell
task upgrade
```

Các lệnh migration khác:

```powershell
task migrate -- "ten migration"
task downgrade
task current
task history
```

## Chạy API

```powershell
uvicorn app.main:app --reload
```

- API: <http://127.0.0.1:8000>
- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>
- Health check: <http://127.0.0.1:8000/health>

## Xác thực

1. Gửi `POST /api/v1/auth/register` để tạo tài khoản `USER`.
2. Gửi `POST /api/v1/auth/login` để nhận session cookie.
3. Gửi cookie `session_id` cho các endpoint yêu cầu đăng nhập.
4. Gửi `POST /api/v1/auth/logout` để xóa session.

Session được lưu trong Redis với khóa `session:<SHA-256(session_id)>`, hết hạn theo `SESSION_TTL`. Session ID thật không được lưu trong Redis.

## API chính

Base prefix của API là `/api/v1`.

| Nhóm | Method | Endpoint |
|---|---|---|
| Auth | `POST` | `/auth/register` |
| Auth | `POST` | `/auth/login` |
| Auth | `POST` | `/auth/logout` |
| Users | `GET` | `/users/me` |
| Users | `PATCH` | `/users/me` |
| Users | `GET` | `/users?page=1&size=20` |
| Users | `PATCH` | `/users/{user_id}/role` |
| Users | `PATCH` | `/users/{user_id}/active` |
| Tickets | `POST` | `/tickets` |
| Tickets | `GET` | `/tickets?page=1&size=20&status=&priority=&search=` |
| Tickets | `GET` | `/tickets/{ticket_id}` |
| Tickets | `PATCH` | `/tickets/{ticket_id}` |
| Tickets | `PATCH` | `/tickets/{ticket_id}/assign` |
| Tickets | `PATCH` | `/tickets/{ticket_id}/status` |
| Tickets | `PATCH` | `/tickets/{ticket_id}/priority` |
| Comments | `GET` | `/tickets/{ticket_id}/comments?page=1&size=20` |
| Comments | `POST` | `/tickets/{ticket_id}/comments` |
| Statistics | `GET` | `/statistics/users` |
| Statistics | `GET` | `/statistics/tickets` |

Chi tiết request và response xem trong Swagger UI.

## Kiểm thử

Chạy toàn bộ test:

```powershell
pytest
```

Chạy unit test bảo mật hiện có:

```powershell
pytest tests/unit/test_security.py
```

## Ghi chú implementation

- Backend và migration chưa được đóng gói trong Docker Compose; cần chạy ứng dụng bằng Uvicorn trên máy.
- Chưa có script seed tài khoản Admin.
- Chưa có cơ chế refresh token hoặc JWT.
- Chưa có CSRF middleware allowlist riêng; cookie được cấu hình `HttpOnly`, `Secure` và `SameSite`.
- Workflow ticket hiện cho phép cập nhật trạng thái thông qua endpoint status; endpoint chưa tự kiểm tra đầy đủ ràng buộc OPEN → IN_PROGRESS → RESOLVED → CLOSED.
- Chi tiết triển khai và quy tắc hiện hành xem trong [technical.md](docs/technical.md) và [business.md](docs/business.md).