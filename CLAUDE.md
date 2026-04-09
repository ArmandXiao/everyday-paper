# CLAUDE.md

This file provides guidance to Claude Code when working with the everyday-paper project.

## Project Overview

This is an **automated paper research assistant system** that searches arXiv for the latest papers daily at 10 AM Beijing time and provides AI-powered summaries, Chinese translations, personal collections, and weekly reports.

**Stack:** Python 3.11+, FastAPI, PostgreSQL, Vue 3, TypeScript, Naive UI, Docker, Claude CLI, arXiv API

**Architecture:** Microservices with FastAPI backend, Vue 3 SPA frontend, PostgreSQL database, APScheduler for task scheduling, and containerized deployment.

## Critical Rules

### Python/FastAPI Backend Conventions

- Type hints on all function signatures — use `from __future__ import annotations`
- Use `logging.getLogger(__name__)` instead of `print()`
- f-strings for string formatting, never `%` or `.format()`
- Use `pathlib.Path` for file operations
- Async/await for all I/O operations
- Pydantic models for request/response validation
- SQLAlchemy ORM for database operations

### Database

- All queries use SQLAlchemy ORM — raw SQL only when absolutely necessary
- Use `select()` and `relationship()` to prevent N+1 queries
- All models must have `created_at` and `updated_at` auto-fields
- Database migrations with Alembic — never bypass with `--fake`
- JSONB fields for flexible data storage (keywords, authors, categories)

### AI Integration

- **Claude CLI** for keyword generation and paper summarization (NOT Claude API)
- Use subprocess.run() to execute claude commands
- Cost optimization: batch processing, caching, model selection
- Error handling with retries and fallback strategies
- Rate limiting to respect CLI execution limits

### Frontend (Vue 3 + TypeScript)

- Composition API with `<script setup>` syntax
- TypeScript strict mode enabled
- Pinia for state management
- Naive UI components with consistent theming
- Responsive design for mobile and desktop

### Authentication & Authorization

- JWT tokens for stateless authentication
- Role-based access control (admin, user)
- Secure password hashing with bcrypt
- Session management with Redis (optional)

### Scheduling & Tasks

- APScheduler for background tasks
- Beijing timezone (Asia/Shanghai) for scheduling
- Task logging and error handling
- Graceful shutdown and restart handling

## File Structure

```
backend/
  app/
    main.py              # FastAPI application entry
    config.py           # Configuration management
    database.py         # Database connection and session
    models/             # SQLAlchemy models
    schemas/            # Pydantic request/response models
    api/                # API route handlers
    services/           # Business logic layer
    tasks/              # Background tasks and scheduling
    utils/              # Utility functions
    claude/             # Claude CLI integration
  tests/                # Test suite
  requirements.txt      # Python dependencies
  Dockerfile           # Container configuration

frontend/
  src/
    components/         # Reusable Vue components
    views/              # Page components
    stores/             # Pinia stores
    api/                # API client functions
    router/             # Vue Router configuration
    utils/              # Utility functions
  package.json         # Node.js dependencies
  vite.config.ts       # Vite configuration
```

## Key Patterns

### Claude CLI Service Pattern
```python
# Use subprocess to call Claude CLI instead of API
import subprocess
import json
from pathlib import Path

class ClaudeCliService:
    async def generate_keywords(self, topic: str) -> List[str]:
        prompt = f"Generate 5-7 academic keywords for topic: {topic}"
        result = subprocess.run(
            ["claude", "--prompt", prompt],
            capture_output=True,
            text=True,
            check=True
        )
        return self.parse_keywords(result.stdout)
```

### Service Layer Pattern
```python
# Business logic in services, thin controllers
class PaperService:
    async def fetch_papers_for_topic(self, topic_id: int) -> List[Paper]:
        keywords = await self.claude_service.get_keywords(topic_id)
        papers = await self.arxiv_service.search(keywords)
        return await self.process_papers(papers)
```

### Repository Pattern
```python
# Data access abstraction
class PaperRepository:
    async def create(self, paper_data: PaperCreate) -> Paper:
        db_paper = Paper(**paper_data.dict())
        self.db.add(db_paper)
        await self.db.commit()
        return db_paper
```

### Error Handling
```python
# Structured exception handling
try:
    papers = await arxiv_service.search(keywords)
except ArxivAPIError as e:
    logger.error(f"arXiv API error: {e}")
    raise HTTPException(status_code=502, detail="External service unavailable")
except Exception as e:
    logger.exception("Unexpected error in paper search")
    raise HTTPException(status_code=500, detail="Internal server error")
```

## Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/everyday_paper

# Claude CLI Configuration
CLAUDE_CLI_COMMAND=claude
CLAUDE_CLI_TIMEOUT=30

# Authentication
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

# Task Scheduling
PAPER_FETCH_HOUR=10          # Beijing time
WEEKLY_REPORT_DAY=6          # Sunday

# External APIs
ARXIV_DELAY_SECONDS=3
ARXIV_MAX_RESULTS=200

# Optional
REDIS_URL=redis://localhost:6379
SMTP_HOST=smtp.example.com
```

## Testing Strategy

```bash
# Backend tests
cd backend
pytest --cov=app --cov-report=term-missing

# Frontend tests
cd frontend
npm test

# Integration tests
docker-compose -f docker-compose.test.yml up --abort-on-container-exit

# Claude CLI integration tests
cd backend
python -m pytest tests/test_claude_cli.py
```

## Development Workflow

### Adding New Features
1. Create feature branch from `main`
2. Update database models if needed (Alembic migration)
3. Implement service layer business logic
4. Add API endpoints with proper validation
5. Write comprehensive tests
6. Update frontend components if needed
7. Test integration end-to-end

### Database Changes
```bash
# Create migration
alembic revision --autogenerate -m "Add new table"

# Review generated migration file
# Apply migration
alembic upgrade head
```

### Claude Code Commands

Use these commands for development workflow:

```bash
# Planning and development
/plan "Add new feature for paper recommendations"

# Test-driven development
/tdd                    # pytest + asyncio testing

# Code review and quality
/python-review          # Python-specific code review
/security-scan          # Security vulnerability check
/code-review            # General quality review

# Frontend development
/frontend-review        # Vue 3 + TypeScript review

# Verification
/verify                 # Full build, test, lint pipeline
```

## Deployment

### Development
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f backend frontend
```

### Production
```bash
# Build and deploy
docker-compose -f docker-compose.prod.yml up -d

# Health checks
curl http://localhost/health
curl http://localhost/api/v1/health
```

## Performance Considerations

- Database connection pooling with SQLAlchemy
- Redis caching for frequently accessed data
- Async/await for concurrent API calls
- Pagination for large result sets
- CDN for static assets in production
- Background task queuing for heavy operations
- Claude CLI command batching and caching

## Security Checklist

- [ ] Environment variables for all secrets
- [ ] SQL injection prevention with ORM
- [ ] XSS protection with input validation
- [ ] CORS configuration for production
- [ ] Rate limiting on API endpoints
- [ ] Secure headers with FastAPI middleware
- [ ] Database backups and encryption
- [ ] Claude CLI command sanitization