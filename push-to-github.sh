#!/bin/bash
# Script to push photo-management-backend to GitHub
# Uses SSH authentication (git@github.com)

set -e

echo "🚀 Setting up GitHub repository for photo-management-backend"
echo "📝 Using SSH authentication (git@github.com)"
echo ""

# Check if remote already exists
if git remote get-url origin > /dev/null 2>&1; then
    echo "✅ Remote 'origin' already exists:"
    git remote get-url origin
    echo ""
    read -p "Do you want to change it? (y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        read -p "Enter your GitHub username: " GITHUB_USERNAME
        read -p "Enter repository name (default: photo-management-backend): " REPO_NAME
        REPO_NAME=${REPO_NAME:-photo-management-backend}
        
        # Use SSH by default
        git remote set-url origin "git@github.com:${GITHUB_USERNAME}/${REPO_NAME}.git"
        echo "✅ Remote updated (SSH)!"
    fi
else
    echo "📝 Setting up new remote..."
    read -p "Enter your GitHub username: " GITHUB_USERNAME
    read -p "Enter repository name (default: photo-management-backend): " REPO_NAME
    REPO_NAME=${REPO_NAME:-photo-management-backend}
    
    # Use SSH by default
    REMOTE_URL="git@github.com:${GITHUB_USERNAME}/${REPO_NAME}.git"
    
    git remote add origin "$REMOTE_URL"
    echo "✅ Remote added (SSH): $REMOTE_URL"
fi

echo ""
echo "📦 Checking for uncommitted changes..."
if ! git diff-index --quiet HEAD --; then
    echo "⚠️  You have uncommitted changes. Committing them now..."
    git add -A
    git commit -m "Update: $(date +%Y-%m-%d)"
fi

echo ""
echo "🌿 Ensuring we're on main branch..."
git branch -M main 2>/dev/null || true

echo ""
echo "📤 Pushing to GitHub..."
git push -u origin main

echo ""
echo "✅ Successfully pushed to GitHub!"
echo ""
echo "🔗 Your repository:"
git remote get-url origin
echo ""
echo "📋 Next steps:"
echo "   1. Set up Railway deployment (see RAILWAY_DEPLOYMENT.md)"
echo "   2. Configure environment variables in Railway"
echo "   3. Connect PostgreSQL and MinIO services"
echo ""

