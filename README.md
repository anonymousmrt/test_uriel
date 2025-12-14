# CSV Data Transformer API

REST API service để xử lý CSV files chứa transaction data, áp dụng business logic transformations và trả về kết quả aggregated qua API endpoints.

## Architecture Overview

Dự án được xây dựng theo **Clean Architecture** pattern (Cosmic Python), tách biệt các concerns thành các layers độc lập:

```
src/
├── domain/              # Business entities và value objects
│   ├── entities.py      # Transaction, FileMetadata entities
│   ├── value_objects.py # Currency, DateRange, Category
│   └── repositories.py  # Abstract repository interfaces (FileRepository, TransactionRepository, FileStorage)
├── application/         # Use cases và business logic
│   ├── dependencies.py  # Dependency Container (quản lý dependencies)
│   ├── services/        # FileService, TransactionService
│   ├── use_cases/       # UploadFileUseCase, GetFileSummaryUseCase, etc.
│   └── dto.py           # Data Transfer Objects
├── infrastructure/      # Repositories, file storage, database
│   ├── database.py      # MySQL setup với SQLAlchemy
│   ├── file_storage.py  # LocalFileStorage (implementation của FileStorage)
│   ├── auth.py          # JWT token generation và validation
│   ├── models.py        # SQLAlchemy models
│   └── repositories/     # Repository implementations (MySQLFileRepository, MySQLTransactionRepository)
└── presentation/        # API routes, handlers, DTOs
    ├── routes/          # auth.py, files.py (API endpoints)
    ├── middleware.py    # JWT authentication middleware
    ├── schemas.py       # Pydantic models cho request/response
    └── exceptions.py    # Custom exception handlers
```

### Data Flow

```
Request → Presentation (FastAPI routes) 
       → Application (DependencyContainer → Use cases/Services)
       → Domain (Abstract Interfaces)
       → Infrastructure (Implementations)
       → Domain (Entities)
```

### Dependency Flow (Dependency Inversion Principle)

```
Presentation Layer
    ↓ (chỉ import)
Application Layer (DependencyContainer)
    ↓ (tạo và inject)
Infrastructure Layer (implementations)
    ↓ (implement)
Domain Layer (interfaces)
```

**Nguyên tắc**: High-level modules (Presentation, Application) không phụ thuộc vào low-level modules (Infrastructure). Tất cả đều phụ thuộc vào abstractions (interfaces trong Domain layer).

### Design Patterns

- **Repository Pattern**: Abstract data access layer, cho phép dễ dàng thay đổi database implementation
- **Dependency Injection**: Services inject repositories thông qua constructor
- **Dependency Container Pattern**: Quản lý tất cả dependencies trong Application layer, tách biệt Presentation khỏi Infrastructure
- **Dependency Inversion Principle**: High-level modules không phụ thuộc vào low-level modules, tất cả phụ thuộc vào abstractions
- **Use Case Pattern**: Business logic được encapsulate trong use cases
- **DTO Pattern**: Pydantic schemas cho API layer để tách biệt domain models và API contracts

### Layer Responsibilities

1. **Domain Layer**: 
   - Chứa business entities và rules
   - Định nghĩa abstract interfaces (FileRepository, TransactionRepository, FileStorage)
   - **KHÔNG phụ thuộc** vào bất kỳ layer nào khác

2. **Application Layer**: 
   - Chứa business logic và use cases
   - **DependencyContainer**: Quản lý tất cả dependencies, tạo Infrastructure implementations
   - Chỉ phụ thuộc vào Domain layer (abstract interfaces)

3. **Infrastructure Layer**: 
   - Implement các repository interfaces từ Domain layer
   - Database, file storage, external services implementations
   - Phụ thuộc vào Domain layer (implement interfaces)

4. **Presentation Layer**: 
   - API endpoints, request/response handling, authentication
   - Chỉ import từ Application layer (DependencyContainer)
   - **KHÔNG import** trực tiếp từ Infrastructure layer

## Setup Instructions

### Prerequisites

- Docker và Docker Compose (khuyến nghị)
- Hoặc Python 3.12+ nếu chạy local

### Cách 1: Sử dụng Docker (Khuyến nghị)

Docker đảm bảo môi trường đồng bộ cho tất cả developers.

#### Quick Start

```bash
# Clone repository
git clone <repository-url>
cd test_uriel

# Build và start container
docker compose up --build

# Hoặc chạy ở background
docker compose up -d --build
```

Application sẽ chạy tại `http://localhost:8000`

#### Các lệnh Docker thường dùng

```bash
# Start containers
docker compose up

# Start ở background
docker compose up -d

# Stop containers
docker compose down

# Rebuild containers (khi có thay đổi code)
docker compose up --build

# Xem logs
docker compose logs -f

# Xem logs của service cụ thể
docker compose logs -f api

# Chạy commands trong container
docker compose exec api bash

# Chạy tests trong container
docker compose exec api pytest

# Stop và xóa volumes (xóa data)
docker compose down -v
```

#### Environment Variables

1. Copy file `.env.example` thành `.env`:
```bash
cp .env.example .env
```

2. Chỉnh sửa file `.env` với các giá trị phù hợp:
```env
# Database Connection
DB_HOST=mysql
DB_PORT=3306
DB_USER=csv_user
DB_PASSWORD=csv_password
DB_NAME=csv_transformer

# MySQL Container Configuration
MYSQL_ROOT_PASSWORD=root_password

# Test Database Configuration (optional, có default values)
# Test database được sử dụng khi chạy pytest
# Nếu không set, sẽ sử dụng giá trị từ DB_* variables
TEST_DB_NAME=csv_transformer_test
TEST_DB_HOST=mysql
TEST_DB_PORT=3306
TEST_DB_USER=csv_user
TEST_DB_PASSWORD=csv_password
```

**Lưu ý**: 
- Các config khác (SECRET_KEY, AUTH_*, etc.) có default values trong `docker compose.yml`, chỉ cần set trong `.env` nếu muốn override.
- Test database config (`TEST_DB_*`) là optional. Nếu không set, sẽ sử dụng giá trị từ `DB_*` variables với database name là `csv_transformer_test`.

**Lưu ý**: 
- File `.env` đã được ignore trong `.gitignore`, không commit lên git.
- Database sẽ được tự động tạo khi container MySQL start lần đầu.
- Database migrations sẽ tự động chạy khi API container start (sử dụng Alembic).
- Permissions cho uploads directory sẽ được tự động fix khi container start (qua entrypoint script).

### Cách 2: Chạy Local (Development)

Nếu muốn chạy local không dùng Docker:

```bash
# Tạo virtual environment
python3.12 -m venv venv
source venv/bin/activate  # Linux/Mac
# hoặc venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Tạo directories
mkdir -p uploads data

# Start application
uvicorn src.main:app --reload
```

### Environment Variables (Local Development)

Nếu chạy local không dùng Docker, cần setup MySQL và tạo file `.env`:

```env
# Database Connection
DB_HOST=localhost
DB_PORT=3306
DB_USER=csv_user
DB_PASSWORD=csv_password
DB_NAME=csv_transformer

# MySQL Container Configuration (không cần nếu không dùng Docker)
MYSQL_ROOT_PASSWORD=root_password
```

**Lưu ý**: 
- Cần tạo MySQL database và user trước khi chạy application.
- Các config khác (SECRET_KEY, AUTH_*, etc.) có default values trong code, chỉ cần set nếu muốn override.
- Chạy migrations: `alembic upgrade head` (hoặc migrations sẽ tự động chạy khi start app)

## Database Migrations

Project sử dụng **Alembic** để quản lý database schema migrations:

**Lưu ý**: Migrations sẽ tự động chạy khi API container start (trong `lifespan` event của FastAPI).

Nếu cần chạy migrations thủ công hoặc tạo migration mới, có thể sử dụng `alembic` command trực tiếp (đã được cấu hình tự động):

```bash
# Xem migration hiện tại
docker compose exec api alembic current

# Chạy migrations
docker compose exec api alembic upgrade head

# Xem migration history
docker compose exec api alembic history

# Tạo migration mới
docker compose exec api alembic revision --autogenerate -m "Description"

# Downgrade migration
docker compose exec api alembic downgrade -1
```

**Lưu ý**: 
- Alias cho `alembic` command đã được tự động cấu hình trong container để tránh conflict với thư mục `alembic/` local.
- Migrations sẽ tự động chạy khi API container start (trong `lifespan` event của FastAPI).

## API Documentation

FastAPI tự động generate interactive API documentation:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI JSON**: `http://localhost:8000/openapi.json`

### Authentication

Tất cả endpoints (trừ `/auth/token`) yêu cầu JWT token trong header:
```
Authorization: Bearer <token>
```

#### POST /auth/token

Generate JWT token. Credentials được config qua environment variables:
- `AUTH_USERNAME` (default: "admin")
- `AUTH_PASSWORD` (default: "admin")

**Request:**
```json
{
  "username": "admin",
  "password": "admin"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### File Upload

#### POST /v1/files/upload

Upload CSV file chứa transaction data.

**Request:**
- Content-Type: `multipart/form-data`
- Body: `file` (CSV file)

**Response:**
```json
{
  "id": "uuid",
  "filename": "transactions.csv",
  "size": 1024,
  "upload_time": "2025-01-15"
}
```

**CSV Format:**
```csv
transaction_id,date,category,amount,currency
TXN001,2025-01-15,electronics,150.00,USD
TXN002,2025-01-15,groceries,45.50,USD
```

### File Operations

#### GET /v1/files

List tất cả uploaded files.

**Response:**
```json
{
  "files": [
    {
      "id": "uuid",
      "filename": "transactions.csv",
      "size": 1024,
      "upload_time": "2025-12-13T17:04:02.451678"
    }
  ]
}
```

#### GET /v1/files/{file_id}/summary

Get aggregated summary cho transactions trong file.

**Response:**
```json
{
  "file_id": "uuid",
  "total_transactions": 3,
  "total_amount": 495.49,
  "currency": "USD",
  "date_range": {
    "start": "2025-01-15",
    "end": "2025-01-16"
  },
  "by_category": [
    {
      "category": "electronics",
      "count": 2,
      "total": 449.99
    },
    {
      "category": "groceries",
      "count": 1,
      "total": 45.5
    }
  ]
}
```

#### GET /v1/files/{file_id}/transactions

Get paginated transaction list với optional filters.

**Query Parameters:**
- `category` (optional): Filter by category
- `date_from` (optional): Filter from date (YYYY-MM-DD)
- `date_to` (optional): Filter to date (YYYY-MM-DD)
- `page` (default: 1): Page number
- `page_size` (default: 20, max: 100): Items per page

**Response:**
```json
{
  "transactions": [
    {
      "transaction_id": "TXN001",
      "date": "2025-01-15",
      "category": "electronics",
      "amount": 150.00,
      "currency": "USD"
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 3
}
```

## Testing

Project sử dụng **pytest** với test database riêng (`csv_transformer_test`) để đảm bảo tests không ảnh hưởng đến database chính.

### Test Database Setup

Test database (`csv_transformer_test`) được tự động tạo khi MySQL container start lần đầu (qua `docker-entrypoint-initdb.d/init-test-db.sql`).

**Lưu ý**: Tests sử dụng transaction rollback để đảm bảo clean state cho mỗi test, không cần cleanup thủ công.

### Run Tests với Docker

```bash
# Run all tests
docker compose exec api pytest

# Run với coverage
docker compose exec api pytest --cov=src --cov-report=html

# Run với verbose output
docker compose exec api pytest -v

# Run specific test file
docker compose exec api pytest tests/unit/test_file_service.py

# Run integration tests
docker compose exec api pytest tests/integration/

# Run benchmark tests
docker compose exec api pytest tests/benchmark/

# Run tests với specific marker
docker compose exec api pytest -m unit
```

### Run Tests Local

Nếu chạy local, cần đảm bảo test database đã được tạo:

```bash
# Tạo test database (nếu chưa có)
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS csv_transformer_test;"

# Set environment variables cho test database
export TEST_DB_NAME=csv_transformer_test
export TEST_DB_HOST=localhost
export TEST_DB_PORT=3306
export TEST_DB_USER=csv_user
export TEST_DB_PASSWORD=csv_password

# Run all tests
pytest

# Run với coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/unit/test_file_service.py

# Run integration tests
pytest tests/integration/
```

### Test Structure

- `tests/unit/`: Unit tests cho services và use cases
  - `test_file_service.py`: Tests cho FileService
  - `test_transaction_service.py`: Tests cho TransactionService
- `tests/integration/`: Integration tests cho file upload flow end-to-end
  - `test_file_upload_flow.py`: End-to-end tests cho file upload, summary, và transactions
- `tests/benchmark/`: Performance benchmark tests
  - `test_performance.py`: Performance và throughput tests
- `tests/conftest.py`: Pytest fixtures và configuration
  - `setup_test_database`: Session-scoped fixture tạo test database và tables
  - `db_session`: Function-scoped fixture với transaction rollback
  - `client`: TestClient fixture với test database
  - `auth_token`: Fixture tạo JWT token cho tests
  - `sample_csv_content`: Fixture cung cấp sample CSV data

### Test Fixtures

Tests sử dụng các fixtures từ `conftest.py`:

- **`setup_test_database`**: Tự động tạo test database và tables khi test session bắt đầu
- **`db_session`**: Cung cấp database session với transaction rollback sau mỗi test
- **`client`**: FastAPI TestClient với test database dependency override
- **`auth_token`**: JWT token để test authenticated endpoints
- **`sample_csv_content`**: Sample CSV content để test file upload

### Environment Variables cho Tests

Tests sử dụng các environment variables sau (có default values):

- `TEST_DB_NAME`: Test database name (default: `csv_transformer_test`)
- `TEST_DB_HOST`: Test database host (default: `mysql`)
- `TEST_DB_PORT`: Test database port (default: `3306`)
- `TEST_DB_USER`: Test database user (default: `csv_user`)
- `TEST_DB_PASSWORD`: Test database password (default: `csv_password`)

**Lưu ý**: Trong Docker, các giá trị này được set tự động. Nếu chạy local, có thể override qua environment variables.

## Performance Benchmarks

### Test Environment
- Python 3.12
- FastAPI 0.124.4 với uvicorn
- MySQL 8.0 database
- Alembic migrations
- Test với sample file: 10 transactions


### Benchmark Results

Các số liệu dưới đây được đo thực tế trên môi trường test với Docker container.

#### File Upload
- **Average Response Time**: 83.38ms
- **Throughput**: 11.99 requests/second (single instance)
- **Response Time Range**: 38.40ms - 380.94ms

#### Get Summary
- **Average Response Time**: 8.02ms
- **Throughput**: 124.63 requests/second
- **Response Time Range**: 6.86ms - 14.73ms

#### Get Transactions (paginated)
- **Average Response Time**: 8.57ms (20 items per page)
- **Throughput**: 116.69 requests/second
- **Response Time Range**: 8.07ms - 11.15ms

### Benchmark Methodology

Benchmarks được đo bằng:
- Custom Python script với `httpx` và `time` module
- 10 requests cho File Upload
- 50 requests cho Get Summary
- 30 requests cho Get Transactions
- Tính toán average, min, max response time và throughput

**Test Conditions:**
- Single instance, no load balancing
- MySQL 8.0 database (Docker container)
- Local file system storage
- No caching layer
- Sample file: 10 transactions
- Test chạy trong Docker container (csv-transformer-api)

**Measurement Date**: December 2024

**Note**: Performance có thể được cải thiện với:
- Database connection pooling (đã có trong SQLAlchemy)
- Caching layer (Redis)
- Async file I/O
- Database indexing optimization (đã có indexes trên transaction_id, date, category, file_id)
- Load balancing cho multiple instances

## Error Handling

Application sử dụng consistent error response format:

```json
{
  "detail": "Error message"
}
```

### HTTP Status Codes

- `200`: Success
- `400`: Bad Request (invalid file format, validation errors)
- `401`: Unauthorized (invalid/missing token)
- `404`: Not Found (file not found)
- `500`: Internal Server Error

## Sample Data

File `sample_transactions.csv` chứa sample data với 10 transactions để test API.

## Development

### Code Style

- Type hints throughout (strict mode)
- Follow PEP 8
- Use black for formatting (optional)

### Project Structure

```
test_uriel/
├── src/                 # Source code
├── tests/               # Test files
├── uploads/             # Uploaded files storage (mounted in Docker)
├── alembic/             # Database migrations
│   ├── versions/        # Migration files
│   └── env.py           # Alembic configuration
├── requirements.txt     # Dependencies
├── pyproject.toml       # Project configuration (type checking, pytest)
├── Dockerfile           # Docker image definition
├── docker compose.yml   # Docker Compose configuration
├── docker-entrypoint.sh # Container entrypoint script
├── .dockerignore        # Docker ignore file
├── .env.example         # Example environment variables
├── alembic.ini          # Alembic configuration file
├── sample_transactions.csv  # Sample data
└── README.md            # This file
```

## License

This project is for assessment purposes only.
