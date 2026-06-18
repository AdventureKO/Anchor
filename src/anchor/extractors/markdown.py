from __future__ import annotations

import re
from pathlib import Path

from anchor.extractors.normalized_doc import NormalizedDocument


class MarkdownExtractor:
    """Extracts markdown files (.md) into NormalizedDocument format.

    Markdown files are treated as a single document. The extractor identifies
    heading hierarchy to track section context. Line numbers and character offsets
    are included in the extracted metadata for debugging and retrieval purposes.
    """

    def extract(self, source: str | Path) -> NormalizedDocument:
        """Extract a markdown file and return a normalized document.

        Args:
            source: Path to the markdown file (.md or .markdown)

        Returns:
            NormalizedDocument containing the extracted text and metadata,
            including heading information when available

        Raises:
            FileNotFoundError: If the file does not exist
            IOError: If the file cannot be read
        """
        source_path = Path(source)

        if not source_path.exists():
            raise FileNotFoundError(f"Markdown file not found: {source_path}")

        try:
            text = source_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            # Fall back to latin-1 for files with non-UTF-8 encoding
            text = source_path.read_text(encoding="latin-1")

        # Calculate line count
        lines = text.splitlines()
        line_count = len(lines)

        # Extract heading information from the document
        heading_info = self._extract_heading_info(text, lines)

        # For single-file extraction, the entire file is one document
        doc: NormalizedDocument = {
            "source": str(source_path),
            "source_format": "markdown",
            "text": text,
            "line_start": 1,
            "line_end": line_count if line_count > 0 else 1,
        }

        # Add optional heading/section metadata if found
        if heading_info["heading"]:
            doc["heading"] = heading_info["heading"]
        if heading_info["section"]:
            doc["section"] = heading_info["section"]

        return doc

    def _extract_heading_info(self, text: str, lines: list[str]) -> dict[str, str]:
        """Extract heading information from markdown text.

        Returns the first/top-level heading found, which serves as document context.

        Args:
            text: The full markdown text
            lines: Split text by lines

        Returns:
            Dict with 'heading' and 'section' keys (may be empty strings if not found)
        """
        heading = ""
        section = ""
        heading_stack: list[tuple[int, str]] = []  # (level, heading_text)

        for line in lines:
            # Match ATX-style headings: # Heading, ## Subheading, etc.
            match = re.match(r"^(#+)\s+(.+?)(?:\s*#+)?$", line)
            if match:
                level = len(match.group(1))
                heading_text = match.group(2).strip()

                # Keep only the heading of the appropriate level
                # Pop headings of equal or greater level (less deep nesting)
                while heading_stack and heading_stack[-1][0] >= level:
                    heading_stack.pop()

                heading_stack.append((level, heading_text))

                # Update the current heading (for metadata)
                if not heading:
                    heading = heading_text

        # Build section path from heading stack
        if heading_stack:
            section = " > ".join([text for _level, text in heading_stack])

        return {"heading": heading, "section": section}
