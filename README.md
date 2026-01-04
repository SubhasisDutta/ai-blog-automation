# AI Blog Automation System

A full-stack application for automated AI-powered blogging to Blogger and Medium.

## Features

- 📝 Queue blog topics for automated generation
- 🤖 Multi-AI research: Claude, Gemini, GPT-4, Grok
- 🔍 Compare and select best AI-generated content
- ✏️ Edit selected content before publishing
- 📅 Schedule automated daily publications
- 🎯 Publish to Blogger and Medium
- 📊 Track all articles, URLs, and publication status
- 🖥️ Unified web UI for management

## Tech Stack

- **Backend**: Python 3.11+, FastAPI
- **Frontend**: React + Vite
- **Database**: SQLite
- **AI APIs**: Anthropic, Google Gemini, OpenAI, xAI
- **Publishing**: Blogger API v3, Medium API

## Project Structure

```
ai-blog-automation/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI application
│   │   ├── database.py             # Database models and connection
│   │   ├── schemas.py              # Pydantic schemas
│   │   ├── ai_services.py          # AI API integrations
│   │   ├── publisher.py            # Blogger/Medium publishing
│   │   └── scheduler.py            # Background job scheduler
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── api/
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Setup Instructions

### 1. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Environment Variables

Copy `.env.example` to `.env` and fill in your API keys:

```bash
cp .env.example .env
```

Required API keys:
- **ANTHROPIC_API_KEY**: Get from https://console.anthropic.com/
- **GOOGLE_API_KEY**: Get from https://aistudio.google.com/
- **OPENAI_API_KEY**: Get from https://platform.openai.com/
- **XAI_API_KEY**: Get from https://console.x.ai/
- **BLOGGER_API_KEY**: Get from Google Cloud Console
- **MEDIUM_TOKEN**: Get from Medium settings

### 3. Database Initialization

```bash
cd backend
python -c "from app.database import init_db; init_db()"
```

### 4. Frontend Setup

```bash
cd frontend
npm install
```

### 5. Run the Application

**Terminal 1 - Backend:**
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Access the app at: http://localhost:5173

## API Documentation

Once the backend is running, view interactive API docs at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Usage Workflow

1. **Add Topics**: Queue blog topics you want to write about
2. **Generate Content**: Trigger AI generation for queued topics
3. **Review & Select**: Compare AI responses and select the best one
4. **Edit**: Make any final edits to the selected content
5. **Schedule**: Set publication date/time for Blogger and Medium
6. **Publish**: Manual or automated publishing to both platforms
7. **Track**: Monitor all published articles and their URLs

## Database Schema

### Topics Table
- id, title, description, status, created_at, scheduled_date

### AI Responses Table
- id, topic_id, ai_provider, content, research_data, generated_at, rating

### Selected Articles Table
- id, topic_id, selected_response_id, edited_content, status, selected_at

### Publications Table
- id, article_id, platform (blogger/medium), url, published_at, status

## Scheduler Configuration

The background scheduler runs daily at 9 AM (configurable):
- Generates content for queued topics
- Publishes scheduled articles
- Sends notifications for failed tasks

## Development

### Backend Testing
```bash
pytest backend/tests/
```

### Frontend Testing
```bash
npm test
```

## License

MIT

## Support

For issues or questions, please open a GitHub issue.
