# Question 5 – Most Complex Database Code

**Project:** CyberSec RAG (`Cyberag`)

**Source file:** https://github.com/meh-akshaya/Cyberag/blob/main/backend/app/rag/retriever.py

**Supporting index definitions:** https://github.com/meh-akshaya/Cyberag/blob/main/backend/app/models/knowledge.py

I picked the hybrid retrieval module (`backend/app/rag/retriever.py`) from my CyberSec RAG project as my most complex database code.

It searches document chunks in PostgreSQL using two methods:
- **Vector similarity search** (`_vector_search`) using `pgvector` cosine distance (`Embedding.embedding.cosine_distance`) to find semantically similar chunks.
- **Full-text search** (`_fts_search`) using PostgreSQL's `websearch_to_tsquery` and `ts_rank_cd` against a stored `search_vector` column.

Both result sets are combined using **Reciprocal Rank Fusion** (`_reciprocal_rank_fusion`, with `rrf_k=60`), and duplicate chunk text is removed using SHA-256 hashing.

Access-control rules (`_acl_predicates`) are placed directly inside the SQL `WHERE` clause before the `LIMIT` step. This checks that each document is indexed, the chunk is not quarantined, and the collection is either owned by the user or marked `shared_read` / `curated_public` (along with any requested collection IDs and category filter). That way, unauthorized documents are excluded by the database itself instead of being fetched and filtered later in Python.

To keep these queries fast, the database models in `backend/app/models/knowledge.py` define:
- An **HNSW index** (`ix_embeddings_hnsw_cosine`, with `m=16`, `ef_construction=64`, and `vector_cosine_ops`) on the `embeddings.embedding` vector column.
- A **GIN index** (`ix_chunks_search_vector`) on the computed `document_chunks.search_vector` `TSVECTOR` column.
- A composite index (`ix_chunks_acl_filter`) to support ACL filtering.

I selected this because it goes beyond basic CRUD queries by combining joins, vector search, full-text search, ranking, indexes, and database-level access control.
