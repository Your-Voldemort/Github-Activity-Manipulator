# AGENTS.md

This file provides coding guidelines for agentic contributors working on this repository.

## Development Commands

### Installation
```bash
# Install with development dependencies
pip install -e ".[dev]"

# Or install without dev dependencies
pip install -e .
```

### Testing
```bash
# Run all tests (with coverage, as configured in pyproject.toml)
pytest

# Run specific test file
pytest tests/unit/test_pattern_generator.py

# Run specific test function
pytest tests/unit/test_pattern_generator.py::TestPatternGenerator::test_linear_pattern_generation

# Run unit tests only
pytest tests/unit/

# Run property-based tests only
pytest tests/property/

# Run with verbose output (already enabled by default)
pytest -v

# Generate HTML coverage report
pytest --cov=github_activity_manipulator --cov-report=html

# Run without coverage (faster)
pytest --no-cov
```

### Build
```bash
# Build the package
python -m build
```

## Code Style Guidelines

### File Structure
```
github_activity_manipulator/
├── cli/              # Command-line interface (Click-based)
├── services/         # Business logic and orchestration
├── generators/       # Pattern generation algorithms
├── config/           # Configuration management
├── utils/            # Utility functions (date, text)
└── models.py         # Data models (dataclasses)

tests/
├── conftest.py       # Shared pytest fixtures
├── unit/             # Unit tests
└── property/         # Property-based tests (Hypothesis)
```

### Imports
- **Standard library** → **Third-party** → **Local imports**
- Use absolute imports for local modules: `from github_activity_manipulator.models import PatternConfig`
- No `__all__` export lists currently used

### Type Hints
- Type hints are present but not enforced (no mypy)
- Use `typing` for type annotations: `from typing import Dict, Optional, Tuple, Any`
- Use `Optional[T]` for nullable values, not `None | T` (Python 3.10+ not enforced)
- Return type annotations on all functions

### Naming Conventions
- **Classes**: PascalCase (`PatternGenerator`, `GitService`)
- **Functions**: snake_case (`generate_commits`, `parse_date`)
- **Constants**: UPPER_SNAKE_CASE (not commonly used)
- **Private methods**: prefixed with underscore (`_generate_linear`)

### Docstrings
- Use Google-style docstrings (not enforced, but consistent in codebase)
- Include:
  - Brief description
  - `Args:` section with parameter descriptions
  - `Returns:` section for return values
  - `Raises:` section for exceptions

Example:
```python
def create_commit(self, commit_date: datetime, message: str) -> str:
    """Create a commit with a specific timestamp.

    Args:
        commit_date: The datetime for the commit
        message: Commit message

    Returns:
        The commit SHA

    Raises:
        RepositoryError: If repository is not initialized or commit fails
    """
```

### Error Handling
- Use custom exceptions for domain errors: `RepositoryError` (defined in `services/git_service.py`)
- Raise `ValueError` for validation errors
- Provide helpful error messages with context
- Handle third-party exceptions and wrap in domain exceptions

Example:
```python
class RepositoryError(Exception):
    """Exception raised for repository operation errors."""
    pass

def initialize_repository(self, ...):
    try:
        # operation
    except GitCommandError as e:
        raise RepositoryError(f"Failed to initialize repository: {str(e)}")
```

### Data Classes
- Use `@dataclass` for data models in `models.py`
- Implement `validate()` method for validation
- Implement serialization methods: `to_dict()`, `from_dict()`, `to_yaml()`, `from_yaml()`, `to_json()`, `from_json()`

### Configuration
- Use YAML/JSON for configuration files (managed by `ConfigManager`)
- Validate configurations on load
- Support both CLI arguments and config file input

### CLI Development
- Use Click framework (`@click.group`, `@click.command`, `@click.option`)
- Use `Click.testing.CliRunner` for testing CLI commands
- Import CLI entry point: `from github_activity_manipulator.cli.main import cli`

### Testing Guidelines

#### Test Organization
- Unit tests in `tests/unit/`
- Property-based tests in `tests/property/`
- Shared fixtures in `tests/conftest.py`

#### Test Naming
- Files: `test_*.py`
- Classes: `Test*` (e.g., `TestPatternGenerator`)
- Functions: `test_*` (e.g., `test_linear_pattern_generation`)

#### Fixtures
Use fixtures defined in `conftest.py`:
- `temp_dir`: Creates temporary directory (auto-cleanup)
- `temp_repo`: Creates temporary Git repository with initial commit
- `sample_config`: Returns sample configuration dictionary
- `tmp_path`: Built-in pytest fixture for temporary paths

#### Testing Patterns
```python
class TestPatternGenerator:
    """Test the PatternGenerator class."""

    def test_linear_pattern_generation(self):
        """Test linear pattern generates evenly distributed commits."""
        config = PatternConfig(...)
        generator = PatternGenerator(config)
        distribution = generator.generate()
        assert len(distribution) == 5
        assert all(count == 3 for count in distribution.values())

    def test_invalid_pattern_type(self):
        """Test that invalid pattern type raises error."""
        config = PatternConfig(pattern_type='invalid', ...)
        with pytest.raises(ValueError, match="Pattern type must be one of"):
            PatternGenerator(config)
```

#### CLI Testing
```python
from click.testing import CliRunner

class TestCLI:
    def setup_method(self):
        self.runner = CliRunner()

    def test_cli_version(self):
        result = self.runner.invoke(cli, ['--version'])
        assert result.exit_code == 0
        assert '0.1.0' in result.output
```

#### Property-Based Testing (Hypothesis)
```python
from hypothesis import given, strategies as st, settings

@given(
    start_date=st.datetimes(min_value=datetime(2020, 1, 1)),
    end_date=st.datetimes(min_value=datetime(2020, 1, 1))
)
@settings(max_examples=20, deadline=None)
def test_date_range_properties(start_date, end_date):
    """Test that start_date <= end_date is enforced."""
    if start_date > end_date:
        with pytest.raises(ValueError):
            PatternConfig(
                pattern_type='linear',
                start_date=start_date,
                end_date=end_date
            )
```

### Coverage
- Coverage is configured in `pyproject.toml` with exclusions
- Default pytest run includes coverage: `pytest -v --cov=github_activity_manipulator --cov-report=term-missing`
- Exclude lines with: `pragma: no cover`, `def __repr__`, `raise NotImplementedError`, `if TYPE_CHECKING:`

### Git Operations
- Use `GitPython` library: `from git import Repo`
- Wrap GitPython exceptions in `RepositoryError`
- Use temporary repositories for testing (via `temp_repo` fixture)
- Handle timezone-aware datetimes for commit timestamps

### Dependencies
- **Core**: GitPython, Click, PyYAML, python-dateutil, rich
- **Dev**: pytest, pytest-cov, pytest-mock, hypothesis

### Missing Tools (Not Configured)
- No linter (ruff, flake8)
- No formatter (black, ruff)
- No type checker (mypy)
- No import sorter (isort)
- No pre-commit hooks

### CLI Entry Point
- Command: `github-activity`
- Entry: `github_activity_manipulator.cli.main:cli`
- Available subcommands: `init`, `generate`, `preview`, `push`, `status`

### Key Patterns to Follow
1. Validate all user input (CLI args, config files)
2. Use dataclasses for configuration and data models
3. Provide helpful error messages with context
4. Use property-based testing for algorithms with invariants
5. Test CLI commands using `CliRunner`, not subprocess calls
6. Use temporary directories/repos for file and Git operations in tests
7. Wrap third-party exceptions in domain-specific exceptions
