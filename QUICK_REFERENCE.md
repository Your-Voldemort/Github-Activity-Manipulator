# Quick Reference Guide

One-page reference for common commands and solutions.

---

## 🚀 Common Commands

### Initialize Repository
```bash
github-activity init --path ./my-repo \
  --remote https://github.com/USERNAME/REPO.git \
  --author-name "Your Name" \
  --author-email "your@email.com"
```

### Preview Pattern
```bash
github-activity preview \
  --start-date 2024-01-01 \
  --end-date 2024-12-31 \
  --pattern wave \
  --max-commits 5
```

### Generate Commits
```bash
github-activity generate \
  --path ./my-repo \
  --start-date 2024-01-01 \
  --end-date 2024-12-31 \
  --pattern wave \
  --min-commits 1 \
  --max-commits 5
```

### Push to GitHub
```bash
github-activity push --path ./my-repo
```

---

## 🎨 Pattern Types

| Pattern | Description | Use Case |
|---------|-------------|----------|
| `linear` | Even distribution | Consistent activity |
| `random` | Random within bounds | Natural variation |
| `wave` | Sinusoidal pattern | Realistic activity curve |
| `custom` | User-defined | Specific dates/counts |

---

## 📄 Configuration File Template

```yaml
repository:
  path: ./my-repo
  remote_url: https://github.com/USERNAME/REPO.git
  author_name: Your Name
  author_email: your@email.com
  remote_name: origin
  branch: main

pattern:
  pattern_type: wave
  start_date: '2024-01-01T00:00:00'
  end_date: '2024-12-31T00:00:00'
  min_commits_per_day: 1
  max_commits_per_day: 5

commit_message_template: "Activity update {date}"
file_template: "Log entry for {date}\nCommit #{commit_number}"
force_push: false
```

### Using Config File
```bash
github-activity generate --config my-config.yaml
github-activity push --config my-config.yaml
```

---

## 🔧 Quick Fixes

### Fix: Remote Not Found
```bash
cd your-repo
git remote add origin https://github.com/USERNAME/REPO.git
cd ..
github-activity push --path ./your-repo
```

### Fix: Authentication Failed
```bash
# Use Personal Access Token
# GitHub → Settings → Developer settings → Personal access tokens
# Use token as password when pushing
```

### Fix: Git User Not Configured
```bash
git config --global user.name "Your Name"
git config --global user.email "your@email.com"
```

### Fix: Repository Not Initialized
```bash
github-activity init --path ./repo
```

---

## 📋 Template Variables

Use in `commit_message_template` or `file_template`:

| Variable | Example | Description |
|----------|---------|-------------|
| `{date}` | `2024-01-15` | Date in YYYY-MM-DD format |
| `{datetime}` | `2024-01-15T14:30:00` | Full ISO datetime |
| `{commit_number}` | `3` | Commit number for that day |

**Example:**
```yaml
commit_message_template: "Activity {date} - Commit #{commit_number}"
```

---

## 🎯 Common Workflows

### Workflow 1: Quick Start
```bash
# 1. Preview
github-activity preview --start-date 2024-01-01 --end-date 2024-01-31 --pattern wave

# 2. Initialize
github-activity init --path ./repo

# 3. Generate
github-activity generate --path ./repo --start-date 2024-01-01 --end-date 2024-01-31 --pattern wave

# 4. Push
github-activity push --path ./repo
```

### Workflow 2: Using Config
```bash
# 1. Create config.yaml (see template above)
# 2. Preview
github-activity preview --config config.yaml

# 3. Generate
github-activity generate --config config.yaml

# 4. Push
github-activity push --config config.yaml
```

### Workflow 3: Test First
```bash
# 1. Preview
github-activity preview --config config.yaml

# 2. Dry run
github-activity generate --config config.yaml --dry-run

# 3. Generate for real
github-activity generate --config config.yaml

# 4. Verify
cd my-repo && git log --oneline | head

# 5. Push
github-activity push --config config.yaml
```

---

## 🐛 Debugging

### Check Repository Status
```bash
cd your-repo
git status
git remote -v
git log --oneline -5
git config --list
```

### Verify Installation
```bash
github-activity --version
python --version
git --version
```

### Test Minimal Example
```bash
github-activity preview --start-date 2024-01-01 --end-date 2024-01-07 --pattern linear
```

---

## 📚 Documentation Map

| Need | Document |
|------|----------|
| First time using? | [GETTING_STARTED.md](GETTING_STARTED.md) |
| Common tasks? | [QUICKSTART.md](QUICKSTART.md) |
| Error/Issue? | [TROUBLESHOOTING.md](TROUBLESHOOTING.md) |
| Code examples? | [examples/](examples/) |
| Architecture? | [DEVELOPMENT_SUMMARY.md](DEVELOPMENT_SUMMARY.md) |
| Full reference? | [README.md](README.md) |
| Navigate docs? | [INDEX.md](INDEX.md) |

---

## 💡 Pro Tips

1. **Always preview first**: `github-activity preview ...`
2. **Use dry-run**: `--dry-run` flag to test
3. **Start small**: Test with 1 week before doing a full year
4. **Backup before force push**: Create a backup branch
5. **Use config files**: Easier to manage and reproduce
6. **Check git status**: Verify commits before pushing

---

## ⚡ One-Liners

```bash
# Full year of wave pattern
github-activity generate --path ./repo --start-date 2024-01-01 --end-date 2024-12-31 --pattern wave --min-commits 1 --max-commits 5

# Preview last month
github-activity preview --start-date 2024-12-01 --end-date 2024-12-31 --pattern random --max-commits 3

# Initialize with everything
github-activity init --path ./repo --remote https://github.com/USER/REPO.git --author-name "Name" --author-email "email@example.com" --branch main
```

---

## 🆘 Help Commands

```bash
github-activity --help                # General help
github-activity init --help           # Init command help
github-activity generate --help       # Generate command help
github-activity preview --help        # Preview command help
github-activity push --help           # Push command help
```

---

## 📞 Quick Links

- **Main docs**: [README.md](README.md)
- **Tutorial**: [GETTING_STARTED.md](GETTING_STARTED.md)
- **Examples**: [examples/](examples/)
- **Issues**: [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

---

**Print this page for quick reference!** 📄
