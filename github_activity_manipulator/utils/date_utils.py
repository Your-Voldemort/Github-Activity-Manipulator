"""Date and time utility functions."""

from datetime import datetime
from typing import Union

from dateutil import parser


def parse_date(date_input: Union[str, datetime]) -> datetime:
    """Parse a date from various formats.
    
    Args:
        date_input: Date string or datetime object
        
    Returns:
        datetime object
        
    Raises:
        ValueError: If date cannot be parsed
    """
    if isinstance(date_input, datetime):
        return date_input
    
    try:
        return parser.parse(date_input)
    except Exception as e:
        raise ValueError(f"Unable to parse date: {date_input}") from e


def format_date(date: datetime, format_str: str = '%Y-%m-%d') -> str:
    """Format a datetime object as a string.
    
    Args:
        date: datetime object to format
        format_str: Format string (default: YYYY-MM-DD)
        
    Returns:
        Formatted date string
    """
    return date.strftime(format_str)


def format_datetime(date: datetime, format_str: str = '%Y-%m-%d %H:%M:%S') -> str:
    """Format a datetime object with time as a string.
    
    Args:
        date: datetime object to format
        format_str: Format string (default: YYYY-MM-DD HH:MM:SS)
        
    Returns:
        Formatted datetime string
    """
    return date.strftime(format_str)
