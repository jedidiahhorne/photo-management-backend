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

## Step 2: Set Up SSH Key (if not already done)

If you haven't set up SSH keys for GitHub:

1. **Check if you have an SSH key:**
   ```bash
   ls -al ~/.ssh
   ```
   Look for `id_rsa.pub` or `id_ed25519.pub`

2. **Generate a new SSH key (if needed):**
   ```bash
   ssh-keygen -t ed25519 -C "your_email@example.com"
   # Press Enter to accept default file location
   # Optionally set a passphrase
   ```

3. **Add SSH key to ssh-agent:**
   ```bash
   eval "$(ssh-agent -s)"
   ssh-add ~/.ssh/id_ed25519
   ```

4. **Copy your public key:**
   ```bash
   cat ~/.ssh/id_ed25519.pub
   # Copy the output
   ```

5. **Add to GitHub:**
   - Go to GitHub → Settings → SSH and GPG keys
   - Click "New SSH key"
   - Paste your public key
   - Click "Add SSH key"

6. **Test SSH connection:**
   ```bash
   ssh -T git@github.com
   ```
   You should see: "Hi USERNAME! You've successfully authenticated..."

## Step 3: Add Remote and Push

After creating the repository, use SSH:

```bash
cd /Users/jed/source/photo-management-backend

# Add the remote repository using SSH (replace YOUR_USERNAME with your GitHub username)
git remote add origin git@github.com:YOUR_USERNAME/photo-management-backend.git

# Push to GitHub
git branch -M main
git push -u origin main
```

**Or use the helper script:**
```bash
./push-to-github.sh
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

**Note:** GitHub CLI will use SSH if your GitHub account is configured with SSH keys.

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

