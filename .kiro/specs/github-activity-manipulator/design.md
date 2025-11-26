# Design Document

## Overview

The GitHub Activity Manipulator is a Python command-line application that programmatically creates and manages Git commits with custom timestamps to manipulate GitHub contribution graphs. The system uses the GitPython library for Git operations and provides a clean CLI interface using argparse or Click. The architecture follows a modular design with clear separation between Git operations, pattern generation, configuration management, and user interface components.

## Architecture

The system follows a layered architecture:

1. **CLI Layer**: Handles user input, argument parsing, and output formatting
2. **Service Layer**: Orchestrates business logic and coordinates between components
3. **Git Operations Layer**: Manages all Git repository interactions
4. **Pattern Generation Layer**: Creates commit distribution patterns
5. **Configuration Layer**: Handles configuration file parsing and validation
6. **Utilities Layer**: Provides common helper functions

### Technology Stack

- **Python 3.8+**: Core language
- **GitPython**: Git repository manipulation
- **Click**: Modern CLI framework with better UX than argparse
- **PyYAML**: YAML configuration file parsing
- **python-dateutil**: Advanced date parsing and manipulation
- **rich**: Terminal output formatting and progress bars

## Components and Interfaces

### 1. CLI Module (`cli.py`)

**Responsibility**: Command-line interface and user interaction

**Key Functions**:
- `main()`: Entry point for the application
- `init_command()`: Handle repository initialization
- `generate_command()`: Handle commit generation
- `preview_command()`: Display pattern preview
- `push_command()`: Push commits to remote

**Interface**:
```python
@click.group()
def cli():
    """GitHub Activity Manipulator CLI"""
    pass

@cli.command()
@click.option('--path', required=True, help='Repository path')
@click.option('--remote', help='Remote repository URL')
def init(path: str, remote: str):
    """Initialize a repository for activity manipulation"""
    pass
```

### 2. Git Service (`git_service.py`)

**Responsibility**: All Git repository operations

**Key Methods**:
- `initialize_repository(path, remote_url, user_name, user_email)`: Create and configure repository
- `create_commit(date, message, file_changes)`: Create a single backdated commit
- `push_commits(force, remote_name, branch)`: Push commits to remote
- `validate_repository(path)`: Check repository status

**Interface**:
```python
class GitService:
    def __init__(self, repo_path: str):
        self.repo_path = repo_path
        self.repo = None
    
    def create_commit(self, commit_date: datetime, message: str, 
                     file_changes: Dict[str, str]) -> str:
        """Create a commit with specified date and changes"""
        pass
```

### 3. Pattern Generator (`pattern_generator.py`)

**Responsibility**: Generate commit distribution patterns

**Key Methods**:
- `generate_linear_pattern(start_date, end_date, commits_per_day)`: Linear distribution
- `generate_random_pattern(start_date, end_date, min_commits, max_commits)`: Random distribution
- `generate_wave_pattern(start_date, end_date, amplitude, frequency)`: Sinusoidal pattern
- `generate_custom_pattern(pattern_config)`: Custom pattern from configuration

**Interface**:
```python
class PatternGenerator:
    def generate_pattern(self, pattern_type: str, start_date: datetime,
                        end_date: datetime, **kwargs) -> List[datetime]:
        """Generate list of commit timestamps based on pattern"""
        pass
```

### 4. Configuration Manager (`config_manager.py`)

**Responsibility**: Load, validate, and manage configuration

**Key Methods**:
- `load_config(file_path)`: Load configuration from file
- `validate_config(config)`: Validate configuration structure and values
- `merge_config(file_config, cli_config)`: Merge CLI args with file config

**Interface**:
```python
class ConfigManager:
    def load_config(self, file_path: str) -> Dict:
        """Load configuration from JSON or YAML file"""
        pass
    
    def validate_config(self, config: Dict) -> Tuple[bool, List[str]]:
        """Validate configuration and return (is_valid, errors)"""
        pass
```

### 5. File Content Generator (`content_generator.py`)

**Responsibility**: Generate file content for commits

**Key Methods**:
- `generate_content(template, variables)`: Generate content from template
- `create_activity_log(timestamp, commit_number)`: Create default log entry
- `apply_template_variables(template, context)`: Substitute template variables

**Interface**:
```python
class ContentGenerator:
    def generate_content(self, template: str, context: Dict) -> str:
        """Generate file content with variable substitution"""
        pass
```

### 6. Validator (`validator.py`)

**Responsibility**: Validate system configuration and prerequisites

**Key Methods**:
- `validate_git_installation()`: Check Git is installed
- `validate_repository_path(path)`: Validate path exists or can be created
- `validate_remote_url(url)`: Validate GitHub URL format
- `validate_date_range(start, end)`: Validate date range is logical

## Data Models

### CommitSpec

Represents a single commit to be created:

```python
@dataclass
class CommitSpec:
    timestamp: datetime
    message: str
    file_changes: Dict[str, str]  # filename -> content
    author_name: str
    author_email: str
```

### PatternConfig

Configuration for pattern generation:

```python
@dataclass
class PatternConfig:
    pattern_type: str  # 'linear', 'random', 'wave', 'custom'
    start_date: datetime
    end_date: datetime
    min_commits_per_day: int = 1
    max_commits_per_day: int = 10
    custom_distribution: Optional[Dict[str, int]] = None  # date -> count
```

### RepositoryConfig

Repository configuration:

```python
@dataclass
class RepositoryConfig:
    path: str
    remote_url: Optional[str] = None
    remote_name: str = 'origin'
    branch: str = 'main'
    author_name: Optional[str] = None
    author_email: Optional[str] = None
```

### ApplicationConfig

Complete application configuration:

```python
@dataclass
class ApplicationConfig:
    repository: RepositoryConfig
    pattern: PatternConfig
    file_template: Optional[str] = None
    commit_message_template: str = "Activity update {date}"
    force_push: bool = False
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: Commit timestamp accuracy
*For any* valid date and commit message, when a commit is created with that date, the resulting Git commit timestamp SHALL exactly match the specified date.
**Validates: Requirements 1.1, 1.4**

### Property 2: Commit distribution correctness
*For any* date range and commit frequency specification, all generated commits SHALL fall within the specified date range and match the requested distribution pattern.
**Validates: Requirements 1.2**

### Property 3: Author information preservation
*For any* configured author name and email, all created commits SHALL contain exactly those author details regardless of commit timestamp.
**Validates: Requirements 1.3**

### Property 4: File changes inclusion
*For any* commit with specified file content, the resulting Git commit SHALL contain those exact file changes.
**Validates: Requirements 1.5**

### Property 5: Pattern distribution accuracy
*For any* pattern specification with daily commit counts, the generated commits SHALL match the specified distribution with the correct number of commits per day.
**Validates: Requirements 2.1**

### Property 6: Pattern type characteristics
*For any* predefined pattern type (linear, random, wave) and date range, the generated commit distribution SHALL exhibit the mathematical characteristics of that pattern type.
**Validates: Requirements 2.2**

### Property 7: Pattern constraint satisfaction
*For any* pattern with minimum and maximum commits per day, all generated days SHALL have commit counts within those bounds and all timestamps SHALL fall within the specified date range.
**Validates: Requirements 2.3, 2.5**

### Property 8: Configuration round-trip
*For any* valid pattern configuration, serializing to a file and then parsing back SHALL produce an equivalent configuration.
**Validates: Requirements 2.4**

### Property 9: Repository initialization completeness
*For any* valid path, initializing a repository SHALL create a valid Git repository with a default branch containing an initial commit.
**Validates: Requirements 3.1, 3.5**

### Property 10: Configuration persistence
*For any* provided user name, email, and remote URL, after repository initialization the Git configuration SHALL contain exactly those values.
**Validates: Requirements 3.2, 3.3**

### Property 11: Initialization idempotence
*For any* repository path, initializing a repository twice SHALL detect the existing repository and prevent re-initialization without corrupting the repository state.
**Validates: Requirements 3.4**

### Property 12: Force push flag correctness
*For any* push operation, when force push is enabled, the Git command SHALL include the force flag; when disabled, it SHALL NOT include the force flag.
**Validates: Requirements 4.2**

### Property 13: Push error reporting
*For any* failed push operation, the system SHALL return an error message describing the failure.
**Validates: Requirements 4.4**

### Property 14: Push confirmation accuracy
*For any* successful push operation, the confirmation message SHALL contain the correct count of commits pushed.
**Validates: Requirements 4.5**

### Property 15: Path validation correctness
*For any* path string, the validator SHALL correctly identify whether the path exists, can be created, or is invalid.
**Validates: Requirements 5.2**

### Property 16: URL format validation
*For any* URL string, the validator SHALL correctly identify whether it matches valid GitHub URL formats.
**Validates: Requirements 5.3**

### Property 17: Preview side-effect freedom
*For any* pattern specification, running preview SHALL NOT create any commits in the repository.
**Validates: Requirements 6.1**

### Property 18: Preview accuracy
*For any* pattern specification, the preview output SHALL contain all commit dates and counts, properly organized by time period, with a total that matches the sum of individual counts.
**Validates: Requirements 6.2, 6.3, 6.4**

### Property 19: CLI argument parsing
*For any* valid combination of CLI arguments, the system SHALL correctly parse and apply those arguments.
**Validates: Requirements 7.1**

### Property 20: CLI error messages
*For any* invalid CLI arguments, the system SHALL return an error message and usage information.
**Validates: Requirements 7.2**

### Property 21: Exit code correctness
*For any* operation, the system SHALL exit with code 0 on success and non-zero on failure.
**Validates: Requirements 7.4**

### Property 22: File pattern application
*For any* file pattern specification, each generated commit SHALL contain files matching that pattern.
**Validates: Requirements 8.1, 8.4**

### Property 23: Template variable substitution
*For any* template with variables (date, commit number, random data), the generated content SHALL have all variables correctly substituted.
**Validates: Requirements 8.2**

### Property 24: Default file creation
*For any* commit generated without a file pattern, the commit SHALL contain a default activity log file with a timestamp.
**Validates: Requirements 8.3**

### Property 25: Custom content preservation
*For any* custom file content provided, the generated commits SHALL contain exactly that content.
**Validates: Requirements 8.5**

### Property 26: Error message quality
*For any* operation failure (Git, file system, or network), the error message SHALL be user-friendly and contain specific details about what failed and why.
**Validates: Requirements 9.1, 9.2, 9.3**

### Property 27: Input validation timing
*For any* invalid input, the system SHALL reject it and return an error before attempting any operations.
**Validates: Requirements 9.4**

### Property 28: Error cleanup
*For any* operation that fails mid-execution, the system SHALL clean up partial changes where possible.
**Validates: Requirements 9.5**

### Property 29: Configuration file loading
*For any* valid configuration file (JSON or YAML), the system SHALL correctly load and parse the settings.
**Validates: Requirements 10.1, 10.2**

### Property 30: Configuration validation errors
*For any* invalid configuration values, the system SHALL report specific validation errors identifying what is wrong.
**Validates: Requirements 10.3**

### Property 31: CLI precedence
*For any* setting specified in both CLI arguments and configuration file, the CLI argument value SHALL take precedence.
**Validates: Requirements 10.4**

## Error Handling

The system implements comprehensive error handling at multiple levels:

### Git Operation Errors
- Wrap all GitPython operations in try-except blocks
- Catch `GitCommandError` for Git command failures
- Catch `InvalidGitRepositoryError` for invalid repository access
- Provide context-specific error messages that explain what operation failed and why

### File System Errors
- Catch `OSError`, `PermissionError`, and `FileNotFoundError`
- Include the specific path in error messages
- Validate paths before attempting operations
- Clean up partial directory structures on initialization failure

### Network Errors
- Catch connection errors during push operations
- Distinguish between authentication failures (401/403), network issues, and repository errors
- Provide actionable error messages (e.g., "Check your access token" vs "Check network connection")

### Validation Errors
- Validate all inputs before processing
- Return structured error information with field-level details
- Use custom exception classes for different error categories:
  - `ValidationError`: Invalid input data
  - `ConfigurationError`: Invalid configuration
  - `RepositoryError`: Repository operation failures
  - `PatternError`: Pattern generation failures

### Cleanup Strategy
- Use context managers for resource management
- Implement rollback for multi-step operations
- Track created commits and files for potential cleanup
- Provide a `--dry-run` mode for safe testing

## Testing Strategy

The system uses a dual testing approach combining unit tests and property-based tests to ensure comprehensive coverage.

### Unit Testing

Unit tests verify specific examples, edge cases, and integration points:

- **CLI Tests**: Test specific command invocations and argument combinations
- **Edge Cases**: Empty repositories, single-day patterns, boundary dates
- **Error Conditions**: Invalid paths, missing Git, malformed configs
- **Integration Points**: Git configuration persistence, file system operations

Unit tests use pytest as the testing framework with fixtures for repository setup and teardown.

### Property-Based Testing

Property-based tests verify universal properties across all inputs using **Hypothesis**, the leading property-based testing library for Python.

**Configuration**:
- Each property test SHALL run a minimum of 100 iterations
- Use Hypothesis strategies to generate random but valid test data
- Configure appropriate example generation for dates, strings, and patterns

**Test Tagging**:
- Each property-based test MUST include a comment tag in this exact format:
  ```python
  # Feature: github-activity-manipulator, Property 1: Commit timestamp accuracy
  ```
- This links the test to the specific correctness property in this design document

**Property Test Implementation**:
- Each correctness property SHALL be implemented by a SINGLE property-based test
- Tests SHALL use Hypothesis strategies for generating test data:
  - `st.datetimes()` for commit timestamps
  - `st.text()` for commit messages and file content
  - `st.integers()` for commit counts
  - Custom strategies for pattern configurations
- Tests SHALL verify the property holds across all generated inputs

**Example Property Test Structure**:
```python
from hypothesis import given, strategies as st

# Feature: github-activity-manipulator, Property 1: Commit timestamp accuracy
@given(
    commit_date=st.datetimes(min_value=datetime(2020, 1, 1)),
    message=st.text(min_size=1)
)
def test_commit_timestamp_accuracy(commit_date, message):
    """Verify commits are created with exact specified timestamps"""
    # Test implementation
    pass
```

### Test Organization

```
tests/
├── unit/
│   ├── test_cli.py
│   ├── test_git_service.py
│   ├── test_pattern_generator.py
│   ├── test_config_manager.py
│   └── test_validators.py
├── property/
│   ├── test_commit_properties.py
│   ├── test_pattern_properties.py
│   ├── test_config_properties.py
│   └── test_error_properties.py
└── conftest.py  # Shared fixtures
```

### Testing Tools
- **pytest**: Test runner and framework
- **Hypothesis**: Property-based testing
- **pytest-mock**: Mocking for external dependencies
- **pytest-cov**: Code coverage reporting

## Implementation Notes

### Git Timestamp Manipulation

Git commits have two timestamps: author date and committer date. To properly backdate commits:

```python
import os
from datetime import datetime

def create_backdated_commit(repo, date, message, files):
    # Set environment variables for Git
    env = os.environ.copy()
    env['GIT_AUTHOR_DATE'] = date.isoformat()
    env['GIT_COMMITTER_DATE'] = date.isoformat()
    
    # Stage files
    for filename, content in files.items():
        with open(os.path.join(repo.working_dir, filename), 'w') as f:
            f.write(content)
        repo.index.add([filename])
    
    # Create commit with custom environment
    repo.index.commit(message, author_date=date, commit_date=date)
```

### Pattern Generation Algorithms

**Linear Pattern**: Evenly distribute commits across date range
```python
def generate_linear(start, end, total_commits):
    days = (end - start).days + 1
    commits_per_day = total_commits // days
    remainder = total_commits % days
    # Distribute remainder across first N days
```

**Random Pattern**: Random commits within min/max bounds
```python
def generate_random(start, end, min_commits, max_commits):
    for day in date_range(start, end):
        count = random.randint(min_commits, max_commits)
        # Generate count commits for this day
```

**Wave Pattern**: Sinusoidal distribution
```python
def generate_wave(start, end, amplitude, frequency):
    days = (end - start).days + 1
    for i in range(days):
        # Use sine function to determine commits
        commits = int(amplitude * (1 + math.sin(2 * math.pi * frequency * i / days)))
```

### Configuration File Format

**YAML Example**:
```yaml
repository:
  path: ./my-activity-repo
  remote_url: https://github.com/user/repo.git
  author_name: John Doe
  author_email: john@example.com

pattern:
  type: wave
  start_date: 2024-01-01
  end_date: 2024-12-31
  min_commits_per_day: 1
  max_commits_per_day: 10

file_template: |
  Activity log entry
  Date: {date}
  Commit: {commit_number}

commit_message_template: "Daily activity {date}"
```

### Security Considerations

- Never log or display GitHub personal access tokens
- Store tokens in environment variables or secure credential stores
- Validate all file paths to prevent directory traversal
- Sanitize user input in commit messages and file content
- Warn users about force push implications

### Performance Considerations

- Batch commit operations when possible
- Use progress bars for operations creating many commits
- Implement lazy loading for large pattern configurations
- Consider memory usage when generating thousands of commits
- Provide options to limit commit batch sizes

## Future Enhancements

Potential features for future versions:

1. **Visual Pattern Designer**: Interactive tool to design contribution graph patterns
2. **GitHub API Integration**: Verify contribution graph updates without manual checking
3. **Pattern Templates**: Pre-built patterns (spelling words, drawing shapes)
4. **Multi-Repository Support**: Coordinate activity across multiple repositories
5. **Contribution Analytics**: Analyze and replicate existing contribution patterns
6. **Undo/Rollback**: Safely remove generated commits
7. **Scheduling**: Automated commit generation on a schedule
8. **Collaboration Patterns**: Generate realistic multi-contributor patterns
