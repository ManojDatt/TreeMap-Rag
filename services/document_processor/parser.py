"""Document parsing and processing services"""

import os
import tempfile
from pathlib import Path
from typing import List, Optional, Tuple
from pageindex_ai.core.exceptions import DocumentProcessingException
from pageindex_ai.utils.helpers import clean_text, split_into_sections


class DocumentParser:
    """Parses documents of various formats"""

    SUPPORTED_FORMATS = ["pdf", "docx", "txt", "html"]

    @staticmethod
    def parse_file(file_path: str) -> Tuple[str, Optional[int]]:
        """
        Parse document and extract text
        Returns: (text_content, page_count)
        """
        file_ext = Path(file_path).suffix.lower().lstrip(".")

        if file_ext == "pdf":
            return DocumentParser._parse_pdf(file_path)
        elif file_ext == "docx":
            return DocumentParser._parse_docx(file_path)
        elif file_ext == "txt":
            return DocumentParser._parse_txt(file_path)
        elif file_ext == "html":
            return DocumentParser._parse_html(file_path)
        else:
            raise DocumentProcessingException(f"Unsupported file format: {file_ext}")

    @staticmethod
    def _parse_pdf(file_path: str) -> Tuple[str, Optional[int]]:
        """Parse PDF file"""
        try:
            import pdfplumber
        except ImportError:
            raise DocumentProcessingException(
                "pdfplumber not installed. Install with: pip install pdfplumber"
            )

        try:
            text_content = []
            with pdfplumber.open(file_path) as pdf:
                page_count = len(pdf.pages)
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_content.append(text)
            return "\n\n".join(text_content), page_count
        except Exception as e:
            raise DocumentProcessingException(f"Failed to parse PDF: {str(e)}")

    @staticmethod
    def _parse_docx(file_path: str) -> Tuple[str, None]:
        """Parse DOCX file"""
        try:
            from docx import Document as DocxDocument
        except ImportError:
            raise DocumentProcessingException(
                "python-docx not installed. Install with: pip install python-docx"
            )

        try:
            doc = DocxDocument(file_path)
            text_content = [para.text for para in doc.paragraphs if para.text.strip()]
            return "\n\n".join(text_content), None
        except Exception as e:
            raise DocumentProcessingException(f"Failed to parse DOCX: {str(e)}")

    @staticmethod
    def _parse_txt(file_path: str) -> Tuple[str, None]:
        """Parse TXT file"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read(), None
        except Exception as e:
            raise DocumentProcessingException(f"Failed to parse TXT: {str(e)}")

    @staticmethod
    def _parse_html(file_path: str) -> Tuple[str, None]:
        """Parse HTML file"""
        try:
            from html.parser import HTMLParser

            class HTMLTextExtractor(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.text_content = []
                    self.skip_tags = {"script", "style"}
                    self.current_tag = None

                def handle_starttag(self, tag, attrs):
                    self.current_tag = tag

                def handle_endtag(self, tag):
                    if tag in ["p", "div", "h1", "h2", "h3", "h4", "h5", "h6"]:
                        self.text_content.append("\n")
                    self.current_tag = None

                def handle_data(self, data):
                    if self.current_tag not in self.skip_tags:
                        text = data.strip()
                        if text:
                            self.text_content.append(text)

            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()

            parser = HTMLTextExtractor()
            parser.feed(html_content)
            return " ".join(parser.text_content), None
        except Exception as e:
            raise DocumentProcessingException(f"Failed to parse HTML: {str(e)}")


class LayoutAnalyzer:
    """Analyzes document layout and structure"""

    @staticmethod
    def detect_headings(text: str) -> List[Tuple[str, int, int]]:
        """
        Detect heading patterns
        Returns: List of (heading_text, start_pos, end_pos)
        """
        headings = []
        lines = text.split("\n")
        current_pos = 0

        for line in lines:
            line_stripped = line.strip()
            # Simple heuristic: all caps or short lines starting with number
            if (
                line_stripped.isupper() and len(line_stripped) > 3
            ) or line_stripped[0:1].isdigit():
                headings.append((line_stripped, current_pos, current_pos + len(line)))

            current_pos += len(line) + 1  # +1 for newline

        return headings

    @staticmethod
    def detect_sections(text: str) -> List[Tuple[str, int, int]]:
        """
        Detect major sections by paragraph breaks
        Returns: List of (section_text, start_pos, end_pos)
        """
        sections = []
        paragraphs = text.split("\n\n")
        current_pos = 0

        for para in paragraphs:
            if para.strip():
                start = current_pos
                end = current_pos + len(para)
                sections.append((para.strip(), start, end))
                current_pos = end + 2  # +2 for paragraph break

        return sections

    @staticmethod
    def analyze_structure(text: str) -> dict:
        """Analyze overall document structure"""
        headings = LayoutAnalyzer.detect_headings(text)
        sections = LayoutAnalyzer.detect_sections(text)
        lines = text.split("\n")

        return {
            "total_characters": len(text),
            "total_lines": len(lines),
            "total_paragraphs": len(text.split("\n\n")),
            "estimated_headings": len(headings),
            "estimated_sections": len(sections),
            "headings": headings[:20],  # First 20 headings
            "avg_paragraph_length": len(text) // len(text.split("\n\n")) if text else 0,
        }
