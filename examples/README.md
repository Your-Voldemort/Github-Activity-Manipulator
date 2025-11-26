# Examples

This directory contains example scripts demonstrating various uses of the GitHub Activity Manipulator library.

## Files

### `simple_example.py`
Basic example showing:
- Creating repository and pattern configurations
- Previewing patterns
- Saving configurations to files
- Basic workflow

**Run it:**
```bash
python examples/simple_example.py
```

### `advanced_example.py`
Advanced example demonstrating:
- Comparing different pattern types
- Creating custom patterns (e.g., weekday-focused)
- Analyzing pattern characteristics
- Statistical analysis of distributions

**Run it:**
```bash
python examples/advanced_example.py
```

## Running Examples

Make sure the package is installed first:

```bash
# Install in development mode
pip install -e .
```

Then run any example:

```bash
python examples/simple_example.py
python examples/advanced_example.py
```

## Example Configurations

See `example_config.yaml` in the project root for a complete configuration file example.

## Creating Your Own Examples

You can use these as templates for your own scripts:

```python
from github_activity_manipulator.models import PatternConfig
from github_activity_manipulator.generators import PatternGenerator
from datetime import datetime

# Create a pattern
config = PatternConfig(
    pattern_type='wave',
    start_date=datetime(2024, 1, 1),
    end_date=datetime(2024, 12, 31),
    min_commits_per_day=1,
    max_commits_per_day=5,
)

# Generate distribution
generator = PatternGenerator(config)
distribution = generator.generate()

# Analyze it
for date, count in sorted(distribution.items()):
    print(f"{date.date()}: {count} commits")
```
