#!/usr/bin/env python3
"""Advanced example showing custom patterns and analysis."""

from datetime import datetime, timedelta
from github_activity_manipulator.models import PatternConfig
from github_activity_manipulator.generators import PatternGenerator


def compare_patterns():
    """Compare different pattern types."""
    print("=" * 70)
    print("Comparing Pattern Types")
    print("=" * 70)
    
    start = datetime(2024, 1, 1)
    end = datetime(2024, 1, 14)
    
    patterns = ['linear', 'random', 'wave']
    
    for pattern_type in patterns:
        config = PatternConfig(
            pattern_type=pattern_type,
            start_date=start,
            end_date=end,
            min_commits_per_day=1,
            max_commits_per_day=5,
        )
        
        generator = PatternGenerator(config)
        distribution = generator.generate()
        total = generator.get_total_commits()
        
        print(f"\n{pattern_type.upper()} Pattern:")
        print(f"  Total commits: {total}")
        print(f"  Average per day: {total / 14:.2f}")
        print(f"  Distribution:")
        
        for date, count in sorted(distribution.items())[:7]:  # Show first week
            bar = "█" * count
            print(f"    {date.date()}: {bar} ({count})")


def create_custom_pattern():
    """Create a custom pattern with specific requirements."""
    print("\n" + "=" * 70)
    print("Creating Custom Pattern")
    print("=" * 70)
    
    # Define custom distribution: active on weekdays, light on weekends
    custom_dist = {}
    start = datetime(2024, 1, 1)
    
    for i in range(31):
        date = start + timedelta(days=i)
        date_str = date.strftime('%Y-%m-%d')
        
        # More commits on weekdays (Mon-Fri)
        if date.weekday() < 5:
            custom_dist[date_str] = 4  # Weekday
        else:
            custom_dist[date_str] = 1  # Weekend
    
    config = PatternConfig(
        pattern_type='custom',
        start_date=start,
        end_date=start + timedelta(days=30),
        custom_distribution=custom_dist,
    )
    
    generator = PatternGenerator(config)
    distribution = generator.generate()
    total = generator.get_total_commits()
    
    print(f"\nCustom Pattern (Weekday-focused):")
    print(f"  Total commits: {total}")
    
    # Analyze weekday vs weekend
    weekday_commits = sum(c for d, c in distribution.items() if d.weekday() < 5)
    weekend_commits = sum(c for d, c in distribution.items() if d.weekday() >= 5)
    
    print(f"  Weekday commits: {weekday_commits}")
    print(f"  Weekend commits: {weekend_commits}")
    print(f"  Ratio: {weekday_commits / weekend_commits:.2f}:1")
    
    # Show first week
    print(f"\n  First week:")
    for date, count in sorted(distribution.items())[:7]:
        day_name = date.strftime('%A')
        bar = "█" * count
        print(f"    {date.date()} ({day_name}): {bar} ({count})")


def analyze_wave_pattern():
    """Analyze wave pattern characteristics."""
    print("\n" + "=" * 70)
    print("Analyzing Wave Pattern")
    print("=" * 70)
    
    config = PatternConfig(
        pattern_type='wave',
        start_date=datetime(2024, 1, 1),
        end_date=datetime(2024, 12, 31),  # Full year
        min_commits_per_day=1,
        max_commits_per_day=10,
    )
    
    generator = PatternGenerator(config)
    distribution = generator.generate()
    
    # Calculate statistics
    commits_per_day = list(distribution.values())
    total = sum(commits_per_day)
    average = total / len(commits_per_day)
    maximum = max(commits_per_day)
    minimum = min(commits_per_day)
    
    print(f"\nWave Pattern Statistics (Full Year):")
    print(f"  Total commits: {total}")
    print(f"  Average per day: {average:.2f}")
    print(f"  Maximum per day: {maximum}")
    print(f"  Minimum per day: {minimum}")
    print(f"  Days with commits: {len(distribution)}")
    
    # Find peak and trough
    max_date = max(distribution.items(), key=lambda x: x[1])
    min_date = min(distribution.items(), key=lambda x: x[1])
    
    print(f"\n  Peak activity: {max_date[0].date()} ({max_date[1]} commits)")
    print(f"  Lowest activity: {min_date[0].date()} ({min_date[1]} commits)")
    
    # Show distribution by month
    print(f"\n  Monthly totals:")
    monthly = {}
    for date, count in distribution.items():
        month_key = date.strftime('%Y-%m')
        monthly[month_key] = monthly.get(month_key, 0) + count
    
    for month in sorted(monthly.keys())[:6]:  # Show first 6 months
        total_month = monthly[month]
        bar = "█" * (total_month // 10)
        print(f"    {month}: {bar} ({total_month})")


def main():
    """Run all examples."""
    compare_patterns()
    create_custom_pattern()
    analyze_wave_pattern()
    
    print("\n" + "=" * 70)
    print("All examples completed!")
    print("=" * 70)


if __name__ == "__main__":
    main()
