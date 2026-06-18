from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from anchor.extractors import MarkdownExtractor


@pytest.mark.unit
def test_markdown_extractor_reads_file() -> None:
    """Test that MarkdownExtractor reads a markdown file and returns NormalizedDocument."""
    content = "# Introduction\n\nThis is content.\n\n## Subsection\n\nMore content."

    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "test.md"
        filepath.write_text(content)

        extractor = MarkdownExtractor()
        doc = extractor.extract(filepath)

        assert doc["source"] == str(filepath)
        assert doc["source_format"] == "markdown"
        assert doc["text"] == content


@pytest.mark.unit
def test_markdown_extractor_extracts_heading() -> None:
    """Test that MarkdownExtractor extracts the first heading."""
    content = "# Main Title\n\nContent here."

    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "test.md"
        filepath.write_text(content)

        extractor = MarkdownExtractor()
        doc = extractor.extract(filepath)

        assert doc.get("heading") == "Main Title"


@pytest.mark.unit
def test_markdown_extractor_heading_hierarchy() -> None:
    """Test that MarkdownExtractor builds section path from heading hierarchy."""
    content = "# Chapter 1\n\n## Section A\n\n### Subsection\n\nContent."

    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "test.md"
        filepath.write_text(content)

        extractor = MarkdownExtractor()
        doc = extractor.extract(filepath)

        # First heading should be captured
        assert doc.get("heading") == "Chapter 1"
        # Section should show the hierarchy
        assert doc.get("section") == "Chapter 1 > Section A > Subsection"


@pytest.mark.unit
def test_markdown_extractor_no_headings() -> None:
    """Test MarkdownExtractor with document that has no headings."""
    content = "Just plain text\nwith no headings\neverywhere."

    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "test.md"
        filepath.write_text(content)

        extractor = MarkdownExtractor()
        doc = extractor.extract(filepath)

        assert "heading" not in doc
        assert "section" not in doc


@pytest.mark.unit
def test_markdown_extractor_line_count() -> None:
    """Test that MarkdownExtractor correctly counts lines."""
    content = "# Title\n\nLine 2\nLine 3\nLine 4"

    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "test.md"
        filepath.write_text(content)

        extractor = MarkdownExtractor()
        doc = extractor.extract(filepath)

        assert doc["line_start"] == 1
        assert doc["line_end"] == 5


@pytest.mark.unit
def test_markdown_extractor_heading_with_trailing_hashes() -> None:
    """Test MarkdownExtractor handles ATX-style closing hashes."""
    content = "# Title #\n\nContent\n\n## Subsection ##\n\nMore content."

    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "test.md"
        filepath.write_text(content)

        extractor = MarkdownExtractor()
        doc = extractor.extract(filepath)

        assert doc.get("heading") == "Title"
        assert "Subsection" in doc.get("section", "")


@pytest.mark.unit
def test_markdown_extractor_file_not_found() -> None:
    """Test MarkdownExtractor raises FileNotFoundError for missing file."""
    extractor = MarkdownExtractor()

    with pytest.raises(FileNotFoundError, match="not found"):
        extractor.extract("/nonexistent/path/file.md")


@pytest.mark.unit
def test_markdown_extractor_heading_with_formatting() -> None:
    """Test MarkdownExtractor extracts headings with inline formatting."""
    content = "# **Bold** Title\n\n## _Italic_ Section\n\nContent."

    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "test.md"
        filepath.write_text(content)

        extractor = MarkdownExtractor()
        doc = extractor.extract(filepath)

        # Heading extraction should preserve the formatting markers
        assert "**Bold** Title" in doc.get("heading", "")
        assert "_Italic_ Section" in doc.get("section", "")


@pytest.mark.unit
def test_markdown_extractor_multiple_h1_sections() -> None:
    """Test MarkdownExtractor with multiple top-level headings."""
    content = "# First H1\n\nContent.\n\n# Second H1\n\nMore content."

    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "test.md"
        filepath.write_text(content)

        extractor = MarkdownExtractor()
        doc = extractor.extract(filepath)

        # First heading should be captured
        assert doc.get("heading") == "First H1"
        # When a new H1 appears, section is updated to the new H1
        # (since we treat the whole file as one document, the last H1 wins)
        section = doc.get("section", "")
        assert section == "Second H1"
