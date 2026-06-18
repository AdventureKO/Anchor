from __future__ import annotations

from pathlib import Path

from anchor.extractors.normalized_doc import NormalizedDocument


class TextExtractor:
    """Extracts text from plain text files (.txt) into NormalizedDocument format.

    Plain text files are treated as a single document. Line numbers and character
    offsets are included in the extracted metadata for debugging and retrieval purposes.
    """

    def extract(self, source: str | Path) -> NormalizedDocument:
        """Extract a plain text file and return a normalized document.

        Args:
            source: Path to the text file (.txt)

        Returns:
            NormalizedDocument containing the extracted text and metadata

        Raises:
            FileNotFoundError: If the file does not exist
            IOError: If the file cannot be read
        """
        source_path = Path(source)

        if not source_path.exists():
            raise FileNotFoundError(f"Text file not found: {source_path}")

        try:
            text = source_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            # Fall back to latin-1 for files with non-UTF-8 encoding
            text = source_path.read_text(encoding="latin-1")

        # Calculate line count
        lines = text.splitlines()
        line_count = len(lines)

        # For single-file extraction, the entire file is one document
        doc: NormalizedDocument = {
            "source": str(source_path),
            "source_format": "text",
            "text": text,
            "line_start": 1,
            "line_end": line_count if line_count > 0 else 1,
        }

        return doc
