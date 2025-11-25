# GitHub Setup Instructions

This guide will help you push the photo-management-backend to GitHub.

## Step 1: Create a GitHub Repository

1. Go to [GitHub](https://github.com) and sign in
2. Click the **"+"** icon in the top right → **"New repository"**
3. Fill in the repository details:
   - **Repository name**: `photo-management-backend` (or your preferred name)
   - **Description**: "FastAPI backend for photo management with EXIF extraction and AI descriptions"
   - **Visibility**: Choose Public or Private
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
4. Click **"Create repository"**

## Step 2: Add Remote and Push

After creating the repository, GitHub will show you commands. Use these commands:

```bash
cd /Users/jed/source/photo-management-backend

# Add the remote repository (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/photo-management-backend.git

# Or if you prefer SSH:
# git remote add origin git@github.com:YOUR_USERNAME/photo-management-backend.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 3: Verify

1. Go to your GitHub repository page
2. You should see all your files uploaded
3. The repository is now ready for Railway deployment!

## Alternative: Using GitHub CLI

If you have GitHub CLI installed:

```bash
cd /Users/jed/source/photo-management-backend
gh repo create photo-management-backend --public --source=. --remote=origin --push
```

## Next Steps

After pushing to GitHub:

1. **Set up Railway deployment** (see `RAILWAY_DEPLOYMENT.md`)
2. **Configure environment variables** in Railway
3. **Connect PostgreSQL and MinIO** services
4. **Deploy!**

## Branch Protection (Optional)

Consider setting up branch protection rules:
1. Go to repository → **Settings** → **Branches**
2. Add rule for `main` branch
3. Require pull request reviews before merging
4. Require status checks to pass (for CI/CD)

## GitHub Actions CI/CD (Optional)

You can add a `.github/workflows/ci.yml` file to run tests on every push:

```yaml
name: CI

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install --upgrade pip
        pip install -r requirements.txt
    
    - name: Run linter
      run: ruff check app tests
    
    - name: Run tests
      run: pytest tests/ -v
```

