# Assignment 3 – Project I Am Proud Of

**Project:** CyberSec RAG

**GitHub:** https://github.com/meh-akshaya/Cyberag

CyberSec RAG is a security-focused RAG application that helps users find answers to cybersecurity questions using information from uploaded documents.

## Why Was It Challenging?

1. One of the main challenges was making sure users could only access their own documents and information they were permitted to see. I handled this by adding access-control checks directly into the database retrieval process.

2. Another challenge was dealing with prompt injection. Since users can upload documents, I had to consider that those documents might contain malicious instructions. I added checks to detect suspicious content, quarantine risky documents, and keep retrieved content separate from the chatbot's main instructions.

3. Protecting sensitive information was also important. I added DLP checks to redact sensitive data from inputs, outputs, and logs. Handling streamed responses was particularly challenging because sensitive information could appear across multiple tokens, so I added a buffering mechanism before sending the response.

Working on this project made me realise that building an LLM application is not just about getting accurate answers. A big part of the work is thinking about how someone could misuse it and putting protections in place to reduce those risks.
