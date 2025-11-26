#!/usr/bin/env python3
"""Simple example of using GitHub Activity Manipulator programmatically."""

from datetime import datetime
from github_activity_manipulator.models import (
    ApplicationConfig,
    PatternConfig,
    RepositoryConfig,
)
from github_activity_manipulator.services.commit_orchestrator import CommitOrchestrator
from github_activity_manipulator.generators import preview_pattern


def main():
    """Demonstrate basic usage of the library."""
    
    print("=" * 70)
    print("GitHub Activity Manipulator - Example Usage")
    print("=" * 70)
    
    # 1. Create a repository configuration
    print("\n1. Creating repository configuration...")
    repo_config = RepositoryConfig(
        path="./example-activity-repo",
        remote_url="https://github.com/username/example-repo.git",
        author_name="Example User",
        author_email="user@example.com",
    )
    print(f"   Repository: {repo_config.path}")
    
    # 2. Create a pattern configuration
    print("\n2. Creating pattern configuration...")
    pattern_config = PatternConfig(
        pattern_type='wave',
        start_date=datetime(2024, 1, 1),
        end_date=datetime(2024, 1, 31),
        min_commits_per_day=1,
        max_commits_per_day=5,
    )
    print(f"   Pattern: {pattern_config.pattern_type}")
    print(f"   Date Range: {pattern_config.start_date.date()} to {pattern_config.end_date.date()}")
    
    # 3. Create application configuration
    print("\n3. Creating application configuration...")
    app_config = ApplicationConfig(
        repository=repo_config,
        pattern=pattern_config,
        commit_message_template="Daily activity update {date}",
        file_template="Activity log for {date}\nCommit: {commit_number}\n",
    )
    
    # 4. Preview the pattern
    print("\n4. Previewing pattern...")
    print("-" * 70)
    preview_lines = preview_pattern(pattern_config, max_width=40)
    for line in preview_lines:
        print(f"   {line}")
    print("-" * 70)
    
    # 5. Save configuration to file
    print("\n5. Saving configuration to YAML...")
    app_config.to_yaml("example_generated_config.yaml")
    print("   ✓ Configuration saved to: example_generated_config.yaml")
    
    # 6. Show what would happen (dry run)
    print("\n6. Simulating commit generation (dry run)...")
    print("   NOTE: This would create a new repository. Skipping actual generation.")
    print("   To actually generate commits, uncomment the code below:")
    print()
    print("   # orchestrator = CommitOrchestrator(app_config)")
    print("   # stats = orchestrator.generate_commits(dry_run=False)")
    print("   # print(f'   Created {stats[\"total_commits\"]} commits')")
    print("   # orchestrator.close()")
    
    print("\n" + "=" * 70)
    print("Example completed successfully!")
    print("=" * 70)
    print("\nNext steps:")
    print("  1. Review the generated config: example_generated_config.yaml")
    print("  2. Modify it as needed")
    print("  3. Run: github-activity generate --config example_generated_config.yaml")
    print("  4. Push: github-activity push --config example_generated_config.yaml")
    print()


if __name__ == "__main__":
    main()
