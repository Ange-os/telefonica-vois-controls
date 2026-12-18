# Stub RAG — Cohere + Qdrant (pendiente)

DeepSeek no ofrece embeddings oficiales. Plan:

1. Embeddings con Cohere (`embed-multilingual-v3.0` o similar).
2. Vectores en Qdrant (`QDRANT_URL` / `QDRANT_COLLECTION`).
3. Solo datos corporativos / info general del negocio.
4. Activar con `RAG_ENABLED=true` + keys en `.env`.

API lista: `app.rag.rag_search(query)` → hoy devuelve `[]` sin romper el resto.
