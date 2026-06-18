from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from anchor.extractors import TextExtractor


@pytest.mark.unit
def test_text_extractor_reads_file() -> None:
    """Test that TextExtractor reads a text file and returns NormalizedDocument."""
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "test.txt"
        filepath.write_text("Line 1\nLine 2\nLine 3")

        extractor = TextExtractor()
        doc = extractor.extract(filepath)

        assert doc["source"] == str(filepath)
        assert doc["source_format"] == "text"
        assert doc["text"] == "Line 1\nLine 2\nLine 3"
        assert doc["line_start"] == 1
        assert doc["line_end"] == 3


@pytest.mark.unit
def test_text_extractor_single_line() -> None:
    """Test TextExtractor with single-line file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "single.txt"
        filepath.write_text("Single line")

        extractor = TextExtractor()
        doc = extractor.extract(filepath)

        assert doc["line_end"] == 1


@pytest.mark.unit
def test_text_extractor_empty_file() -> None:
    """Test TextExtractor with empty file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "empty.txt"
        filepath.write_text("")

        extractor = TextExtractor()
        doc = extractor.extract(filepath)

        assert doc["text"] == ""
        assert doc["line_start"] == 1
        assert doc["line_end"] == 1  # Empty file still has line_end of 1


@pytest.mark.unit
def test_text_extractor_file_not_found() -> None:
    """Test TextExtractor raises FileNotFoundError for missing file."""
    extractor = TextExtractor()

    with pytest.raises(FileNotFoundError, match="not found"):
        extractor.extract("/nonexistent/path/file.txt")


@pytest.mark.unit
def test_text_extractor_preserves_content() -> None:
    """Test that TextExtractor preserves exact file content."""
    content = "First paragraph.\n\nSecond paragraph.\nWith multiple\nlines."

    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "content.txt"
        filepath.write_text(content)

        extractor = TextExtractor()
        doc = extractor.extract(filepath)

        assert doc["text"] == content
        assert doc["line_end"] == 5  # All lines including empty lines


@pytest.mark.unit
def test_text_extractor_path_string() -> None:
    """Test TextExtractor accepts both Path and string for source."""
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "test.txt"
        filepath.write_text("Content")

        extractor = TextExtractor()

        # Test with Path object
        doc_from_path = extractor.extract(filepath)
        # Test with string
        doc_from_str = extractor.extract(str(filepath))

        assert doc_from_path["text"] == doc_from_str["text"]
        assert doc_from_path["source"] == doc_from_str["source"]
