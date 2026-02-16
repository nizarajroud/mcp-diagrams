User Question
     │
     ▼
┌─────────────────────────────────────────┐
│ 1. Embedding Generation                 │
│    Convert question to vector           │
│    (OpenAI text-embedding-3-small)      │
└─────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────┐
│ 2. Vector Similarity Search             │
│    Query pgvector for similar docs      │
│    (Cosine similarity)                  │
└─────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────┐
│ 3. Filtering                            │
│    Apply fiability threshold            │
│    (default: 0.3)                       │
└─────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────┐
│ 4. Context Retrieval                    │
│    Fetch full knowledge base entries    │
│    with metadata                        │
└─────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────┐
│ 5. Prompt Construction                  │
│    Build context-aware prompt           │
│    with system instructions             │
└─────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────┐
│ 6. LLM Generation                       │
│    Stream response from GPT-4o          │
│    (with Langfuse tracing)              │
└─────────────────────────────────────────┘
     │
     ▼
Streaming Response to User