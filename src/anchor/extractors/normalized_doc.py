from __future__ import annotations

from typing import TypedDict, NotRequired


class NormalizedDocument(TypedDict):
    """Normalized representation of a document after extraction and before chunking.

    This type represents the output of document extractors (text, markdown, PDF, etc.).
    It contains the extracted text and metadata about the source and structure.
    Extractors populate this before passing to the ingestor for chunking and ingestion.

    See docs/architecture/chunk-metadata-schema.md for more details about metadata fields.
    """

    # Required fields - must be present on every normalized document
    source: str
    """Origin of the content — a file path, URL, or other stable identifier."""

    source_format: str
    """Format identifier for the source: 'markdown', 'text', 'pdf', etc."""

    text: str
    """The full extracted text content from the source document."""

    # Optional structural metadata that extractors may provide
    # These follow the chunk metadata schema conventions
    heading: NotRequired[str]
    """Nearest heading above the current content (for markdown/structured formats)."""

    section: NotRequired[str]
    """Full section path, e.g., 'Chapter 2 > Installation' (for hierarchical docs)."""

    page_number: NotRequired[int]
    """Page number where content appears (meaningful for PDF and paginated formats)."""

    line_start: NotRequired[int]
    """One-based line number of content's first line in extracted text."""

    line_end: NotRequired[int]
    """One-based line number of content's last line in extracted text."""

    chunk_count: NotRequired[int]
    """Total number of chunks produced from this source document."""
