# Troubleshooting Guide

This guide covers common issues and their solutions.

---

## 🚨 Common Errors

### Error: "Remote 'origin' not found"

**Problem:** You're trying to push commits but haven't configured a remote repository.

**Solution:**

```bash
# Step 1: Create a repository on GitHub
# Go to https://github.com/new and create a new repository

# Step 2: Add the remote to your local repository
cd your-repo
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPO.git

# Step 3: Push commits
git push -u origin main

# Or use force push if needed
git push -u origin main --force
```

**Using the CLI:**
```bash
# After adding the remote manually
github-activity push --path ./your-repo
```

**Prevention:**
```bash
# Initialize with remote from the start
github-activity init --path ./new-repo \
  --remote https://github.com/USERNAME/REPO.git
```

---

### Error: "Git user name not configured"

**Problem:** Git doesn't know who you are.

**Solution:**

```bash
# Configure globally (recommended)
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Or configure for specific repository
cd your-repo
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

**Using the CLI:**
```bash
# Specify during initialization
github-activity init --path ./repo \
  --author-name "Your Name" \
  --author-email "your.email@example.com"

# Or specify during generation
github-activity generate --path ./repo \
  --author-name "Your Name" \
  --author-email "your.email@example.com" \
  --start-date 2024-01-01 --end-date 2024-12-31 --pattern wave
```

---

### Error: "Repository not initialized"

**Problem:** The directory is not a Git repository.

**Solution:**

```bash
# Initialize with CLI
github-activity init --path ./repo

# Or manually
cd repo
git init
```

---

### Error: "Authentication failed" / "Permission denied"

**Problem:** GitHub is rejecting your credentials.

**Solutions:**

#### For HTTPS URLs:
1. **Use Personal Access Token (PAT):**
   - Go to GitHub Settings → Developer settings → Personal access tokens
   - Generate new token (classic) with `repo` scope
   - Use the token as your password when pushing

2. **Configure credential helper:**
   ```bash
   # Windows
   git config --global credential.helper wincred
   
   # macOS
   git config --global credential.helper osxkeychain
   
   # Linux
   git config --global credential.helper cache
   ```

#### For SSH URLs:
1. **Setup SSH keys:**
   ```bash
   # Generate SSH key
   ssh-keygen -t ed25519 -C "your.email@example.com"
   
   # Add to SSH agent
   eval "$(ssh-agent -s)"
   ssh-add ~/.ssh/id_ed25519
   
   # Copy public key and add to GitHub
   cat ~/.ssh/id_ed25519.pub
   ```

2. **Use SSH URL:**
   ```bash
   git remote set-url origin git@github.com:USERNAME/REPO.git
   ```

---

### Error: "Directory is not empty"

**Problem:** Trying to initialize in a non-empty directory.

**Solution:**

```bash
# Option 1: Use a different directory
github-activity init --path ./new-empty-repo

# Option 2: Clear the directory (⚠️ careful!)
rm -rf ./repo/*
github-activity init --path ./repo

# Option 3: Initialize Git manually in existing directory
cd existing-directory
git init
git add .
git commit -m "Initial commit"
```

---

### Error: "Push failed: Network error"

**Problem:** Connection issues with GitHub.

**Solutions:**

1. **Check internet connection**
2. **Verify GitHub is accessible:**
   ```bash
   ping github.com
   curl -I https://github.com
   ```
3. **Check if behind proxy:**
   ```bash
   git config --global http.proxy http://proxy.example.com:8080
   ```
4. **Try again later** (GitHub might be down)

---

### Error: "Configuration file not found"

**Problem:** Specified config file doesn't exist.

**Solution:**

```bash
# Check file path
ls -la my-config.yaml

# Use absolute path
github-activity generate --config /full/path/to/config.yaml

# Or create config file
cat > my-config.yaml << EOF
repository:
  path: ./my-repo
  author_name: Your Name
  author_email: your@email.com
pattern:
  pattern_type: wave
  start_date: '2024-01-01T00:00:00'
  end_date: '2024-12-31T00:00:00'
  min_commits_per_day: 1
  max_commits_per_day: 5
EOF
```

---

### Error: "Pattern type must be one of..."

**Problem:** Invalid pattern type specified.

**Solution:**

Use one of the valid pattern types:
- `linear` - Even distribution
- `random` - Random within bounds
- `wave` - Sinusoidal pattern
- `custom` - User-defined (requires custom_distribution)

```bash
# Correct usage
github-activity preview --pattern wave --start-date 2024-01-01 --end-date 2024-01-31
```

---

## 💡 General Troubleshooting Tips

### 1. Check Version and Installation

```bash
# Check if installed
github-activity --version

# Reinstall if needed
pip install -e . --force-reinstall
```

### 2. Enable Verbose Output

```bash
# Run with Python directly for more output
python -m github_activity_manipulator generate --config config.yaml
```

### 3. Verify Repository State

```bash
cd your-repo

# Check Git status
git status

# Check remotes
git remote -v

# Check branches
git branch -a

# Check commits
git log --oneline -10

# Check configuration
git config --list
```

### 4. Test with Minimal Example

```bash
# Simple test
github-activity preview --start-date 2024-01-01 --end-date 2024-01-07 --pattern linear
```

### 5. Check File Permissions

```bash
# Ensure you have write permissions
ls -la ./repo

# Fix permissions if needed (Linux/macOS)
chmod -R u+w ./repo
```

---

## 🐛 Debugging Steps

If you encounter an unexpected error:

1. **Check the error message carefully**
2. **Look in this troubleshooting guide**
3. **Verify your configuration:**
   ```bash
   # Check YAML syntax
   python -c "import yaml; print(yaml.safe_load(open('config.yaml')))"
   ```
4. **Test components individually:**
   ```bash
   # Test preview
   github-activity preview --config config.yaml
   
   # Test with dry-run
   github-activity generate --config config.yaml --dry-run
   ```
5. **Check the repository state**
6. **Try with a fresh repository**

---

## 📞 Getting Help

### Before Asking for Help

Collect this information:
1. Exact error message
2. Command you ran
3. Your configuration file (if using)
4. Output of `git --version`
5. Output of `python --version`
6. Output of `github-activity --version`

### Quick Self-Help

```bash
# General help
github-activity --help

# Command-specific help
github-activity init --help
github-activity generate --help
github-activity preview --help
github-activity push --help
```

---

## 🔧 Advanced Troubleshooting

### Clear Git State (Nuclear Option)

⚠️ **Warning: This will delete the repository!**

```bash
# Remove repository
rm -rf ./repo

# Start fresh
github-activity init --path ./repo
```

### Check Python Environment

```bash
# Check Python version
python --version

# Check installed packages
pip list | grep -i git

# Verify dependencies
pip check
```

### Test Git Operations Manually

```bash
cd your-repo

# Test commit
echo "test" > test.txt
git add test.txt
git commit -m "Test commit"

# Test push
git push origin main
```

---

## 📚 Related Documentation

- [GETTING_STARTED.md](GETTING_STARTED.md) - Quick start guide
- [QUICKSTART.md](QUICKSTART.md) - Usage examples
- [README.md](README.md) - Complete documentation

---

## 🎯 Quick Solutions Checklist

- [ ] Git user configured (`git config user.name` and `user.email`)
- [ ] Repository initialized (`git status` works)
- [ ] Remote configured (`git remote -v` shows origin)
- [ ] Authentication setup (SSH keys or PAT)
- [ ] Internet connection working
- [ ] Correct command syntax
- [ ] Valid configuration file
- [ ] Required permissions

---

**Still having issues?** Check the [README.md](README.md) FAQ section or review the [examples/](examples/) directory for working code samples.
