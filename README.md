# Photo Management Backend

A FastAPI-based backend for a photo management system with SQLAlchemy for database integration, MinIO/S3 storage, EXIF extraction, and AI-generated descriptions using GPT-5.0.

## Features

- **FastAPI**: Modern, fast web framework for building APIs
- **SQLAlchemy**: SQL toolkit and ORM for database operations
- **PostgreSQL**: Production-ready database support
- **MinIO/S3 Storage**: Scalable file storage for photos
- **EXIF Extraction**: Automatic extraction of GPS coordinates (lat/lng) and camera metadata
- **AI Descriptions**: GPT-5.0 integration for generating photo descriptions
- **JWT Authentication**: Secure user authentication
- **Unit Tests**: Comprehensive test suite with pytest
- **Linting**: Code quality checks with ruff

## Project Structure

```
photo-management-backend/
├── app/
│   ├── api/              # API routes
│   │   ├── auth.py
│   │   ├── photos.py
│   │   └── router.py
│   ├── core/             # Core configuration
│   │   ├── config.py
│   │   ├── dependencies.py
│   │   ├── security.py
│   │   ├── storage.py
│   │   ├── exif.py       # EXIF extraction
│   │   └── ai.py         # GPT integration
│   ├── db/               # Database configuration
│   │   └── base.py
│   ├── models/           # SQLAlchemy models
│   │   ├── user.py
│   │   └── photo.py
│   ├── schemas/          # Pydantic schemas
│   │   ├── auth.py
│   │   ├── user.py
│   │   └── photo.py
│   └── main.py           # FastAPI application entry point
├── alembic/              # Database migrations
├── tests/                # Test files
├── scripts/               # Utility scripts
├── requirements.txt      # Python dependencies
├── pytest.ini           # Pytest configuration
├── ruff.toml            # Ruff linting configuration
└── README.md
```

## Prerequisites

- Python 3.11 or higher
- pip (Python package installer)
- git
- PostgreSQL (for production)
- MinIO or AWS S3 (for production storage)
- OpenAI API key (for AI descriptions)

## Setup Instructions

### 1. Create a Virtual Environment

```bash
cd photo-management-backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Environment Configuration

Create a `.env` file in the project root:

```env
ENVIRONMENT=development
DEBUG=true
DATABASE_URL=sqlite:///./photo_management.db
API_V1_PREFIX=/api/v1
PROJECT_NAME=Photo Management API
CORS_ORIGINS=http://localhost:3000,http://localhost:8000

# JWT
SECRET_KEY=your-secret-key-change-this-in-production

# S3/MinIO (optional for development)
USE_S3_STORAGE=false
S3_ENDPOINT_URL=
S3_ACCESS_KEY_ID=
S3_SECRET_ACCESS_KEY=
S3_BUCKET_NAME=photos

# OpenAI (required for AI descriptions)
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-5  # Falls back to gpt-4o if not available
```

### 4. Initialize the Database

For development with SQLite:
```bash
# Database will be created automatically on first run
```

For production with PostgreSQL:
```bash
# Run migrations
alembic upgrade head
```

### 5. Run the Application

```bash
uvicorn app.main:app --reload
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive API Docs (Swagger UI)**: http://localhost:8000/docs
- **Alternative API Docs (ReDoc)**: http://localhost:8000/redoc

### 6. Run Tests

```bash
pytest
# Or
./scripts/test.sh
```

### 7. Run Linter

```bash
ruff check app tests
# Or
./scripts/lint.sh
```

### 8. Run Both Linter and Tests

```bash
./scripts/lint-and-test.sh
```

## API Endpoints

### Authentication

- `POST /api/v1/auth/register` - Register a new user
- `POST /api/v1/auth/login` - Login and get access token
- `GET /api/v1/auth/me` - Get current user info

### Photos

- `POST /api/v1/photos/upload` - Upload a photo (with EXIF extraction and AI description)
- `GET /api/v1/photos/` - List all photos for current user
- `GET /api/v1/photos/{photo_id}` - Get a specific photo
- `GET /api/v1/photos/{photo_id}/download` - Download photo file
- `GET /api/v1/photos/{photo_id}/url` - Get presigned URL (S3 only)
- `PUT /api/v1/photos/{photo_id}` - Update photo metadata
- `DELETE /api/v1/photos/{photo_id}` - Delete a photo

## Photo Features

### EXIF Extraction

When a photo is uploaded, the system automatically extracts:
- GPS coordinates (latitude/longitude)
- Camera make and model
- Date taken
- Other EXIF metadata

### AI Description Generation

Photos are automatically analyzed using GPT-5.0 (or GPT-4o as fallback) to generate a one-paragraph description. The description is stored with the photo metadata.

## Database Models

### User

- `id` (Integer, Primary Key)
- `email` (String, Unique)
- `username` (String, Unique)
- `hashed_password` (String)
- `full_name` (String, Optional)
- `is_active` (Boolean)
- `is_superuser` (Boolean)
- `created_at` (DateTime)
- `updated_at` (DateTime)

### Photo

- `id` (Integer, Primary Key)
- `filename` (String)
- `file_path` (String) - S3 key or local path
- `file_size` (Integer) - Size in bytes
- `mime_type` (String)
- `latitude` (Float, Optional) - From EXIF GPS
- `longitude` (Float, Optional) - From EXIF GPS
- `ai_description` (Text, Optional) - GPT-generated description
- `uploaded_by_user_id` (Integer, Foreign Key)
- `camera_make` (String, Optional) - From EXIF
- `camera_model` (String, Optional) - From EXIF
- `date_taken` (String, Optional) - From EXIF
- `created_at` (DateTime)
- `updated_at` (DateTime)

## Testing

The test suite includes:
- Unit tests for all API endpoints
- Tests for CRUD operations
- Authentication tests
- Photo upload and EXIF extraction tests

Run tests with coverage:
```bash
pytest --cov=app --cov-report=html
```

## Linting

The project uses `ruff` for linting. Configuration is in `ruff.toml`.

To auto-fix issues:
```bash
ruff check --fix app tests
```

## Database Migrations

Using Alembic for database migrations:

```bash
# Create a migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## License

This project is open source and available under the MIT License.

