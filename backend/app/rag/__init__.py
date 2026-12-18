"""Stub RAG — listo para Cohere embeddings + Qdrant sin romper el resto.

Uso futuro:
  from app.rag.client import rag_search
  hits = rag_search("horarios atención")
"""

from __future__ import annotations

from typing import Any

from app.config import settings


def rag_enabled() -> bool:
    return bool(settings.rag_enabled and settings.cohere_api_key and settings.qdrant_url)


def rag_search(query: str, *, limit: int = 5) -> list[dict[str, Any]]:
    """Busca documentos corporativos. Hoy: no-op / lista vacía.

    TODO: embed con Cohere → query Qdrant collection `settings.qdrant_collection`.
    """
    if not query.strip():
        return []
    if not rag_enabled():
        return []
    # Placeholder: no llama APIs externas hasta configurar.
    return []


def rag_context_block(query: str) -> str:
    hits = rag_search(query)
    if not hits:
        return ""
    lines = ["Contexto corporativo (RAG):"]
    for h in hits:
        lines.append(f"- {h.get('text', h)}")
    return "\n".join(lines)
