# GitHub Setup Instructions

Since GitHub CLI (`gh`) is not installed, here are alternative methods to push your repository:

## Method 1: Personal Access Token (Recommended)

### Step 1: Create GitHub Personal Access Token
1. Go to GitHub.com → Settings → Developer settings → Personal access tokens
2. Click "Generate new token (classic)"
3. Select scopes: `repo` (Full control of private repositories)
4. Generate token and copy it (save it securely)

### Step 2: Push Using Token
```bash
# Replace YOUR_TOKEN with the actual token
git remote set-url origin https://YOUR_TOKEN@github.com/wickedsimsam/SystemAudit.git
git push -u origin main
```

## Method 2: GitHub Desktop (GUI Option)

1. Download and install GitHub Desktop from https://desktop.github.com/
2. Open GitHub Desktop
3. File → Add Local Repository
4. Select your `d:\Projects\systemaudit` folder
5. Click "Publish repository"
6. Choose `wickedsimsam/SystemAudit` as the name
7. Publish

## Method 3: Git Credential Manager

### Configure Git Credentials
```bash
# Configure your Git credentials
git config --global user.name "wickedsimsam"
git config --global user.email "your-email@example.com"

# First push attempt will prompt for username/password
git push -u origin main
```

## Method 4: Install GitHub CLI (Optional)

### Install GitHub CLI on Windows
```bash
# Using PowerShell (Admin)
winget install GitHub.cli

# Or download from https://cli.github.com/
# Then run:
gh auth login
git push -u origin main
```

## Method 5: SSH Key Setup

### Generate SSH Key
```bash
# Generate SSH key
ssh-keygen -t rsa -b 4096 -C "your-email@example.com"

# Add SSH key to ssh-agent
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_rsa

# Copy public key to clipboard
clip < ~/.ssh/id_rsa.pub
```

### Add SSH Key to GitHub
1. Go to GitHub.com → Settings → SSH and GPG keys
2. Click "New SSH key"
3. Paste the public key
4. Add key

### Push Using SSH
```bash
# Change remote URL to SSH
git remote set-url origin git@github.com:wickedsimsam/SystemAudit.git

# Push
git push -u origin main
```

## After Successful Push

### Create GitHub Release
1. Go to https://github.com/wickedsimsam/SystemAudit
2. Click "Releases" → "Create a new release"
3. Tag version: `v1.0.0`
4. Release title: `Windows System Audit and Repair Tool v1.0`
5. Description: Copy content from `RELEASE_NOTES.md`
6. Publish release

### Repository URL
Your project will be available at:
https://github.com/wickedsimsam/SystemAudit

## Troubleshooting

### Permission Denied
- Verify your GitHub username is correct
- Check that Personal Access Token has `repo` scope
- Ensure repository name matches exactly: `wickedsimsam/SystemAudit`

### Authentication Failed
- Double-check token is copied correctly (no extra spaces)
- Verify token hasn't expired
- Try generating a new token

### Repository Not Found
- Ensure you created the repository on GitHub first
- Check repository name spelling
- Verify you have push permissions

## Quick Start Commands

Once authenticated, you can use these commands:

```bash
# Check status
git status

# Push future changes
git add .
git commit -m "Your commit message"
git push

# Pull changes from GitHub
git pull origin main
```
