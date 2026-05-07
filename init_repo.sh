#!/usr/bin/env bash

# init_repo.sh – Initialise a git repository and push to GitHub
# Usage: ./init_repo.sh
# Prerequisites: git installed, GitHub personal access token or SSH key configured.

REPO_DIR="$(pwd)"
REMOTE_URL="https://github.com/Ajaykumarisdf/Ai-metric-chat-bot.git"
BRANCH="main"

# Initialise git if not already a repo
if [ ! -d "$REPO_DIR/.git" ]; then
  echo "Initializing new git repository…"
  git init
else
  echo "Git repository already exists."
fi

# Add all files
git add .

# Commit if there are staged changes
if git diff --cached --quiet; then
  echo "No changes to commit."
else
  git commit -m "Initial commit – Bedrock metric chat bot"
fi

# Set remote if not set
if git remote | grep -q origin; then
  echo "Remote 'origin' already exists."
else
  echo "Adding remote origin…"
  git remote add origin "$REMOTE_URL"
fi

# Push to GitHub (force push if needed)
# Note: you may be prompted for credentials or token.

echo "Pushing to $REMOTE_URL ..."
git push -u origin $BRANCH || {
  echo "Push failed. Ensure you have write access and credentials configured."
  exit 1
}

echo "Repository successfully pushed."
