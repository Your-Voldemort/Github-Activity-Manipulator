# GitHub Activity Manipulator - Quick Start Guide

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/github-activity-manipulator.git
cd github-activity-manipulator

# Install the package
pip install -e .

# Or install with development dependencies
pip install -e ".[dev]"
```

## Basic Usage

### 1. Initialize a New Repository

```bash
github-activity init --path ./my-activity-repo \
  --remote https://github.com/username/activity-repo.git \
  --author-name "Your Name" \
  --author-email "your.email@example.com"
```

### 2. Preview a Pattern (No Commits Created)

```bash
# Preview a wave pattern for January 2024
github-activity preview \
  --start-date 2024-01-01 \
  --end-date 2024-01-31 \
  --pattern wave \
  --max-commits 5
```

### 3. Generate Commits

```bash
# Generate commits with a linear pattern
github-activity generate \
  --path ./my-activity-repo \
  --start-date 2024-01-01 \
  --end-date 2024-12-31 \
  --pattern linear \
  --min-commits 1 \
  --max-commits 3 \
  --message-template "Activity update {date}"
```

### 4. Push to GitHub

```bash
# Push commits to remote
github-activity push --path ./my-activity-repo

# Force push (use with caution!)
github-activity push --path ./my-activity-repo --force
```

## Using Configuration Files

Create a YAML configuration file (`my-config.yaml`):

```yaml
repository:
  path: ./my-activity-repo
  remote_url: https://github.com/username/activity-repo.git
  author_name: Your Name
  author_email: your.email@example.com

pattern:
  pattern_type: wave
  start_date: '2024-01-01T00:00:00'
  end_date: '2024-12-31T00:00:00'
  min_commits_per_day: 1
  max_commits_per_day: 5

commit_message_template: "Daily activity {date}"
```

Then use it:

```bash
# Preview pattern from config
github-activity preview --config my-config.yaml

# Generate commits from config
github-activity generate --config my-config.yaml

# Push using config settings
github-activity push --config my-config.yaml
```

## Pattern Types

### Linear Pattern
Evenly distributed commits across the date range.

```bash
github-activity preview \
  --start-date 2024-01-01 \
  --end-date 2024-01-31 \
  --pattern linear \
  --min-commits 2 \
  --max-commits 4
```

Result: 3 commits per day (average of min and max)

### Random Pattern
Randomly distributed commits within the specified range.

```bash
github-activity preview \
  --start-date 2024-01-01 \
  --end-date 2024-01-31 \
  --pattern random \
  --min-commits 1 \
  --max-commits 5
```

Result: 1-5 commits per day (random)

### Wave Pattern
Sinusoidal distribution creating a natural-looking wave.

```bash
github-activity preview \
  --start-date 2024-01-01 \
  --end-date 2024-01-31 \
  --pattern wave \
  --min-commits 1 \
  --max-commits 10
```

Result: Smooth wave pattern from 1-10 commits

### Custom Pattern
Define exact commits for specific dates in your config file:

```yaml
pattern:
  pattern_type: custom
  start_date: '2024-01-01T00:00:00'
  end_date: '2024-01-05T00:00:00'
  custom_distribution:
    '2024-01-01': 5
    '2024-01-02': 3
    '2024-01-03': 7
    '2024-01-04': 2
    '2024-01-05': 4
```

## Common Workflows

### Workflow 1: Test Locally First

```bash
# 1. Initialize repository
github-activity init --path ./test-repo

# 2. Preview pattern
github-activity preview --start-date 2024-01-01 --end-date 2024-01-31 --pattern wave

# 3. Generate with dry-run
github-activity generate --path ./test-repo \
  --start-date 2024-01-01 --end-date 2024-01-31 \
  --pattern wave --dry-run

# 4. Generate actual commits
github-activity generate --path ./test-repo \
  --start-date 2024-01-01 --end-date 2024-01-31 \
  --pattern wave

# 5. Review commits
cd test-repo
git log --oneline --graph --all
```

### Workflow 2: Using Configuration Files

```bash
# 1. Create config file (copy example_config.yaml)
cp example_config.yaml my-project-config.yaml

# 2. Edit with your settings
# ... edit my-project-config.yaml ...

# 3. Preview
github-activity preview --config my-project-config.yaml

# 4. Generate
github-activity generate --config my-project-config.yaml

# 5. Push
github-activity push --config my-project-config.yaml
```

### Workflow 3: Fill in Past Year Activity

```bash
# Generate a full year of activity with a natural pattern
github-activity generate \
  --path ./past-year-activity \
  --start-date 2023-01-01 \
  --end-date 2023-12-31 \
  --pattern wave \
  --min-commits 1 \
  --max-commits 5 \
  --author-name "Your Name" \
  --author-email "your.email@example.com"
```

## Template Variables

Use these variables in your commit message templates:

- `{date}`: Date in YYYY-MM-DD format
- `{datetime}`: Full ISO datetime
- `{commit_number}`: Commit number for that day

Example:
```yaml
commit_message_template: "Activity update on {date} - Commit #{commit_number}"
```

Use in file templates too:
```yaml
file_template: |
  Activity Log Entry
  Date: {date}
  Time: {datetime}
  Commit Number: {commit_number}
```

## Tips & Best Practices

### 1. Always Preview First
```bash
github-activity preview --config your-config.yaml
```

### 2. Use Dry-Run for Testing
```bash
github-activity generate --config your-config.yaml --dry-run
```

### 3. Start with Small Date Ranges
Test with a week before committing to a full year:
```bash
github-activity generate --start-date 2024-01-01 --end-date 2024-01-07 ...
```

### 4. Backup Before Force Push
```bash
# Create a backup branch
cd your-repo
git branch backup-$(date +%Y%m%d)
git push origin backup-$(date +%Y%m%d)
```

### 5. Use Meaningful Commit Messages
Avoid generic messages. Use templates that make sense:
```yaml
commit_message_template: "docs: Update activity log for {date}"
```

## Troubleshooting

### Error: "Repository not initialized"
```bash
# Make sure to initialize first
github-activity init --path ./your-repo
```

### Error: "Git user name not configured"
```bash
# Either specify in command:
github-activity init --author-name "Name" --author-email "email@example.com"

# Or configure git globally:
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

### Error: "Remote 'origin' not found"
```bash
# Add remote to existing repository
cd your-repo
git remote add origin https://github.com/username/repo.git

# Or specify during initialization
github-activity init --remote https://github.com/username/repo.git
```

### Push Authentication Failed
For HTTPS URLs, use a Personal Access Token:
1. Go to GitHub Settings → Developer settings → Personal access tokens
2. Generate new token with `repo` scope
3. Use token as password when pushing

Or use SSH URLs:
```yaml
remote_url: git@github.com:username/repo.git
```

## Advanced Usage

### Multiple Repositories
```bash
# Generate for multiple repos
for repo in repo1 repo2 repo3; do
  github-activity generate \
    --path ./$repo \
    --start-date 2024-01-01 \
    --end-date 2024-12-31 \
    --pattern wave
done
```

### Custom Scripts
```python
from github_activity_manipulator.generators import PatternGenerator
from github_activity_manipulator.models import PatternConfig
from datetime import datetime

config = PatternConfig(
    pattern_type='wave',
    start_date=datetime(2024, 1, 1),
    end_date=datetime(2024, 12, 31),
    min_commits_per_day=1,
    max_commits_per_day=5,
)

generator = PatternGenerator(config)
distribution = generator.generate()

for date, count in distribution.items():
    print(f"{date.date()}: {count} commits")
```

## Getting Help

```bash
# General help
github-activity --help

# Command-specific help
github-activity init --help
github-activity generate --help
github-activity preview --help
github-activity push --help
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=github_activity_manipulator

# Run specific test file
pytest tests/unit/test_pattern_generator.py

# Run property-based tests
pytest tests/property/
```

## Next Steps

1. Read the full [README.md](README.md) for detailed documentation
2. Check [DEVELOPMENT_SUMMARY.md](DEVELOPMENT_SUMMARY.md) for architecture details
3. Explore [example_config.yaml](example_config.yaml) for configuration examples
4. Review the [LICENSE](LICENSE) for usage terms

## Important Reminders

⚠️ **Use Responsibly**: This tool is for legitimate purposes only (testing, demonstrations, education)

⚠️ **Force Push Warning**: Force pushing rewrites history and can cause data loss

⚠️ **GitHub Terms**: Ensure your usage complies with GitHub's Terms of Service

---

**Happy Contributing! 🚀**
