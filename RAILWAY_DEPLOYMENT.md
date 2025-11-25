# Railway Deployment Guide

This guide walks you through deploying your Photo Management Backend to Railway with PostgreSQL and MinIO.

## Prerequisites

- GitHub repository with your code
- Railway account ([railway.app](https://railway.app))
- PostgreSQL database service on Railway
- MinIO service on Railway (for photo storage)
- OpenAI API key (for AI descriptions)

## Step 1: Create a New Project on Railway

1. Go to [railway.app](https://railway.app) and sign in
2. Click **"New Project"**
3. Select **"Deploy from GitHub repo"**
4. Choose your repository: `your-username/photo-management-backend`
5. Railway will automatically detect your `Dockerfile` and start building

## Step 2: Add PostgreSQL Database

1. In your Railway project, click **"New"** → **"Database"** → **"Add PostgreSQL"**
2. Railway will automatically provide a `DATABASE_URL` environment variable

## Step 3: Add MinIO Storage

1. In your Railway project, click **"New"** → **"Database"** → **"Add MinIO"**
2. Railway will provide MinIO credentials:
   - `ROOT_USER` - MinIO root username
   - `ROOT_PASSWORD` - MinIO root password
3. Get the MinIO endpoint URL from the **"Networking"** tab

## Step 4: Configure Environment Variables

Go to your backend service → **"Variables"** tab and add:

### Required Variables

| Variable Name | Value | Description |
|--------------|-------|-------------|
| `DATABASE_URL` | (Auto-provided) | PostgreSQL connection string |
| `ENVIRONMENT` | `production` | Set to production mode |
| `DEBUG` | `false` | Disable debug mode |
| `SECRET_KEY` | (Generate one) | JWT secret key |
| `CORS_ORIGINS` | `https://your-frontend.com` | Frontend URL(s), comma-separated |
| `OPENAI_API_KEY` | `your-openai-api-key` | OpenAI API key for GPT descriptions |
| `USE_S3_STORAGE` | `true` | Enable MinIO/S3 storage |
| `S3_ENDPOINT_URL` | `<from-minio-networking>` | MinIO endpoint URL |
| `MINIO_ROOT_USER` | `<from-minio-service>` | Copy from MinIO service `ROOT_USER` |
| `MINIO_ROOT_PASSWORD` | `<from-minio-service>` | Copy from MinIO service `ROOT_PASSWORD` |
| `S3_BUCKET_NAME` | `photos` | Bucket name for photos |

### Optional Variables

| Variable Name | Default Value | Description |
|--------------|---------------|-------------|
| `OPENAI_MODEL` | `gpt-5` | GPT model (falls back to gpt-4o) |
| `OPENAI_MAX_TOKENS` | `200` | Max tokens for descriptions |
| `S3_REGION` | `us-east-1` | S3 region |
| `S3_USE_SSL` | `true` | Use SSL for MinIO |
| `S3_VERIFY_SSL` | `true` | Verify SSL certificates |

### Generating SECRET_KEY

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Step 5: Deploy

Railway will automatically:
1. Build your Docker image
2. Run database migrations (`alembic upgrade head`)
3. Start the application

## Step 6: Verify Deployment

1. **Health Check:**
   ```bash
   curl https://your-app-name.up.railway.app/health
   ```

2. **API Docs:**
   Visit `https://your-app-name.up.railway.app/docs`

3. **Test Upload:**
   ```bash
   curl -X POST https://your-app-name.up.railway.app/api/v1/photos/upload \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -F "file=@test.jpg"
   ```

## Frontend Deployment

Deploy the frontend separately and set:
- `VITE_API_BASE_URL=https://your-backend.up.railway.app/api/v1`

## Support

- Railway Docs: [docs.railway.app](https://docs.railway.app)
- Check application logs in Railway dashboard

