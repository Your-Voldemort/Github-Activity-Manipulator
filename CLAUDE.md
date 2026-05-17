# CLAUDE.md - github-activity-manipulator

Context for Claude Code sessions working on this Python CLI tool for creating GitHub commits with backdated timestamps.

## Quick Commands

```bash
# Install (dev mode with test dependencies)
pip install -e ".[dev]"

# Run tests (all, with coverage)
pytest

# Run specific test file
pytest tests/unit/test_pattern_generator.py

# Run specific test function
pytest tests/unit/test_pattern_generator.py::TestPatternGenerator::test_linear_pattern_generation

# Run unit tests only
pytest tests/unit/

# Run property-based tests only (Hypothesis)
pytest tests/property/

# Generate HTML coverage report
pytest --cov=github_activity_manipulator --cov-report=html

# Build package
python -m build

# Run CLI locally (after install)
github-activity --help
```

## Architecture Overview

### Directory Structure
```
github_activity_manipulator/
├── cli/                    # Click-based CLI commands
│   └── main.py            # Entry point, command groups
├── services/              # Business logic & orchestration
│   ├── git_service.py     # Git operations (commits, repos)
│   └── commit_orchestrator.py  # High-level workflow
├── generators/            # Pattern generation algorithms
│   └── pattern_generator.py   # Linear, random, wave patterns
├── config/                # Configuration loading/validation
│   └── config_manager.py  # YAML/JSON config handling
├── utils/                 # Utility functions
│   ├── date_utils.py      # Date parsing, formatting
│   ├── text_utils.py      # Text processing
│   └── logging_config.py  # Logging setup
└── models.py              # Data classes (PatternConfig, etc)

tests/
├── conftest.py            # Shared fixtures (temp_repo, temp_dir, etc)
├── unit/                  # Unit tests
└── property/              # Property-based tests (Hypothesis)
```

### Key Modules at a Glance

| Module | Purpose | Entry Point |
|--------|---------|-------------|
| `models.py` | Core dataclasses: `PatternConfig`, `GeneratedPattern` | Import to use config objects |
| `pattern_generator.py` | Generates distribution of commits (linear, random, wave, custom) | `PatternGenerator(config).generate()` |
| `git_service.py` | Git operations: init repo, create commits, push | `GitService(repo_path)` |
| `commit_orchestrator.py` | Orchestrates: generate pattern → create commits → push | `CommitOrchestrator(config).execute()` |
| `config_manager.py` | Loads/validates/serializes YAML/JSON configs | `ConfigManager.load_from_file()` |
| `cli/main.py` | Click CLI groups and commands | Entry: `github-activity` command |

## Data Models (models.py)

Key dataclasses with built-in validation:

```python
# PatternConfig - Defines a commit pattern
PatternConfig(
    pattern_type: str,           # 'linear', 'random', 'wave', 'custom'
    start_date: datetime,        # Pattern start date
    end_date: datetime,          # Pattern end date
    total_commits: int,          # Total commits to spread
    pattern_params: Dict[str, Any],  # Pattern-specific settings
    repo_path: str,              # Target repository path
    message_template: str,       # Commit message template
    file_content: str,           # Content for commits
)

# Has methods: validate(), to_dict(), from_dict(), to_yaml(), from_yaml(), to_json(), from_json()
```

## Testing Architecture

### Test Organization
- **`tests/conftest.py`** - Shared fixtures used across all tests
- **`tests/unit/`** - Unit tests (individual components)
- **`tests/property/`** - Property-based tests using Hypothesis

### Key Fixtures (from conftest.py)

```python
temp_dir          # Temporary directory (auto-cleanup)
temp_repo         # Temporary Git repo with initial commit
sample_config     # Sample PatternConfig dict for testing
tmp_path          # Built-in pytest fixture
```

### Testing Patterns

**Unit Test Example:**
```python
class TestPatternGenerator:
    def test_linear_pattern_generation(self):
        """Test linear pattern distributes commits evenly."""
        config = PatternConfig(
            pattern_type='linear',
            start_date=datetime(2025, 1, 1),
            end_date=datetime(2025, 1, 5),
            total_commits=5
        )
        generator = PatternGenerator(config)
        distribution = generator.generate()
        assert len(distribution) == 5
        assert all(count == 1 for count in distribution.values())
```

**Property-Based Test Example:**
```python
from hypothesis import given, strategies as st

@given(
    total_commits=st.integers(min_value=1, max_value=1000),
    num_days=st.integers(min_value=1, max_value=365)
)
def test_distribution_sums_to_total(total_commits, num_days):
    """Verify sum of distribution always equals total_commits."""
    config = PatternConfig(
        pattern_type='linear',
        total_commits=total_commits,
        # ...
    )
    distribution = PatternGenerator(config).generate()
    assert sum(distribution.values()) == total_commits
```

## CLI Structure (cli/main.py)

Uses Click framework with command groups:

```python
@click.group()
def cli():
    """Main CLI group"""

@cli.command()
@click.option('--pattern', type=str)
def init(pattern):
    """Initialize repository"""

@cli.command()
def generate():
    """Generate commits"""

@cli.command()
def preview():
    """Preview pattern before committing"""

@cli.command()
def push():
    """Push commits to remote"""

@cli.command()
def status():
    """Show repository status"""
```

**Entry point:** `github-activity` command (defined in `pyproject.toml`)

## Common Development Tasks

### Adding a New Pattern Generator

1. **Add generator logic to `generators/pattern_generator.py`:**
   ```python
   def _generate_[pattern_name](self) -> Dict[datetime, int]:
       """Generate [pattern_name] distribution."""
       # Your algorithm here
       return date_to_commits
   ```

2. **Update `_get_generator()` method** to handle new pattern type

3. **Write unit tests** in `tests/unit/test_pattern_generator.py`

4. **Write property-based test** in `tests/property/` to verify invariants

5. **Update config validation** in `models.py` if new pattern_params needed

### Adding a New CLI Command

1. **Add to `cli/main.py`:**
   ```python
   @cli.command()
   @click.option('--arg', type=str, help='Description')
   def new_command(arg):
       """Command description."""
       # Implementation
   ```

2. **Add tests** using `CliRunner`:
   ```python
   from click.testing import CliRunner
   
   def test_new_command():
       runner = CliRunner()
       result = runner.invoke(cli, ['new-command', '--arg', 'value'])
       assert result.exit_code == 0
   ```

### Modifying Configuration System

- Edit `config_manager.py` for loading/parsing
- Edit `models.py` to add/change `PatternConfig` fields
- Update validation in `PatternConfig.validate()`
- Add tests in `tests/unit/test_config_manager.py`

## Non-Obvious Gotchas & Patterns

### Git Operations Gotchas

1. **Timezone-aware datetimes are required**
   - GitPython expects `datetime.datetime` objects with timezone info
   - Use `python-dateutil` or `datetime.timezone.utc`
   - This is validated in `models.py` - dates without tz will raise `ValueError`

2. **Temporary repositories in tests**
   - Use the `temp_repo` fixture from `conftest.py`
   - It's a real Git repo with initial commit, ready for testing
   - Auto-cleaned up after test completes

3. **Custom exceptions for Git errors**
   - Catch `GitCommandError` and wrap in `RepositoryError`
   - Provides clean error handling and context
   - See `services/git_service.py` for pattern

### Date Handling Gotchas

1. **Date ranges are inclusive**
   - `start_date=Jan 1`, `end_date=Jan 5` = 5 days (not 4)
   - Distribution algorithm accounts for this

2. **Daylight saving time edge cases**
   - Use `python-dateutil.rrule` for safe date iteration
   - UTC datetimes avoid DST issues entirely

### Testing Gotchas

1. **Hypothesis requires deadline=None for Git operations**
   - Git operations can be slow, deadline kills tests
   - Use: `@settings(max_examples=20, deadline=None)`

2. **Coverage excludes certain patterns**
   - Lines with `pragma: no cover` are ignored
   - `def __repr__`, `raise NotImplementedError`, `if TYPE_CHECKING:` auto-excluded
   - See `pyproject.toml` for full list

## Configuration Files

### Format Support
- **YAML** (default, human-readable)
- **JSON** (programmatic)

### Example Config (YAML)
```yaml
pattern_type: linear
start_date: 2025-01-01
end_date: 2025-12-31
total_commits: 365
pattern_params:
  # Pattern-specific params here
repo_path: /path/to/repo
message_template: "Commit {count}"
file_content: "Update at {date}"
```

### Validation
- `PatternConfig.validate()` called on load
- Enforces: date ranges, pattern type, commit count > 0
- Raises `ValueError` with context on invalid config

## Error Handling Patterns

### Custom Exceptions

```python
# In services/git_service.py
class RepositoryError(Exception):
    """Exception for repository operation failures."""
    pass

# Usage
try:
    repo.create_head('branch')
except GitCommandError as e:
    raise RepositoryError(f"Failed to create branch: {str(e)}")
```

### Validation Errors
- Raise `ValueError` for input validation failures
- Include helpful context in message
- Caught by CLI, displayed with rich formatting

## Dependencies Overview

### Core Dependencies
- **GitPython** - Git operations
- **Click** - CLI framework
- **PyYAML** - Config file handling
- **python-dateutil** - Safe date operations
- **rich** - Terminal formatting (colors, tables)

### Dev Dependencies
- **pytest** - Test framework
- **pytest-cov** - Coverage reporting
- **pytest-mock** - Mocking fixtures
- **hypothesis** - Property-based testing

## Imports Convention

```python
# Order: standard library → third-party → local imports

from datetime import datetime, timezone
from typing import Dict, Optional, Any

import click
from git import Repo

from github_activity_manipulator.models import PatternConfig
from github_activity_manipulator.services import GitService
```

## Code Style Notes

- **Type hints:** Present but not enforced (no mypy)
- **Docstrings:** Google-style (brief + Args + Returns + Raises)
- **Classes:** PascalCase (`PatternGenerator`, `GitService`)
- **Functions:** snake_case (`generate_commits`, `parse_date`)
- **Private methods:** Underscore prefix (`_generate_linear`)
- **No formatters:** No black, ruff, or isort configured

## Important Files to Know

| File | Purpose | When to edit |
|------|---------|--------------|
| `pyproject.toml` | Package metadata, dependencies, pytest config | Adding deps, changing version |
| `AGENTS.md` | Detailed dev guidelines (complementary to this file) | When guidelines change |
| `models.py` | Data class definitions with validation | Adding new config fields |
| `tests/conftest.py` | Shared test fixtures | Adding new test fixtures |
| `github_activity_manipulator/__init__.py` | Package exports | Rarely needed |

## Resources

- **AGENTS.md** - Detailed coding guidelines and best practices
- **README.md** - Features and installation
- **QUICKSTART.md** - Getting started guide
- **pyproject.toml** - Complete project metadata and config

---

**Last updated:** This file should be kept current as the codebase evolves. Key sections to revisit when making major changes:
- Architecture Overview (if file structure changes)
- Common Development Tasks (if workflows change)
- Gotchas (if new edge cases discovered)
