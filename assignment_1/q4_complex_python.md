# Question 4 – Most Complex Python Code

**Project:** CyberSec RAG (`Cyberag`)

**Source file:** https://github.com/meh-akshaya/Cyberag/blob/main/backend/app/rag/pipeline.py

I picked the RAG pipeline (`backend/app/rag/pipeline.py`) from my CyberSec RAG project as my most complex Python code.

This file coordinates the main flow when a user asks a question. First, it checks that the conversation belongs to the logged-in user (`get_owned_conversation`). Then it cleans the query, retrieves and reranks relevant chunks from the user's authorized documents, loads recent conversation history, builds the prompt, and calls the LLM to generate an answer.

It also runs several security checks in the same flow:
- **Prompt injection detection** (`assess_text_for_injection`) on both the user's query and the retrieved document chunks. High-risk queries are blocked before retrieval, and suspicious queries or chunks are logged as `SecurityEvent` records.
- **Sensitive data redaction** (`redact_secrets` and `split_safe_stream_prefix`) so secret patterns are redacted from stored queries, conversation history, streamed tokens, and final answers.
- **Citation verification** (`verify_and_extract_citations`) to extract valid citations and remove invalid references from the generated response.

The pipeline supports both normal responses (`run_turn`) and Server-Sent Events streaming responses (`stream_turn`), with error handling and session rollback if streaming fails. It also saves retrieval stats (`RetrievalLog`) and latency for each turn.

I selected this file because it connects most of the core parts of the project in one place: Python control flow, database access, retrieval and reranking, streaming, and security checks.
