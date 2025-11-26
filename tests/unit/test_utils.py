"""Unit tests for utility functions."""

from datetime import datetime

import pytest

from github_activity_manipulator.utils import (
    parse_date,
    format_date,
    format_datetime,
    create_box,
    format_list,
    truncate_string,
)


class TestDateUtils:
    """Test date utility functions."""
    
    def test_parse_date_from_string(self):
        """Test parsing date from string."""
        date = parse_date("2024-01-15")
        assert date.year == 2024
        assert date.month == 1
        assert date.day == 15
    
    def test_parse_date_from_datetime(self):
        """Test parsing date from datetime object."""
        original = datetime(2024, 1, 15, 12, 30)
        parsed = parse_date(original)
        assert parsed == original
    
    def test_parse_invalid_date(self):
        """Test parsing invalid date raises error."""
        with pytest.raises(ValueError, match="Unable to parse date"):
            parse_date("invalid-date")
    
    def test_format_date(self):
        """Test formatting date."""
        date = datetime(2024, 1, 15, 12, 30)
        formatted = format_date(date)
        assert formatted == "2024-01-15"
    
    def test_format_date_custom_format(self):
        """Test formatting date with custom format."""
        date = datetime(2024, 1, 15, 12, 30)
        formatted = format_date(date, '%d/%m/%Y')
        assert formatted == "15/01/2024"
    
    def test_format_datetime(self):
        """Test formatting datetime with time."""
        date = datetime(2024, 1, 15, 12, 30, 45)
        formatted = format_datetime(date)
        assert formatted == "2024-01-15 12:30:45"


class TestTextUtils:
    """Test text utility functions."""
    
    def test_create_box(self):
        """Test creating boxed text."""
        box = create_box("Title", ["Line 1", "Line 2"], width=30)
        lines = box.split('\n')
        
        # Should have top border, title, separator, 2 content lines, bottom border
        assert len(lines) == 6
        assert lines[0].startswith('┌')
        assert lines[-1].startswith('└')
    
    def test_create_box_without_title(self):
        """Test creating box without title."""
        box = create_box("", ["Line 1"], width=30)
        lines = box.split('\n')
        
        # Should have top border, 1 content line, bottom border (no title/separator)
        assert len(lines) == 3
    
    def test_format_list(self):
        """Test formatting list with bullets."""
        formatted = format_list(["Item 1", "Item 2", "Item 3"])
        lines = formatted.split('\n')
        
        assert len(lines) == 3
        assert all(line.startswith('•') for line in lines)
    
    def test_format_list_custom_bullet(self):
        """Test formatting list with custom bullet."""
        formatted = format_list(["Item 1", "Item 2"], bullet='-')
        lines = formatted.split('\n')
        
        assert all(line.startswith('-') for line in lines)
    
    def test_truncate_string_no_truncation(self):
        """Test truncating string that doesn't need truncation."""
        text = "Short text"
        result = truncate_string(text, 20)
        assert result == text
    
    def test_truncate_string_with_truncation(self):
        """Test truncating long string."""
        text = "This is a very long text that needs truncation"
        result = truncate_string(text, 20)
        
        assert len(result) == 20
        assert result.endswith("...")
    
    def test_truncate_string_custom_suffix(self):
        """Test truncating with custom suffix."""
        text = "Long text here"
        result = truncate_string(text, 10, suffix=">>")
        
        assert len(result) == 10
        assert result.endswith(">>")
