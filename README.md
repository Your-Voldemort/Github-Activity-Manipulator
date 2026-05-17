# GitHub Activity Manipulator

> Programmatically create GitHub commits with backdated timestamps and generate custom contribution patterns

[![Python](https://img.shields.io/badge/Python->=3.8-3776AB?style=flat-square&logo=python&logoColor=fff)](https://www.python.org)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.1.0-lightgrey?style=flat-square)](pyproject.toml)

[Quick Start](#quick-start) • [Installation](#installation) • [CLI Commands](#cli-commands) • [Patterns](#pattern-types) • [Configuration](#configuration) • [Development](#development)

## Overview

GitHub Activity Manipulator is a Python CLI tool that enables you to programmatically create commits with custom timestamps and generate activity patterns on GitHub contribution graphs. Perfect for portfolio demonstrations, educational projects, automated testing, and development automation.

### Use Cases

- **Portfolio projects** - Build realistic activity histories for portfolio repositories
- **Testing & education** - Learn Git internals and experiment with contribution mechanics
- **Project setup** - Jumpstart new projects with consistent activity patterns
- **Automated testing** - Create test repositories with specific commit distributions

> [!WARNING]
> Use responsibly and ensure your usage complies with GitHub's Terms of Service. This tool is intended for legitimate purposes only—never misrepresent contribution history on production repositories.

## Features

- **Multiple Pattern Types** — Linear, random, wave, and custom distribution patterns
- **Backdated Commits** — Create commits with specific timestamps across any date range
- **Preview Mode** — Visualize patterns before generating commits
- **Configuration Files** — Save and reuse patterns via YAML or JSON
- **Flexible Customization** — Custom commit messages and file content templates
- **Rich CLI** — Beautiful, user-friendly command-line interface
- **Property-Based Testing** — Comprehensive test suite with Hypothesis

## Installation

### Prerequisites

- Python 3.8 or higher
- Git installed and configured

### From Source

```bash
# Clone the repository
git clone https://github.com/yourusername/github-activity-manipulator.git
cd github-activity-manipulator

# Install (development mode)
pip install -e .

# Or with dev dependencies (for testing/development)
pip install -e ".[dev]"
```

## Quick Start

### 1. Initialize a Repository

```bash
github-activity init \
  --path ./my-activity-repo \
  --author-name "Your Name" \
  --author-email "your.email@example.com"
```

### 2. Preview a Pattern

See what commits will be generated without creating any:

```bash
github-activity preview \
  --start-date 2024-01-01 \
  --end-date 2024-01-31 \
  --pattern wave \
  --max-commits 5
```

Output visualization:
```
Pattern: wave
Date Range: 2024-01-01 to 2024-01-31
Total Commits: 78

2024-01-01: ███████████████ (3)
2024-01-02: ███████████████ (3)
2024-01-03: ████████ (1)
...
```

### 3. Generate Commits

Create actual commits based on your pattern:

```bash
github-activity generate \
  --path ./my-activity-repo \
  --start-date 2024-01-01 \
  --end-date 2024-01-31 \
  --pattern wave \
  --min-commits 1 \
  --max-commits 5
```

### 4. Push to GitHub

```bash
# Connect to a remote repository first
cd ./my-activity-repo
git remote add origin https://github.com/username/my-activity-repo.git

# Push commits
github-activity push --path ./my-activity-repo
```

> [!NOTE]
> Use `--force` with caution: force pushing rewrites history and can cause data loss.

## Pattern Types

### Linear
Evenly distributed commits across the entire date range.

```bash
github-activity preview --start-date 2024-01-01 --end-date 2024-01-31 --pattern linear
```

### Random
Randomly distributed commits within the min/max bounds.

```bash
github-activity preview \
  --start-date 2024-01-01 \
  --end-date 2024-01-31 \
  --pattern random \
  --min-commits 1 \
  --max-commits 5
```

### Wave
Sinusoidal pattern creating a natural-looking contribution graph.

```bash
github-activity preview \
  --start-date 2024-01-01 \
  --end-date 2024-01-31 \
  --pattern wave \
  --min-commits 1 \
  --max-commits 10
```

### Custom
Define exact commits for specific dates using configuration files.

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

## CLI Commands

### init
Initialize a new repository:

```bash
github-activity init [OPTIONS]

Options:
  --path TEXT              Repository path (default: ./github-activity-repo)
  --remote TEXT            Remote repository URL
  --author-name TEXT       Git author name
  --author-email TEXT      Git author email
  --branch TEXT            Branch name (default: main)
  --help                   Show this message and exit
```

### generate
Create commits based on a pattern:

```bash
github-activity generate [OPTIONS]

Options:
  --config TEXT            Path to configuration file
  --path TEXT              Repository path (required if no config)
  --start-date TEXT        Start date (YYYY-MM-DD)
  --end-date TEXT          End date (YYYY-MM-DD)
  --pattern TEXT           Pattern type: linear, random, wave, custom (default: linear)
  --min-commits INT        Minimum commits per day (default: 1)
  --max-commits INT        Maximum commits per day (default: 5)
  --message-template TEXT  Commit message template
  --dry-run                Preview without creating commits
  --help                   Show this message and exit
```

### preview
Visualize a pattern without creating commits:

```bash
github-activity preview [OPTIONS]
```

Options same as `generate`, without `--dry-run`.

### push
Push commits to remote repository:

```bash
github-activity push [OPTIONS]

Options:
  --path TEXT        Repository path (required)
  --config TEXT      Configuration file path
  --remote TEXT      Remote name (default: origin)
  --branch TEXT      Branch name
  --force            Force push (use with caution!)
  --help             Show this message and exit
```

### status
Display repository status and statistics:

```bash
github-activity status --path <path>
```

## Configuration

Save complex patterns and settings in YAML or JSON configuration files for reuse.

### YAML Configuration

Create a file (e.g., `activity-config.yaml`):

```yaml
repository:
  path: ./my-activity-repo
  remote_url: https://github.com/username/activity-repo.git
  author_name: Your Name
  author_email: your.email@example.com
  branch: main

pattern:
  pattern_type: wave
  start_date: '2024-01-01T00:00:00'
  end_date: '2024-12-31T00:00:00'
  min_commits_per_day: 1
  max_commits_per_day: 5

commit_message_template: "Activity update on {date}"
file_template: |
  Activity log entry
  Date: {date}
  Commit: {commit_number}

force_push: false
```

### Using Configuration Files

```bash
# Preview from config
github-activity preview --config activity-config.yaml

# Generate from config
github-activity generate --config activity-config.yaml

# Push using config settings
github-activity push --config activity-config.yaml
```

### Template Variables

Available in `commit_message_template` and `file_template`:

- `{date}` — Date in YYYY-MM-DD format
- `{datetime}` — Full ISO 8601 datetime
- `{commit_number}` — Commit number for that specific day

## Common Workflows

### Workflow: Test Before Committing

Always preview first and use `--dry-run` to be safe:

```bash
# 1. Initialize repo
github-activity init --path ./test-repo

# 2. Preview the pattern
github-activity preview \
  --start-date 2024-01-01 \
  --end-date 2024-01-31 \
  --pattern wave \
  --max-commits 5

# 3. Test with dry-run
github-activity generate \
  --path ./test-repo \
  --start-date 2024-01-01 \
  --end-date 2024-01-31 \
  --pattern wave \
  --dry-run

# 4. Generate actual commits
github-activity generate \
  --path ./test-repo \
  --start-date 2024-01-01 \
  --end-date 2024-01-31 \
  --pattern wave

# 5. Review commits
cd test-repo && git log --oneline --graph
```

### Workflow: Fill Past Year

Create activity for an entire year:

```bash
github-activity generate \
  --path ./year-activity \
  --start-date 2023-01-01 \
  --end-date 2023-12-31 \
  --pattern wave \
  --min-commits 1 \
  --max-commits 5 \
  --author-name "Your Name" \
  --author-email "your.email@example.com"
```

### Workflow: Multiple Repositories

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

## Advanced Usage

### Using in Python Scripts

```python
from github_activity_manipulator.generators import PatternGenerator
from github_activity_manipulator.models import PatternConfig
from datetime import datetime

config = PatternConfig(
    pattern_type='wave',
    start_date=datetime(2024, 1, 1),
    end_date=datetime(2024, 12, 31),
    total_commits=100,
    repo_path='./my-repo'
)

generator = PatternGenerator(config)
distribution = generator.generate()

for date, count in distribution.items():
    print(f"{date.date()}: {count} commits")
```

## Development

### Setup

```bash
# Install with development dependencies
pip install -e ".[dev]"
```

### Running Tests

```bash
# Run all tests with coverage
pytest

# Run unit tests only
pytest tests/unit/

# Run property-based tests
pytest tests/property/

# Run specific test
pytest tests/unit/test_pattern_generator.py::TestPatternGenerator::test_linear_pattern_generation

# Generate HTML coverage report
pytest --cov=github_activity_manipulator --cov-report=html
```

### Project Structure

```
github_activity_manipulator/
├── cli/                 # Click-based CLI (main.py)
├── services/            # Core logic
│   ├── git_service.py
│   └── commit_orchestrator.py
├── generators/          # Pattern algorithms
│   └── pattern_generator.py
├── config/              # Configuration management
│   └── config_manager.py
├── utils/               # Utilities (date, text, logging)
├── models.py            # Data models (dataclasses)
└── __init__.py

tests/
├── conftest.py          # Shared fixtures
├── unit/                # Unit tests
└── property/            # Property-based tests (Hypothesis)
```

## Security Considerations

> [!IMPORTANT]
> Keep these best practices in mind when using this tool.

- **Sensitive data** — Never commit passwords, tokens, or private keys
- **Environment variables** — Store GitHub tokens in environment variables, never in code
- **Force push** — Force pushing rewrites history; use only if you understand the risks
- **Token scopes** — Use GitHub Personal Access Tokens with minimal required permissions
- **Dedicated repos** — Use this tool on dedicated test repositories, never on shared projects
- **Pre-push review** — Always review commits before pushing to remote

### Authentication

For HTTPS repositories:

1. Create a [Personal Access Token](https://github.com/settings/tokens)
2. Use the token as your password when prompted
3. Store it in an environment variable: `export GITHUB_TOKEN=<your-token>`

For SSH:

```bash
# Use SSH URLs instead
github-activity init --path ./repo --remote git@github.com:username/repo.git
```

## Troubleshooting

### "Repository not initialized"

Make sure to initialize before generating:
```bash
github-activity init --path ./your-repo
```

### "Git user name not configured"

Provide author information:
```bash
github-activity init --author-name "Your Name" --author-email "your@email.com"
```

Or configure globally:
```bash
git config --global user.name "Your Name"
git config --global user.email "your@email.com"
```

### "Remote 'origin' not found"

Add the remote:
```bash
cd your-repo
git remote add origin https://github.com/username/repo.git
```

Or specify during initialization:
```bash
github-activity init --path ./repo --remote https://github.com/username/repo.git
```

### Authentication Issues

Ensure your GitHub token has the `repo` scope and hasn't expired. For SSH, verify your key is added to ssh-agent:

```bash
ssh-keygen -t ed25519 -C "your@email.com"
ssh-add ~/.ssh/id_ed25519
```

## Help & Support

```bash
# Show general help
github-activity --help

# Show command-specific help
github-activity init --help
github-activity generate --help
```

For detailed development documentation, see [CLAUDE.md](CLAUDE.md) and [AGENTS.md](AGENTS.md).

## License

MIT License — see [LICENSE](LICENSE) for details.

---

**Last updated:** January 2025
