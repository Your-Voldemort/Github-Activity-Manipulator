# Getting Started with GitHub Activity Manipulator

Welcome! This guide will help you get started with the GitHub Activity Manipulator in 5 minutes.

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/github-activity-manipulator.git
cd github-activity-manipulator

# Install the package
pip install -e .
```

## Your First Pattern

Let's create a simple activity pattern for the last month:

```bash
# Preview the pattern first (no commits created)
github-activity preview \
  --start-date 2024-01-01 \
  --end-date 2024-01-31 \
  --pattern wave \
  --max-commits 5
```

You should see a visualization like:
```
Pattern: wave
Date Range: 2024-01-01 to 2024-01-31
Total Commits: 78

2024-01-01: ███████████████ (3)
2024-01-02: ███████████████ (3)
...
```

## Create Your First Repository

```bash
# Initialize a new repository
github-activity init \
  --path ./my-first-activity-repo \
  --author-name "Your Name" \
  --author-email "your.email@example.com"
```

## Generate Commits

```bash
# Generate commits with the wave pattern
github-activity generate \
  --path ./my-first-activity-repo \
  --start-date 2024-01-01 \
  --end-date 2024-01-31 \
  --pattern wave \
  --min-commits 1 \
  --max-commits 5
```

You'll see output like:
```
Generating commits with wave pattern...
✓ Generation complete!
Total commits: 78
Days with commits: 31
```

## Check Your Commits

```bash
cd my-first-activity-repo
git log --oneline | head -10
```

## What's Next?

### Learn More Patterns
- **Linear**: Even distribution → `--pattern linear`
- **Random**: Random commits → `--pattern random`
- **Wave**: Natural wave → `--pattern wave`
- **Custom**: Your own pattern → use config file

### Use Configuration Files
Create `my-config.yaml`:
```yaml
repository:
  path: ./my-activity-repo
  author_name: Your Name
  author_email: your.email@example.com

pattern:
  pattern_type: wave
  start_date: '2024-01-01T00:00:00'
  end_date: '2024-12-31T00:00:00'
  min_commits_per_day: 1
  max_commits_per_day: 5
```

Then use it:
```bash
github-activity generate --config my-config.yaml
```

### Push to GitHub
```bash
# Add remote
cd my-activity-repo
git remote add origin https://github.com/username/repo.git

# Push using CLI
github-activity push --path ./my-activity-repo
```

## Common Patterns

### Fill Last Year
```bash
github-activity generate \
  --path ./year-activity \
  --start-date 2023-01-01 \
  --end-date 2023-12-31 \
  --pattern wave \
  --max-commits 5
```

### Active Weekdays Only
Create custom config with higher commits on weekdays (see examples/).

### Test Pattern First
Always preview before generating:
```bash
github-activity preview --config your-config.yaml
github-activity generate --config your-config.yaml --dry-run
github-activity generate --config your-config.yaml
```

## Resources

- 📖 [Full Documentation](README.md)
- 🚀 [Quick Start Guide](QUICKSTART.md)
- 💻 [Code Examples](examples/)
- 🔧 [Development Guide](DEVELOPMENT_SUMMARY.md)

## Need Help?

```bash
# General help
github-activity --help

# Command-specific help
github-activity generate --help
github-activity preview --help
```

## Important Notes

⚠️ **Use Responsibly**: This tool is for legitimate purposes (testing, demos, education)

⚠️ **Backup First**: Always backup before using force push

⚠️ **Test Locally**: Preview and test with small date ranges first

---

**Happy generating! 🚀**
