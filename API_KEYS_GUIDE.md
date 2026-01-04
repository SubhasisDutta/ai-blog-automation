# API Keys Setup Guide

This guide will help you obtain all the necessary API keys for the AI Blog Automation System.

## 1. Anthropic API (Claude)

1. Visit [https://console.anthropic.com/](https://console.anthropic.com/)
2. Sign in or create an account
3. Navigate to API Keys section
4. Click "Create Key"
5. Copy the API key and add to `.env`:
   ```
   ANTHROPIC_API_KEY=sk-ant-xxxxx
   ```

## 2. Google Gemini API

1. Visit [https://aistudio.google.com/](https://aistudio.google.com/)
2. Sign in with your Google account
3. Click "Get API Key"
4. Create a new API key
5. Copy and add to `.env`:
   ```
   GOOGLE_API_KEY=AIzaSyxxxxx
   ```

## 3. OpenAI API (GPT-4)

1. Visit [https://platform.openai.com/](https://platform.openai.com/)
2. Sign in or create an account
3. Go to API Keys section
4. Click "Create new secret key"
5. Copy and add to `.env`:
   ```
   OPENAI_API_KEY=sk-xxxxx
   ```

## 4. xAI API (Grok)

1. Visit [https://console.x.ai/](https://console.x.ai/)
2. Sign in or create an account
3. Navigate to API section
4. Generate a new API key
5. Copy and add to `.env`:
   ```
   XAI_API_KEY=xai-xxxxx
   ```

## 5. Blogger API

### Setup Steps:

1. **Create a Blogger Blog:**
   - Go to [https://www.blogger.com/](https://www.blogger.com/)
   - Create a new blog or use an existing one
   - Note your Blog ID (found in the blog URL or settings)

2. **Enable Blogger API in Google Cloud:**
   - Go to [https://console.cloud.google.com/](https://console.cloud.google.com/)
   - Create a new project or select existing
   - Navigate to "APIs & Services" > "Library"
   - Search for "Blogger API v3"
   - Click "Enable"

3. **Create API Key:**
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "API Key"
   - Copy the API key
   - Optionally restrict the key to Blogger API only

4. **Get your Blog ID:**
   - Visit your blog
   - The URL will be: `https://YOURNAME.blogspot.com/`
   - Or go to Settings and find the Blog ID

5. **Add to `.env`:**
   ```
   BLOGGER_API_KEY=AIzaSyxxxxx
   BLOGGER_BLOG_ID=1234567890123456789
   ```

## 6. Medium API

1. **Get Integration Token:**
   - Go to [https://medium.com/me/settings](https://medium.com/me/settings)
   - Scroll to "Integration tokens"
   - Enter a description (e.g., "AI Blog Automation")
   - Click "Get integration token"
   - Copy the token

2. **Add to `.env`:**
   ```
   MEDIUM_TOKEN=xxxxxxxxxxxxxxxxx
   ```

Note: The `MEDIUM_AUTHOR_ID` will be automatically detected by the system.

## Complete `.env` Example

```env
# Database
DATABASE_URL=sqlite:///./blog_automation.db

# AI API Keys
ANTHROPIC_API_KEY=sk-ant-api03-xxxxx
GOOGLE_API_KEY=AIzaSyxxxxx
OPENAI_API_KEY=sk-xxxxx
XAI_API_KEY=xai-xxxxx

# Blogger API Configuration
BLOGGER_API_KEY=AIzaSyxxxxx
BLOGGER_BLOG_ID=1234567890123456789

# Medium API Configuration
MEDIUM_TOKEN=xxxxxxxxxxxxxxxxx

# Application Settings
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

## Costs & Free Tiers

- **Anthropic (Claude)**: Pay-as-you-go, ~$3-15 per 1M tokens
- **Google Gemini**: Free tier available, generous limits
- **OpenAI (GPT-4)**: Pay-as-you-go, ~$10-30 per 1M tokens
- **xAI (Grok)**: Check current pricing at console.x.ai
- **Blogger API**: Free
- **Medium API**: Free

## Security Best Practices

1. Never commit `.env` file to version control
2. Keep API keys secure and rotate them periodically
3. Set API rate limits and budgets where available
4. Monitor API usage regularly
5. Use environment-specific API keys (dev vs production)

## Troubleshooting

### Blogger API Issues
- Ensure Blogger API v3 is enabled in Google Cloud Console
- Verify Blog ID is correct (numeric value)
- Check API key restrictions allow Blogger API

### Medium API Issues
- Token must be from Medium Settings > Integration tokens
- Ensure your Medium account is in good standing
- Medium limits: Max 5 tags per post

### AI API Issues
- Check API key format is correct
- Verify account has sufficient credits/quota
- Review API rate limits and adjust accordingly

For more help, see the main README.md or check the API provider's documentation.
