"""Document processor for chunking and preprocessing documents."""

from typing import List, Dict, Any
import re


class DocumentProcessor:
    """Service for processing and chunking documents."""

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
    ):
        """Initialize document processor.

        Args:
            chunk_size: Maximum size of each chunk in characters
            chunk_overlap: Overlap between chunks in characters
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks.

        Args:
            text: Text to split

        Returns:
            List of text chunks
        """
        if len(text) <= self.chunk_size:
            return [text]

        chunks = []
        start = 0

        while start < len(text):
            end = start + self.chunk_size
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence endings
                last_period = text.rfind(". ", start, end)
                last_newline = text.rfind("\n", start, end)
                last_break = max(last_period, last_newline)
                
                if last_break > start:
                    end = last_break + 1

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            # Move start position with overlap
            start = end - self.chunk_overlap

        return chunks

    def extract_metadata(self, text: str, source: str = None) -> Dict[str, Any]:
        """Extract metadata from document.

        Args:
            text: Document text
            source: Document source

        Returns:
            Dictionary of metadata
        """
        metadata = {
            "length": len(text),
            "word_count": len(text.split()),
            "source": source or "unknown",
        }

        # Extract basic statistics
        lines = text.split("\n")
        metadata["line_count"] = len(lines)

        # Try to extract title from first line
        if lines and len(lines[0]) < 200:
            metadata["title"] = lines[0].strip()

        return metadata

    def clean_text(self, text: str) -> str:
        """Clean and normalize text.

        Args:
            text: Text to clean

        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        text = re.sub(r"\s+", " ", text)
        
        # Remove special characters but keep punctuation
        text = re.sub(r"[^\w\s.,!?;:()\[\]{}\-\"']", "", text)
        
        return text.strip()

    def process_document(
        self,
        text: str,
        source: str = None,
        clean: bool = True,
    ) -> Dict[str, Any]:
        """Process a document into chunks with metadata.

        Args:
            text: Document text
            source: Document source
            clean: Whether to clean the text

        Returns:
            Dictionary with chunks and metadata
        """
        # Clean text if requested
        if clean:
            text = self.clean_text(text)

        # Extract metadata
        metadata = self.extract_metadata(text, source)

        # Chunk text
        chunks = self.chunk_text(text)

        return {
            "original_text": text,
            "chunks": chunks,
            "metadata": metadata,
            "chunk_count": len(chunks),
        }

