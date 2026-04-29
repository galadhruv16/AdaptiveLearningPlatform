# API Contracts (Initial)

## Health

- `GET /health`

Response:

```json
{
  "status": "ok",
  "service": "adaptive-learning-api"
}
```

## Auth

- `POST /v1/auth/register`
- `POST /v1/auth/login`
- `POST /v1/auth/admin/login`
- `GET /v1/auth/me`

Register request:

```json
{
  "name": "Dhruv Gala",
  "email": "dhruv@example.com",
  "password": "password123"
}
```

Login request:

```json
{
  "email": "dhruv@example.com",
  "password": "password123"
}
```

Auth response:

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer"
}
```

## Documents

- `POST /v1/documents/upload`
- `GET /v1/documents`
- `GET /v1/documents/{document_id}`
- `GET /v1/documents/{document_id}/status`

Headers:

- `Authorization: Bearer <jwt>`

Body:

- `multipart/form-data` with `file`

Response:

```json
{
  "document_id": "f89f3410-5f2d-4f6d-945d-c5cfa1f87b80",
  "status": "UPLOADED",
  "uploaded_at": "2026-04-14T10:20:30.000000+00:00"
}
```

Document list response:

```json
{
  "documents": [
    {
      "document_id": "f89f3410-5f2d-4f6d-945d-c5cfa1f87b80",
      "original_filename": "notes.pdf",
      "status": "UPLOADED",
      "created_at": "2026-04-14T10:20:30.000000+00:00"
    }
  ]
}
```

## Generation

- `POST /v1/generation/runs`

Headers:

- `Authorization: Bearer <jwt>`

Request:

```json
{
  "document_id": "f89f3410-5f2d-4f6d-945d-c5cfa1f87b80",
  "question_count": 5,
  "difficulty": "medium",
  "bloom_levels": ["analyze", "evaluate"],
  "question_types": ["analytical", "case-based"]
}
```

Response:

```json
{
  "run_id": "f9d33ff8-ecf3-4ef9-8b22-0f8506c247d2",
  "status": "COMPLETED",
  "created_at": "2026-04-14T10:21:10.000000+00:00"
}
```

Additional generation endpoints:

- `GET /v1/generation/runs/{run_id}`
- `GET /v1/generation/runs/{run_id}/status`

## Questions

- `GET /v1/questions/{run_id}`
- `GET /v1/questions/item/{question_id}`

Question list response:

```json
{
  "run_id": "f9d33ff8-ecf3-4ef9-8b22-0f8506c247d2",
  "questions": [
    {
      "question_id": "d18830b1-8d47-4fe9-9883-d4c5d00e3fd6",
      "question_text": "Based on this source idea ...",
      "question_type": "analytical",
      "bloom_level": "analyze",
      "difficulty_level": "medium",
      "source_summary": "Photosynthesis converts light energy ...",
      "answer_outline": "1) Define context ...",
      "created_at": "2026-04-14T10:21:11.000000+00:00"
    }
  ]
}
```

## History

- `GET /v1/history/runs`

## Admin

- `GET /v1/admin/metrics`
