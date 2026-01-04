# AI Blog Automation System - Usage Guide

## Table of Contents
1. [Quick Start](#quick-start)
2. [Workflow](#workflow)
3. [Features](#features)
4. [Troubleshooting](#troubleshooting)
5. [Advanced Configuration](#advanced-configuration)

## Quick Start

### Option 1: Using Start Script (Recommended)

**Linux/Mac:**
```bash
./start.sh
```

**Windows:**
```bash
start.bat
```

### Option 2: Manual Start

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate.bat
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Access the app at: **http://localhost:5173**

## Workflow

### 1. Add Topics to Queue
- Navigate to "Topics Queue" page
- Click "Add New Topic"
- Fill in:
  - **Title**: Your blog post topic (required)
  - **Description**: Additional context for AI
  - **Keywords**: SEO keywords (comma-separated)
  - **Scheduled Date**: When to publish (optional)
- Click "Add Topic"

### 2. Generate Content
- In Topics Queue, click "Generate" on any queued topic
- The system will:
  - Send the topic to all 4 AI providers (Claude, Gemini, GPT-4, Grok)
  - Generate unique content from each AI
  - Store all responses for comparison
- Generation takes 2-5 minutes

### 3. Compare AI Responses
- Navigate to "Compare AI" page
- Select the topic to review
- View responses from all AI providers side-by-side
- Features:
  - See word count for each response
  - Read research summaries
  - Rate responses (1-5 stars)
  - Compare quality and style
- Click "Select This Article" on your favorite

### 4. Edit Articles
- Navigate to "Articles" page
- Select the article to edit
- Click "Edit" to modify:
  - Title
  - Content (Markdown format)
  - Tags
- Save changes
- Preview before publishing

### 5. Publish
Two publishing options:

**Option A: Publish Now**
- In Articles page, click "Publish" under Blogger or Medium
- Article publishes immediately
- URL appears once published

**Option B: Schedule Publishing**
- Set a future date/time
- System auto-publishes at scheduled time
- Requires `auto_publish_enabled=true` in config

## Features

### Dashboard
- Overview statistics
- Quick navigation
- System status
- Performance metrics

### Topics Queue
- Add unlimited topics
- Batch operations
- Status tracking
- Schedule management

### AI Comparison
- Side-by-side comparison
- 4 AI providers simultaneously
- Rating system
- Content preview

### Article Editor
- Markdown support
- Real-time preview
- Inline editing
- Publication status

### Publications
- Track all published posts
- Platform filtering
- URL access
- Analytics ready

## Configuration

### Daily Automation

The system can automatically:
1. Generate content for queued topics (9:00 AM daily)
2. Publish scheduled articles (9:30 AM daily)

**Enable automation:**
1. Update system config in database:
```sql
UPDATE system_config 
SET value='true' 
WHERE key='auto_publish_enabled';
```

2. Configure post time:
```sql
UPDATE system_config 
SET value='09:00' 
WHERE key='daily_post_time';
```

### AI Provider Selection

**Use specific AI providers:**
```python
# In backend/app/ai_services.py
# Modify default_ai_providers in database or API calls
```

**Customize prompt:**
Edit `_create_research_prompt()` in `backend/app/ai_services.py`

### Publishing Options

**Blogger Settings:**
- HTML auto-conversion from Markdown
- Tags/labels support
- Auto-permalinks

**Medium Settings:**
- Markdown native support
- Max 5 tags
- Draft/Public/Unlisted options

## Troubleshooting

### Backend Issues

**Database locked:**
```bash
# Stop all instances, then:
rm blog_automation.db
python -c "from app.database import init_db; init_db()"
```

**AI API errors:**
- Check API keys in `.env`
- Verify account credits/quotas
- Review rate limits

**Publishing fails:**
- Verify API credentials
- Check blog/account permissions
- Review error messages in logs

### Frontend Issues

**Can't connect to backend:**
- Ensure backend is running on port 8000
- Check CORS settings
- Verify proxy configuration in `vite.config.js`

**UI not loading:**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

## Advanced Configuration

### Custom AI Prompts

Edit `backend/app/ai_services.py`:
```python
def _create_research_prompt(self, title, description, keywords):
    # Customize your prompt here
    prompt = f"""
    Your custom instructions...
    Topic: {title}
    """
    return prompt
```

### Batch Operations

**Generate content for multiple topics:**
```python
POST /api/generate/batch
{
  "topic_ids": [1, 2, 3],
  "providers": ["claude", "gemini"]
}
```

**Publish multiple articles:**
```python
POST /api/publish/batch
{
  "article_ids": [1, 2],
  "platforms": ["blogger", "medium"]
}
```

### Database Backup

**Automatic backup script:**
```bash
# Create backup.sh
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
cp blog_automation.db "backups/blog_automation_$DATE.db"
```

### API Rate Limits

Monitor usage:
- Check AI provider dashboards
- Set budget alerts
- Implement custom rate limiting

### Export Data

**Export all articles:**
```python
GET /api/articles
# Save response to JSON file
```

**Export publications:**
```python
GET /api/publications
# Save response to JSON file
```

## Tips & Best Practices

1. **Content Quality:**
   - Provide detailed topic descriptions
   - Include relevant keywords
   - Review and edit AI content

2. **SEO Optimization:**
   - Use keyword-rich titles
   - Add meta tags
   - Include internal/external links

3. **Scheduling:**
   - Space out publications
   - Post during peak traffic times
   - Maintain consistent schedule

4. **Backup:**
   - Regular database backups
   - Export important content
   - Version control for customizations

5. **Monitoring:**
   - Track publication success rate
   - Monitor API usage
   - Review error logs

## Support

For issues or questions:
1. Check this guide
2. Review API_KEYS_GUIDE.md
3. Check the README.md
4. Review error logs
5. Open an issue on GitHub

## Updates

To update the application:

```bash
# Backend
cd backend
source venv/bin/activate
pip install -r requirements.txt --upgrade

# Frontend
cd frontend
npm update
```

## License

MIT License - See LICENSE file for details
