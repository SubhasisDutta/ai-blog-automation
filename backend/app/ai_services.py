"""
AI Services Integration
Handles content generation from Claude, Gemini, GPT-4, and Grok
"""
import os
import anthropic
import google.generativeai as genai
from openai import OpenAI
import httpx
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class AIService:
    """Base AI service configuration"""
    
    def __init__(self):
        # Initialize API clients
        self.anthropic_client = anthropic.Anthropic(
            api_key=os.getenv("ANTHROPIC_API_KEY")
        )
        
        genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
        self.gemini_model = genai.GenerativeModel('gemini-pro')
        
        self.openai_client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        self.xai_api_key = os.getenv("XAI_API_KEY")
        
    def _create_research_prompt(self, title: str, description: Optional[str], keywords: Optional[str]) -> str:
        """Create a comprehensive research prompt for AI models"""
        prompt = f"""You are an expert blogger and researcher. Create a comprehensive, well-researched blog post on the following topic:

Title: {title}

"""
        if description:
            prompt += f"Description: {description}\n\n"
        
        if keywords:
            prompt += f"Focus Keywords: {keywords}\n\n"
        
        prompt += """Your task:
1. Conduct deep research on this topic
2. Write a comprehensive, engaging blog post (1500-2500 words)
3. Include:
   - Compelling introduction with hook
   - Well-structured sections with clear headings
   - Data, statistics, and examples where relevant
   - Practical insights and actionable takeaways
   - Engaging conclusion with call-to-action
4. Use a conversational yet professional tone
5. Optimize for SEO and readability

Format your response as:

TITLE: [Compelling blog title]

RESEARCH SUMMARY: [2-3 sentence summary of key research findings]

CONTENT:
[Full blog post content with markdown formatting]

Begin now:
"""
        return prompt
    
    async def generate_with_claude(self, title: str, description: Optional[str], keywords: Optional[str]) -> Dict[str, str]:
        """Generate content using Claude"""
        try:
            prompt = self._create_research_prompt(title, description, keywords)
            
            message = self.anthropic_client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=8000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            full_response = message.content[0].text
            return self._parse_ai_response(full_response)
            
        except Exception as e:
            logger.error(f"Claude generation error: {str(e)}")
            raise Exception(f"Claude API error: {str(e)}")
    
    async def generate_with_gemini(self, title: str, description: Optional[str], keywords: Optional[str]) -> Dict[str, str]:
        """Generate content using Gemini"""
        try:
            prompt = self._create_research_prompt(title, description, keywords)
            
            response = self.gemini_model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=8000,
                    temperature=0.7,
                )
            )
            
            full_response = response.text
            return self._parse_ai_response(full_response)
            
        except Exception as e:
            logger.error(f"Gemini generation error: {str(e)}")
            raise Exception(f"Gemini API error: {str(e)}")
    
    async def generate_with_gpt4(self, title: str, description: Optional[str], keywords: Optional[str]) -> Dict[str, str]:
        """Generate content using GPT-4"""
        try:
            prompt = self._create_research_prompt(title, description, keywords)
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an expert blogger and researcher who creates comprehensive, engaging blog content."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=8000,
                temperature=0.7,
            )
            
            full_response = response.choices[0].message.content
            return self._parse_ai_response(full_response)
            
        except Exception as e:
            logger.error(f"GPT-4 generation error: {str(e)}")
            raise Exception(f"OpenAI API error: {str(e)}")
    
    async def generate_with_grok(self, title: str, description: Optional[str], keywords: Optional[str]) -> Dict[str, str]:
        """Generate content using Grok (xAI)"""
        try:
            prompt = self._create_research_prompt(title, description, keywords)
            
            # Grok uses OpenAI-compatible API
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.x.ai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.xai_api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "grok-beta",
                        "messages": [
                            {"role": "system", "content": "You are Grok, an expert blogger and researcher."},
                            {"role": "user", "content": prompt}
                        ],
                        "max_tokens": 8000,
                        "temperature": 0.7,
                    },
                    timeout=120.0
                )
                
                response.raise_for_status()
                result = response.json()
                full_response = result["choices"][0]["message"]["content"]
                return self._parse_ai_response(full_response)
                
        except Exception as e:
            logger.error(f"Grok generation error: {str(e)}")
            raise Exception(f"xAI API error: {str(e)}")
    
    def _parse_ai_response(self, response: str) -> Dict[str, str]:
        """Parse AI response into structured format"""
        lines = response.strip().split('\n')
        
        parsed = {
            "title": "",
            "research_summary": "",
            "content": ""
        }
        
        current_section = None
        content_lines = []
        
        for line in lines:
            line_upper = line.strip().upper()
            
            if line_upper.startswith("TITLE:"):
                parsed["title"] = line.split(":", 1)[1].strip()
                current_section = "title"
            elif line_upper.startswith("RESEARCH SUMMARY:"):
                parsed["research_summary"] = line.split(":", 1)[1].strip()
                current_section = "research_summary"
            elif line_upper.startswith("CONTENT:"):
                current_section = "content"
            elif current_section == "research_summary" and line.strip() and not line.strip().upper().startswith("CONTENT"):
                parsed["research_summary"] += " " + line.strip()
            elif current_section == "content":
                content_lines.append(line)
        
        parsed["content"] = '\n'.join(content_lines).strip()
        
        # Fallback: if parsing failed, treat entire response as content
        if not parsed["content"]:
            parsed["content"] = response
            if not parsed["title"]:
                # Extract first line as title
                first_line = lines[0].strip().replace("#", "").strip()
                parsed["title"] = first_line[:200] if first_line else "Generated Article"
        
        # Calculate word count
        parsed["word_count"] = len(parsed["content"].split())
        
        return parsed
    
    async def generate_content(
        self, 
        provider: str, 
        title: str, 
        description: Optional[str] = None, 
        keywords: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Generate content using specified AI provider
        
        Args:
            provider: One of 'claude', 'gemini', 'gpt4', 'grok'
            title: Blog post title/topic
            description: Optional topic description
            keywords: Optional keywords for SEO
            
        Returns:
            Dict with title, research_summary, content, word_count
        """
        provider_map = {
            "claude": self.generate_with_claude,
            "gemini": self.generate_with_gemini,
            "gpt4": self.generate_with_gpt4,
            "grok": self.generate_with_grok,
        }
        
        generator = provider_map.get(provider.lower())
        if not generator:
            raise ValueError(f"Unknown AI provider: {provider}")
        
        return await generator(title, description, keywords)


# Singleton instance
ai_service = AIService()
