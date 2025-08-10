# VBC Document Processor

A document processing and analysis system for value-based contracts (VBCs) that helps pharmaceutical companies and payers interact more efficiently with contracts.

## Features

- **Document Processing Pipeline**: Process PDF documents and extract key information
- **Intelligent Classification**: Automatically classify documents (contracts, reports, invoices)
- **Custom ChatBot Interface**: Query processed documents with semantic search
- **Context-Aware Responses**: Handle follow-up questions with contextual understanding
- **Real-time Processing**: Track document processing status

## Tech Stack

- **Backend**: Python, FastAPI, LangChain, PostgreSQL (with vector storage)
- **Frontend**: React, Tailwind CSS
- **AI**: OpenAI API for document processing and chat
- **Infrastructure**: Docker, Docker Compose

## Quick Start

1. **Environment Setup**:
   ```bash
   cp .env.example .env
   # Add your OpenAI API key to .env
   ```

2. **Run with Docker**:
   ```bash
   docker-compose up --build
   ```

3. **Access the Application**:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## Project Structure

```
vbc-document-processor/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Configuration
│   │   ├── models/         # Database models
│   │   ├── schemas/        # Pydantic schemas
│   │   └── services/       # Business logic
│   └── requirements.txt
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── services/       # API services
│   │   └── tests/          # Frontend tests
│   └── package.json
├── docker-compose.yml
└── README.md
```

## API Endpoints

- `POST /api/documents/upload` - Upload and process documents
- `GET /api/documents/` - List processed documents
- `POST /api/chat/` - Chat with documents
- `GET /api/documents/{id}/status` - Get processing status

## Environment Variables

- `OPENAI_API_KEY` - Your OpenAI API key
- `DATABASE_URL` - PostgreSQL connection string
- `CHROMA_PERSIST_DIRECTORY` - ChromaDB storage path

## Development

1. **Backend Development**:
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```

2. **Frontend Development**:
   ```bash
   cd frontend
   npm install
   npm start
   ```

3. **Run Tests**:
   ```bash
   cd frontend
   npm test
   ```
