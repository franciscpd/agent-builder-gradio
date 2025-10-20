"""Embedding service using OpenAI API."""

from typing import List
from openai import OpenAI

from app.core.config import settings


class EmbeddingService:
    """Embedding service using OpenAI API for generating embeddings."""

    def __init__(self, model: str = None, api_key: str = None):
        """Initialize embedding service.

        Args:
            model: Name of the OpenAI embedding model
            api_key: Optional API key override
        """
        self.model = model or settings.embedding_model
        self.client = OpenAI(api_key=api_key or settings.openai_api_key)
        self.dimension = settings.embedding_dimensions

    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text using OpenAI API.

        Args:
            text: Text to embed

        Returns:
            List of floats representing the embedding vector

        Raises:
            ValueError: If text is empty
        """
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")

        response = self.client.embeddings.create(
            model=self.model,
            input=text,
        )
        return response.data[0].embedding

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a batch of texts.

        OpenAI supports up to 2048 texts per request.
        For larger batches, this method automatically splits them.

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors
        """
        if not texts:
            return []

        # OpenAI supports up to 2048 texts per request
        batch_size = 2048
        all_embeddings = []

        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            response = self.client.embeddings.create(
                model=self.model,
                input=batch,
            )
            embeddings = [item.embedding for item in response.data]
            all_embeddings.extend(embeddings)

        return all_embeddings

    def get_dimension(self) -> int:
        """Get the dimension of embeddings produced by this model.

        Returns:
            Embedding dimension (1536 for text-embedding-3-small)
        """
        return self.dimension
