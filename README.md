
# TreeMap-RAG - Reasoning Tree RAG System

A custom AI-powered document intelligence platform that replaces traditional vector-based RAG (Retrieval-Augmented Generation) with an intelligent **Reasoning Tree Architecture** for superior document understanding and retrieval.

## 🎯 What We've Built

A **production-ready document analysis system** that:

- **📄 Processes Documents** - Supports PDF, DOCX, TXT, and HTML formats
- **🌳 Builds Reasoning Trees** - Creates hierarchical document structures using LLM intelligence
- **🔍 Smart Retrieval** - Navigates reasoning trees to find contextually relevant content
- **💡 Generates Answers** - Produces accurate answers with full citations and audit trails
- **📊 Provides Explainability** - Shows exact reasoning path and document sections used
- **🔐 Full Audit Trail** - Logs all operations with token counts and response times

## ✨ Key Features

### 1. **Intelligent Document Processing**
- Uploads documents in multiple formats
- Extracts text and metadata automatically
- Calculates document statistics (page count, file size)

### 2. **Reasoning Tree Generation**
- Uses LLM to understand document structure
- Creates hierarchical tree nodes with:
  - Section titles and summaries
  - Page ranges
  - Keywords extraction
  - Parent-child relationships
- Enables intelligent navigation instead of keyword matching

### 3. **Advanced Retrieval**
- Navigates reasoning tree instead of vector search
- Understands document hierarchy and logical flow
- Maintains context across sections
- Configurable context size (number of nodes to retrieve)

### 4. **Answer Generation**
- Generates answers using relevant document sections
- Creates citations pointing to exact source locations
- Uses OpenAI GPT-4 Turbo for high-quality responses
- Includes answer confidence scoring

### 5. **Complete Audit Trail**
- Logs tree navigation reasoning
- Records selected nodes
- Tracks LLM token usage
- Measures response time
- Provides full traceability for compliance

### 6. **Database Persistence**
- PostgreSQL for reliable data storage
- Stores documents, reasoning trees, queries, and audit logs
- Supports historical analysis and compliance audits

## 🏗️ Architecture

---
```
┌─────────────────┐
│  User/Client    │
└────────┬────────┘
         │
         ├─ /documents/upload
         ├─ /documents/process/{id}
         ├─ /query/ask
         ├─ /trees/{id}
         └─ /health

┌─────────────────────────────────────┐
│      FastAPI Application            │
├─────────────────────────────────────┤
│  API Routes & Request Handling       │
└────────┬────────────────────────────┘
         │
         ├─────────────────────┐
         │                     │
    ┌────▼──────┐      ┌──────▼──────┐
    │ Document  │      │ Query       │
    │ Processing│      │ Processing  │
    └────┬──────┘      └──────┬──────┘
         │                    │
    ┌────▼──────────────────▼─────┐
    │ Core Services              │
    ├────────────────────────────┤
    │ • TreeBuilder              │
    │ • TreeNavigator            │
    │ • AnswerGenerator          │
    │ • AuditLogger              │
    └────┬──────────────────────┘
         │
    ┌────▼──────────────────────┐
    │ PostgreSQL Database        │
    ├────────────────────────────┤
    │ • Documents                │
    │ • ReasoningTrees           │
    │ • QueryResults             │
    │ • AuditLogs                │
    └────────────────────────────┘
```
---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- PostgreSQL 12+
- OpenAI API Key

### Installation

1. **Create and activate virtual environment**
---
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```
---

2. **Install dependencies**
---
```bash
pip install -r requirements.txt
```
---

3. **Set up environment variables**
---
```bash
cat > .env << EOF
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4-turbo-preview
DATABASE_URL=postgresql://user:password@localhost:5432/pageindex_ai
DEBUG=True
EOF
```
---

4. **Set up PostgreSQL Database**
---
```bash
# Create database
createdb pageindex_ai

# Run migrations (when ready)
alembic upgrade head
```
---

5. **Run the application**
---
```bash
python -m uvicorn pageindex_ai.main:app --reload --host 0.0.0.0 --port 8000
```
---

The API will be available at `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

## 📚 API Endpoints with Examples

### Health Check
---
```bash
GET /health
```
---

### Document Upload
---
```bash
curl -X POST "http://localhost:8000/documents/upload" \
  -F "file=@contract.pdf"
```
---

**Response:**
---
```json
{
  "document_id": "doc_a1b2c3d4e5f6",
  "file_name": "contract.pdf",
  "file_size": 245632,
  "status": "uploaded"
}
```
---

### Process Document (Generate Reasoning Tree)
---
```bash
curl -X POST "http://localhost:8000/documents/process/doc_a1b2c3d4e5f6"
```
---

**Response:**
---
```json
{
  "document_id": "doc_a1b2c3d4e5f6",
  "status": "completed",
  "tree_depth": 4,
  "total_nodes": 23,
  "page_count": 12
}
```
---

### Ask Question with Citations
---
```bash
curl -X POST "http://localhost:8000/query/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "document_id": "doc_a1b2c3d4e5f6",
    "question": "What are the payment terms?",
    "context_size": 5,
    "include_audit_trail": true
  }'
```
---

**Response:**
---
```json
{
  "query_id": "query_xyz789",
  "question": "What are the payment terms?",
  "answer": "According to Section 3.2, payment terms are Net 30 days from invoice date with a 2% early payment discount if paid within 10 days.",
  "citations": [
    {
      "node_id": "3.2",
      "title": "Payment Terms",
      "page_range": "5-6"
    }
  ],
  "retrieved_nodes": [
    {
      "node_id": "3.2",
      "title": "Payment Terms",
      "relevance_score": 0.92
    }
  ],
  "audit_trail": {
    "tree_navigation_reasoning": "Found financial terms section -> Retrieved payment subsection",
    "selected_nodes": ["3.2"],
    "retrieval_confidence": 0.92,
    "llm_tokens_used": 245,
    "response_time_ms": 1250
  }
}
```
---

### Get Reasoning Tree
---
```bash
curl "http://localhost:8000/trees/doc_a1b2c3d4e5f6"
```
---

## 💼 Use Cases & Examples

### 1. **Legal Document Analysis**
---
```bash
Questions to ask:
- "What are the termination conditions?"
- "Who are the responsible parties?"
- "What are the payment terms?"
- "What is the liability cap?"
```
---

### 2. **Financial Report Analysis**
---
```bash
Questions to ask:
- "What is the total revenue for Q3?"
- "Which business segments showed the most growth?"
- "What are the main risk factors?"
- "How much was spent on R&D?"
```
---

### 3. **Technical Documentation**
---
```bash
Questions to ask:
- "How do I set up the API authentication?"
- "What are the rate limits?"
- "What error codes can be returned?"
```
---

### 4. **Policy Documents**
---
```bash
Questions to ask:
- "What is the vacation policy?"
- "How is performance evaluated?"
- "What benefits are included?"
```
---

### 5. **Research Papers**
---
```bash
Questions to ask:
- "What is the main finding?"
- "What methodology was used?"
- "What are the limitations?"
```
---

## 🔧 Configuration (.env)

---
```bash
# API Settings
DEBUG=True

# LLM Settings
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo-preview
LLM_TEMPERATURE=0.3
LLM_MAX_TOKENS=2000

# Document Processing
MAX_UPLOAD_SIZE_MB=100
SUPPORTED_FORMATS=pdf,docx,txt,html

# Database
DATABASE_URL=postgresql://user:pass@localhost/pageindex_ai

# Tree Generation
MIN_TREE_DEPTH=1
MAX_TREE_DEPTH=10
MIN_SECTION_SIZE=100

# Retrieval
DEFAULT_CONTEXT_SIZE=5
RELEVANCE_THRESHOLD=0.5
```
---

## 📊 Database Schema

---
```sql
documents (
  id, document_id, file_name, file_path, 
  file_size, page_count, status, created_at
)

reasoning_trees (
  id, document_id, tree_json, 
  tree_depth, total_nodes, created_at
)

query_results (
  id, query_id, document_id, question, answer,
  response_time_ms, created_at
)

audit_logs (
  id, query_id, stage, tokens_used,
  timestamp, metadata
)
```
---

## 🎓 How It Works

1. **Upload Document** → Extract text and metadata
2. **Generate Tree** → LLM creates hierarchical structure
3. **Process Query** → Tree navigation finds relevant sections
4. **Build Context** → Combine sections for answer generation
5. **Generate Answer** → LLM produces answer with citations
6. **Log Audit Trail** → Record reasoning and token usage

## 🔐 Security Features

- OpenAI API key in environment variables
- PostgreSQL with authentication
- All data stored in database (no local files)
- Complete audit logs for compliance
- Session management support

## 📈 Performance

- **Tree Depth**: Deeper = more accurate but slower
- **Context Size**: More context = better answers but higher tokens
- **Caching**: Results stored in PostgreSQL
- **Batch Processing**: Handle multiple documents

## 🐛 Troubleshooting

**"Document not found"** → Check document_id is correct
**"Tree not generated"** → Run `/documents/process/{id}` first
**"OpenAI API error"** → Verify OPENAI_API_KEY in .env

## 📦 Project Structure

---
```
pageindex_ai/
├── api/routes/          # API endpoints
│   ├── documents.py     # Upload & process
│   ├── query.py         # Question answering
│   ├── health.py        # Health check
│   └── trees.py         # Tree retrieval
├── config/              # Configuration
├── models/              # Data models
├── schemas/             # Request/response schemas
├── services/            # Business logic
│   ├── document_processor/
│   ├── llm/             # OpenAI integration
│   ├── reasoning_tree/  # Tree generation
│   ├── retrieval/       # Navigation
│   ├── answer_generation/
│   └── audit/           # Logging
├── utils/               # Helper functions
└── main.py              # FastAPI app
```
---

## 🎉 What Makes This Different

| Feature | Traditional RAG | TreeMap-RAG |
|---------|-----------------|-------------|
| Retrieval | Vector similarity | Tree navigation |
| Context | Fragment-based | Hierarchical |
| Explainability | Limited | Full audit trail |
| Long Documents | ❌ Poor | ✅ Excellent |
| Structure Awareness | ❌ No | ✅ Yes |
| Compliance Ready | ⚠️ Partial | ✅ Full |

Built with ❤️ using FastAPI, PostgreSQL, and OpenAI GPT-4
