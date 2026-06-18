from __future__ import annotations

import pytest

from anchor.extractors import NormalizedDocument


@pytest.mark.unit
def test_normalized_document_required_fields() -> None:
    """Test that NormalizedDocument requires source, source_format, and text."""
    doc: NormalizedDocument = {
        "source": "docs/readme.md",
        "source_format": "markdown",
        "text": "# Getting Started\n\nThis is content.",
    }
    assert doc["source"] == "docs/readme.md"
    assert doc["source_format"] == "markdown"
    assert doc["text"] == "# Getting Started\n\nThis is content."


@pytest.mark.unit
def test_normalized_document_with_optional_fields() -> None:
    """Test that NormalizedDocument can include optional metadata fields."""
    doc: NormalizedDocument = {
        "source": "docs/setup.md",
        "source_format": "markdown",
        "text": "Installation steps...",
        "heading": "## Installation",
        "section": "Setup > Installation",
        "line_start": 10,
        "line_end": 25,
    }
    assert doc["source"] == "docs/setup.md"
    assert doc.get("heading") == "## Installation"
    assert doc.get("section") == "Setup > Installation"
    assert doc.get("line_start") == 10
    assert doc.get("line_end") == 25


@pytest.mark.unit
def test_normalized_document_plain_text() -> None:
    """Test NormalizedDocument for plain text format."""
    doc: NormalizedDocument = {
        "source": "notes.txt",
        "source_format": "text",
        "text": "Line 1\nLine 2\nLine 3",
        "line_start": 1,
        "line_end": 3,
    }
    assert doc["source_format"] == "text"
    # Plain text typically omits heading and section
    assert "heading" not in doc
    assert "section" not in doc


@pytest.mark.unit
def test_normalized_document_with_page_number() -> None:
    """Test NormalizedDocument with PDF-specific metadata."""
    doc: NormalizedDocument = {
        "source": "report.pdf",
        "source_format": "pdf",
        "text": "PDF content here",
        "page_number": 3,
        "heading": "Section Title",
        "chunk_count": 22,
    }
    assert doc.get("page_number") == 3
    assert doc.get("chunk_count") == 22
    # PDF typically omits line_start/line_end since they're not meaningful
    assert "line_start" not in doc
