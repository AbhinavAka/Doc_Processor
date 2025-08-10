# VBC Document Processor API Documentation

## Overview

The VBC Document Processor API provides endpoints for document processing, classification, and AI-powered chat functionality for value-based contracts.

**Base URL**: `http://localhost:8000`
**API Version**: `v1`
**API Prefix**: `/api`

## Authentication

Currently, the API does not require authentication. This can be added in future versions.

## Document Endpoints

### Upload Document
**POST** `/api/documents/upload`

Upload and process a document (PDF, DOCX, TXT).

**Request:**
- Content-Type: `multipart/form-data`
- Body: Form data with `file` field

**Response:**
```json
{
  "id": 1,
  "filename": "unique-filename.pdf",
  "original_filename": "contract.pdf",
  "file_size": 1024000,
  "mime_type": "application/pdf",
  "document_type": "contract",
  "classification_confidence": "high",
  "status": "pending",
  "created_at": "2024-01-01T00:00:00Z"
}
```

### List Documents
**GET** `/api/documents/`

Get a list of all uploaded documents.

**Query Parameters:**
- `skip` (int): Number of documents to skip (default: 0)
- `limit` (int): Maximum number of documents to return (default: 100)
- `status` (string): Filter by processing status

**Response:**
```json
{
  "documents": [...],
  "total": 10,
  "page": 1,
  "size": 100
}
```

### Get Document
**GET** `/api/documents/{document_id}`

Get details of a specific document.

**Response:**
```json
{
  "id": 1,
  "filename": "unique-filename.pdf",
  "original_filename": "contract.pdf",
  "document_type": "contract",
  "status": "completed",
  "extracted_text": "Document content...",
  "structured_data": {
    "parties": ["Company A", "Company B"],
    "effective_date": "2024-01-01",
    "value": "$1,000,000"
  }
}
```

### Get Document Status
**GET** `/api/documents/{document_id}/status`

Get the processing status of a document.

**Response:**
```json
{
  "id": 1,
  "status": "completed",
  "processing_error": null,
  "created_at": "2024-01-01T00:00:00Z",
  "processed_at": "2024-01-01T00:01:00Z"
}
```

### Delete Document
**DELETE** `/api/documents/{document_id}`

Delete a document and its associated data.

**Response:**
```json
{
  "message": "Document deleted successfully"
}
```

### Search Documents
**POST** `/api/documents/search`

Search documents using semantic similarity.

**Query Parameters:**
- `query` (string): Search query
- `limit` (int): Maximum number of results (default: 10)

**Response:**
```json
{
  "results": [
    {
      "content": "Document chunk content...",
      "metadata": {
        "filename": "contract.pdf",
        "document_type": "contract",
        "document_id": 1
      },
      "relevance_score": 0.95
    }
  ],
  "query": "contract terms",
  "total_results": 5
}
```

## Chat Endpoints

### Send Chat Message
**POST** `/api/chat/`

Send a message to the AI chat system.

**Request Body:**
```json
{
  "message": "What are the key terms in the contract?",
  "session_id": "optional-session-id"
}
```

**Response:**
```json
{
  "message": "Based on the contract, the key terms include...",
  "session_id": "generated-session-id",
  "context_documents": ["1", "2"],
  "sources": [
    {
      "document_id": 1,
      "filename": "contract.pdf",
      "document_type": "contract",
      "relevance_score": 0.95
    }
  ]
}
```

### List Chat Sessions
**GET** `/api/chat/sessions`

Get a list of chat sessions.

**Query Parameters:**
- `skip` (int): Number of sessions to skip (default: 0)
- `limit` (int): Maximum number of sessions to return (default: 50)

**Response:**
```json
[
  {
    "id": 1,
    "session_id": "session-uuid",
    "title": "Contract Analysis",
    "created_at": "2024-01-01T00:00:00Z",
    "messages": [...]
  }
]
```

### Get Chat Session
**GET** `/api/chat/sessions/{session_id}`

Get a specific chat session with all messages.

**Response:**
```json
{
  "id": 1,
  "session_id": "session-uuid",
  "title": "Contract Analysis",
  "created_at": "2024-01-01T00:00:00Z",
  "messages": [
    {
      "id": 1,
      "message_type": "user",
      "content": "What is this contract about?",
      "created_at": "2024-01-01T00:00:00Z"
    },
    {
      "id": 2,
      "message_type": "assistant",
      "content": "This contract is about...",
      "context_documents": "[\"1\"]",
      "created_at": "2024-01-01T00:00:01Z"
    }
  ]
}
```

### Delete Chat Session
**DELETE** `/api/chat/sessions/{session_id}`

Delete a chat session and all its messages.

**Response:**
```json
{
  "message": "Chat session deleted successfully"
}
```

## Status Codes

- `200` - Success
- `201` - Created
- `400` - Bad Request
- `404` - Not Found
- `422` - Validation Error
- `500` - Internal Server Error

## Error Response Format

```json
{
  "detail": "Error message description"
}
```

## Document Types

The system automatically classifies documents into these types:
- `contract` - Legal agreements, contracts, terms of service
- `report` - Reports, analysis, studies, research documents
- `invoice` - Bills, invoices, payment documents
- `other` - Any other type of document

## Processing Status

Documents go through these processing stages:
- `pending` - Document uploaded, waiting for processing
- `processing` - Document is being processed
- `completed` - Processing completed successfully
- `failed` - Processing failed (check `processing_error` field)

## Rate Limits

Currently, no rate limits are enforced. This may be added in future versions.

## Interactive API Documentation

Visit `http://localhost:8000/docs` for interactive Swagger documentation.
Visit `http://localhost:8000/redoc` for ReDoc documentation.
