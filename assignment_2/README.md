# Assignment 2

## Q1. Rate yourself in LLM, Deep Learning, AI and ML

*(A = can code independently; B = can code under supervision; C = have little or no understanding)*

- **AI (Artificial Intelligence):** B
- **Machine Learning (ML):** C
- **Deep Learning:** C
- **Large Language Models (LLM):** B

## Q2. Explain the key architectural components required to create an LLM-based chatbot

An LLM-based chatbot is made up of different components that work together to understand user questions and generate responses.

- **Frontend:** The frontend is the interface where users type their questions and see the chatbot's replies.
- **Backend/API:** The backend or API receives user messages, handles the application logic, and connects the frontend with the LLM.
- **LLM:** The LLM (Large Language Model) processes the input and generates a response based on what it has learned during training and the context provided.
- **Prompt Management:** Prompt management prepares the instructions and user messages before sending them to the LLM.
- **Database:** The database stores user information and conversation history so that previous interactions can be accessed when needed.
- **RAG:** RAG (Retrieval-Augmented Generation) retrieves relevant information from external documents or a knowledge base and provides it to the LLM as additional context to generate more relevant answers.
- **Security and Guardrails:** Security and guardrails check inputs and outputs, help protect sensitive information, and prevent unauthorized access.
- **Tool Integration:** Tool integration allows the chatbot to interact with external APIs, databases, and other tools when additional tasks are required.

### Working Flow

The user sends a message through the frontend. The backend receives the request, prepares the prompt with the relevant context, and sends it to the LLM. The LLM generates a response, which is checked against the application's safety rules. Finally, the response is sent back to the user through the frontend.

## Q3. Vector Databases

A vector database is a kind of database that stores representations of data known as embeddings. These embeddings are made by embedding models and let the system locate information by similarity of meaning instead of just matching exact words.

For example, two questions like *"How does SQL injection work?"* and *"What is an SQL injection attack?"* have different wording but a similar meaning. A vector database can detect that similarity and bring back the right information.

### Hypothetical Problem

Suppose we are creating a cybersecurity knowledge helper where many users can upload documents and ask questions about cybersecurity.

For this use case, I would pick **PostgreSQL with pgvector**.

### Reasons for Choosing It

1. It can store vectors and find similar items using embeddings.
2. It also handles SQL queries, so you can manage structured data and document details.
3. It can mix similarity search with filters like user ID and document permissions.
4. It removes the need for separate databases for structured data and vector search.
5. It works well when both meaning-based search and data security are needed.

### Working

1. Documents are split into pieces and turned into embeddings.
2. These embeddings are saved in PostgreSQL with `pgvector`.
3. When a user asks a question, the question is turned into an embedding.
4. The database looks for the best matching document pieces.
5. Those pieces are sent to the LLM as background information to produce an answer.

So, PostgreSQL with `pgvector` is a good choice for this project because it offers meaning-based search, normal queries, and access-control filtering all in one database.
