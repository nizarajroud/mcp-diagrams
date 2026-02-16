Admin adds knowledge
     │
     ▼
┌─────────────────────────────────────────┐
│ 1. Store in PostgreSQL                  │
│    KnowledgeBase + Translations         │
└─────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────┐
│ 2. Generate Embeddings                  │
│    Split content into chunks            │
│    Create vectors via OpenAI            │
└─────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────┐
│ 3. Store Vectors                        │
│    Save to KnowledgeVector table        │
│    (pgvector column)                    │
└─────────────────────────────────────────┘
     │
     ▼
Ready for RAG queries