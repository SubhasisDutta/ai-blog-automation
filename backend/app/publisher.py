"""
Publishing service for Blogger and Medium
"""
import os
import httpx
from typing import Dict, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class PublisherService:
    """Handle publishing to Blogger and Medium"""
    
    def __init__(self):
        self.blogger_api_key = os.getenv("BLOGGER_API_KEY")
        self.blogger_blog_id = os.getenv("BLOGGER_BLOG_ID")
        self.medium_token = os.getenv("MEDIUM_TOKEN")
        self.medium_author_id = os.getenv("MEDIUM_AUTHOR_ID")  # Optional, will auto-detect
    
    async def publish_to_blogger(
        self, 
        title: str, 
        content: str, 
        tags: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Publish article to Blogger
        
        Args:
            title: Article title
            content: Article content (HTML or markdown)
            tags: Comma-separated tags
            
        Returns:
            Dict with url, post_id, status
        """
        try:
            if not self.blogger_api_key or not self.blogger_blog_id:
                raise ValueError("Blogger API credentials not configured")
            
            # Convert markdown to HTML if needed
            html_content = self._markdown_to_html(content)
            
            # Prepare labels (tags)
            labels = []
            if tags:
                labels = [tag.strip() for tag in tags.split(',')]
            
            # Blogger API request
            url = f"https://www.googleapis.com/blogger/v3/blogs/{self.blogger_blog_id}/posts/"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    params={"key": self.blogger_api_key},
                    json={
                        "kind": "blogger#post",
                        "blog": {"id": self.blogger_blog_id},
                        "title": title,
                        "content": html_content,
                        "labels": labels
                    },
                    timeout=60.0
                )
                
                response.raise_for_status()
                result = response.json()
                
                return {
                    "url": result.get("url"),
                    "post_id": result.get("id"),
                    "status": "published",
                    "published_at": datetime.utcnow().isoformat()
                }
                
        except httpx.HTTPStatusError as e:
            logger.error(f"Blogger API error: {e.response.status_code} - {e.response.text}")
            raise Exception(f"Blogger publishing failed: {e.response.text}")
        except Exception as e:
            logger.error(f"Blogger publishing error: {str(e)}")
            raise Exception(f"Blogger error: {str(e)}")
    
    async def publish_to_medium(
        self, 
        title: str, 
        content: str, 
        tags: Optional[str] = None,
        publish_status: str = "public"
    ) -> Dict[str, str]:
        """
        Publish article to Medium
        
        Args:
            title: Article title
            content: Article content (markdown or HTML)
            tags: Comma-separated tags (max 5 for Medium)
            publish_status: 'public', 'draft', or 'unlisted'
            
        Returns:
            Dict with url, post_id, status
        """
        try:
            if not self.medium_token:
                raise ValueError("Medium API token not configured")
            
            # Get author ID if not set
            if not self.medium_author_id:
                self.medium_author_id = await self._get_medium_user_id()
            
            # Prepare tags (Medium accepts max 5)
            tag_list = []
            if tags:
                tag_list = [tag.strip() for tag in tags.split(',')][:5]
            
            # Medium API request
            url = f"https://api.medium.com/v1/users/{self.medium_author_id}/posts"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    headers={
                        "Authorization": f"Bearer {self.medium_token}",
                        "Content-Type": "application/json",
                        "Accept": "application/json"
                    },
                    json={
                        "title": title,
                        "contentFormat": "markdown",
                        "content": content,
                        "tags": tag_list,
                        "publishStatus": publish_status,
                        "canonicalUrl": ""  # Optional: set if cross-posting
                    },
                    timeout=60.0
                )
                
                response.raise_for_status()
                result = response.json()
                
                data = result.get("data", {})
                return {
                    "url": data.get("url"),
                    "post_id": data.get("id"),
                    "status": "published",
                    "published_at": datetime.utcnow().isoformat()
                }
                
        except httpx.HTTPStatusError as e:
            logger.error(f"Medium API error: {e.response.status_code} - {e.response.text}")
            raise Exception(f"Medium publishing failed: {e.response.text}")
        except Exception as e:
            logger.error(f"Medium publishing error: {str(e)}")
            raise Exception(f"Medium error: {str(e)}")
    
    async def _get_medium_user_id(self) -> str:
        """Get Medium user/author ID from API"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    "https://api.medium.com/v1/me",
                    headers={
                        "Authorization": f"Bearer {self.medium_token}",
                        "Accept": "application/json"
                    },
                    timeout=30.0
                )
                
                response.raise_for_status()
                result = response.json()
                user_id = result.get("data", {}).get("id")
                
                if not user_id:
                    raise ValueError("Could not retrieve Medium user ID")
                
                # Save for future use
                os.environ["MEDIUM_AUTHOR_ID"] = user_id
                return user_id
                
        except Exception as e:
            logger.error(f"Error getting Medium user ID: {str(e)}")
            raise
    
    def _markdown_to_html(self, markdown_text: str) -> str:
        """
        Convert markdown to HTML for Blogger
        Basic conversion - you may want to use a library like markdown2 or mistune
        """
        try:
            import markdown
            return markdown.markdown(markdown_text)
        except ImportError:
            # Fallback: basic replacements
            html = markdown_text
            html = html.replace('\n\n', '</p><p>')
            html = html.replace('\n', '<br>')
            
            # Bold
            import re
            html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
            html = re.sub(r'__(.+?)__', r'<strong>\1</strong>', html)
            
            # Italic
            html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
            html = re.sub(r'_(.+?)_', r'<em>\1</em>', html)
            
            # Headers
            html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
            html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
            html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
            
            # Wrap in paragraphs
            html = f'<p>{html}</p>'
            
            return html
    
    async def publish_article(
        self, 
        platform: str, 
        title: str, 
        content: str, 
        tags: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Publish to specified platform
        
        Args:
            platform: 'blogger' or 'medium'
            title: Article title
            content: Article content
            tags: Comma-separated tags
            
        Returns:
            Dict with publication details
        """
        if platform.lower() == "blogger":
            return await self.publish_to_blogger(title, content, tags)
        elif platform.lower() == "medium":
            return await self.publish_to_medium(title, content, tags)
        else:
            raise ValueError(f"Unknown platform: {platform}")


# Singleton instance
publisher_service = PublisherService()
