"""Article generator service using Groq."""
import requests
from typing import Dict, Any, List
from app.config import settings
from app.models.response import SERPResult
import logging
import re

logger = logging.getLogger(__name__)


class ArticleGenerator:
    """Service for generating SEO-optimized articles using Groq."""
    
    def __init__(self):
        self.api_key = settings.groq_api_key
        self.model = settings.groq_model
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def generate_article(
        self,
        topic: str,
        outline: Dict[str, Any],
        serp_results: List[SERPResult],
        themes_data: Dict[str, Any],
        target_word_count: int = 1500,
        language: str = "en"
    ) -> str:
        """
        Generate a complete article following the outline.
        
        Args:
            topic: Primary topic/keyword
            outline: Generated outline structure
            serp_results: SERP results for context
            themes_data: Extracted themes and subtopics
            target_word_count: Target word count
            language: Language preference
            
        Returns:
            Complete article content with HTML structure
        """
        # Build the prompt
        prompt = self._build_prompt(topic, outline, serp_results, themes_data, target_word_count, language)
        
        try:
            # Groq API format - supports system messages
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an expert SEO content writer who creates high-quality, natural-sounding articles that rank well in search engines. Your writing is engaging, informative, and follows SEO best practices without sounding robotic."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 4000
            }
            
            logger.debug(f"Making request to Groq API with model: {self.model}")
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=120
            )
            
            # Log detailed error if request fails
            if response.status_code != 200:
                error_detail = response.text
                logger.error(f"Groq API error ({response.status_code}): {error_detail}")
                logger.error(f"Request URL: {self.api_url}")
                logger.error(f"Model used: {self.model}")
                try:
                    error_json = response.json()
                    logger.error(f"Error details: {error_json}")
                except:
                    pass
                response.raise_for_status()
            
            result = response.json()
            article_content = result["choices"][0]["message"]["content"]
            
            # Post-process to ensure proper HTML structure
            article_content = self._format_article_html(article_content, outline)
            
            return article_content
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error generating article with Groq API: {e}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"API response: {e.response.text}")
            raise Exception(f"Failed to generate article: {str(e)}")
        except Exception as e:
            logger.error(f"Error generating article: {e}")
            raise Exception(f"Failed to generate article: {str(e)}")
    
    def _build_prompt(
        self,
        topic: str,
        outline: Dict[str, Any],
        serp_results: List[SERPResult],
        themes_data: Dict[str, Any],
        target_word_count: int,
        language: str
    ) -> str:
        """Build the prompt for article generation."""
        # Extract key information from SERP results
        serp_context = "\n".join([
            f"Rank {r.rank}: {r.title} - {r.snippet[:100]}..."
            for r in serp_results[:5]
        ])
        
        subtopics = ", ".join(themes_data.get("subtopics", [])[:5])
        search_intent = themes_data.get("search_intent", "informational")
        
        # Build outline structure
        outline_text = f"# {outline['h1']}\n\n"
        for section in outline.get("sections", []):
            outline_text += f"## {section['h2']}\n"
            for h3 in section.get("h3", []):
                outline_text += f"### {h3}\n"
            outline_text += "\n"
        
        prompt = f"""Write a comprehensive, SEO-optimized article about "{topic}" following the exact outline structure provided below.

REQUIREMENTS:
- Target word count: {target_word_count} words
- Language: {language}
- Primary keyword: "{topic}" (must appear in title, introduction, and throughout naturally)
- Search intent: {search_intent}
- Write in a natural, engaging tone that doesn't sound like it was written by AI

OUTLINE STRUCTURE (follow exactly):
{outline_text}

CONTEXT FROM SEARCH RESULTS:
{serp_context}

KEY SUBTOPICS TO COVER:
{subtopics}

SEO REQUIREMENTS:
1. Include the primary keyword "{topic}" in the H1 title and first paragraph
2. Use the keyword naturally throughout (aim for 1-2% keyword density)
3. Include related keywords and synonyms naturally
4. Write compelling meta description (will be extracted separately)
5. Use proper heading hierarchy (H1, H2, H3)
6. Write engaging, informative content that provides real value
7. Include specific examples, tips, and actionable advice
8. Make it read naturally - avoid keyword stuffing

OUTPUT FORMAT:
- Use HTML tags for headings: <h1>, <h2>, <h3>
- Use <p> tags for paragraphs
- Use <ul> and <li> for lists when appropriate
- Do NOT include title tag or meta description in the output (those will be generated separately)

Generate the complete article now, following the outline structure exactly:"""
        
        return prompt
    
    def _format_article_html(self, content: str, outline: Dict[str, Any]) -> str:
        """Format the generated article to ensure proper HTML structure."""
        # Ensure H1 is present
        if "<h1>" not in content and "#" in content:
            # Convert markdown headings to HTML
            content = re.sub(r'^# (.+)$', r'<h1>\1</h1>', content, flags=re.MULTILINE)
            content = re.sub(r'^## (.+)$', r'<h2>\1</h2>', content, flags=re.MULTILINE)
            content = re.sub(r'^### (.+)$', r'<h3>\1</h3>', content, flags=re.MULTILINE)
        
        # Ensure paragraphs are wrapped
        lines = content.split('\n')
        formatted_lines = []
        current_paragraph = []
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_paragraph:
                    formatted_lines.append(f"<p>{' '.join(current_paragraph)}</p>")
                    current_paragraph = []
                continue
            
            # If it's already an HTML tag, add it directly
            if line.startswith('<') and line.endswith('>'):
                if current_paragraph:
                    formatted_lines.append(f"<p>{' '.join(current_paragraph)}</p>")
                    current_paragraph = []
                formatted_lines.append(line)
            else:
                current_paragraph.append(line)
        
        # Add any remaining paragraph
        if current_paragraph:
            formatted_lines.append(f"<p>{' '.join(current_paragraph)}</p>")
        
        return '\n'.join(formatted_lines)
    
    def generate_seo_metadata(self, topic: str, article_content: str) -> Dict[str, str]:
        """
        Generate SEO metadata (title tag and meta description).
        
        Args:
            topic: Primary topic/keyword
            article_content: Generated article content
            
        Returns:
            Dictionary with title_tag and meta_description
        """
        try:
            # Extract first paragraph for context
            first_para = re.search(r'<p>(.*?)</p>', article_content, re.DOTALL)
            first_para_text = first_para.group(1) if first_para else article_content[:200]
            
            # Generate title tag
            title_prompt = f"""Generate an SEO-optimized title tag (max 60 characters) for an article about "{topic}". 
The title should include the primary keyword "{topic}" and be compelling for search results.

Article context: {first_para_text[:300]}

Return only the title, no quotes or extra text:"""
            
            title_payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "You are an SEO expert."},
                    {"role": "user", "content": title_prompt}
                ],
                "temperature": 0.5,
                "max_tokens": 100
            }
            
            title_response = requests.post(
                self.api_url,
                headers=self.headers,
                json=title_payload,
                timeout=60
            )
            title_response.raise_for_status()
            title_result = title_response.json()
            title_tag = title_result["choices"][0]["message"]["content"].strip().strip('"').strip("'")
            
            # Generate meta description
            meta_prompt = f"""Generate an SEO-optimized meta description (max 160 characters) for an article about "{topic}".
The description should include the primary keyword "{topic}", be compelling, and encourage clicks.

Article context: {first_para_text[:300]}

Return only the meta description, no quotes or extra text:"""
            
            meta_payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "You are an SEO expert."},
                    {"role": "user", "content": meta_prompt}
                ],
                "temperature": 0.5,
                "max_tokens": 100
            }
            
            meta_response = requests.post(
                self.api_url,
                headers=self.headers,
                json=meta_payload,
                timeout=60
            )
            meta_response.raise_for_status()
            meta_result = meta_response.json()
            meta_description = meta_result["choices"][0]["message"]["content"].strip().strip('"').strip("'")
            
            # Ensure length constraints
            if len(title_tag) > 60:
                title_tag = title_tag[:57] + "..."
            if len(meta_description) > 160:
                meta_description = meta_description[:157] + "..."
            
            return {
                "title_tag": title_tag,
                "meta_description": meta_description
            }
            
        except Exception as e:
            logger.error(f"Error generating SEO metadata: {e}")
            # Fallback metadata
            return {
                "title_tag": f"{topic.title()}: Complete Guide and Overview",
                "meta_description": f"Learn everything you need to know about {topic}. Comprehensive guide with tips, best practices, and expert insights."
            }
    
    def revise_article(
        self,
        article_content: str,
        topic: str,
        outline: Dict[str, Any],
        quality_feedback: List[str],
        revision_count: int = 0
    ) -> str:
        """
        Revise article based on quality feedback.
        
        Args:
            article_content: Current article content
            topic: Primary topic
            outline: Article outline
            quality_feedback: List of feedback items to address
            revision_count: Number of revisions already attempted
            
        Returns:
            Revised article content
        """
        if revision_count >= 2:
            logger.warning("Max revision attempts reached, returning original article")
            return article_content
        
        feedback_text = "\n".join([f"- {item}" for item in quality_feedback])
        
        revision_prompt = f"""Revise the following article to improve its quality. Address the specific feedback provided.

ORIGINAL ARTICLE:
{article_content[:2000]}

FEEDBACK TO ADDRESS:
{feedback_text}

REVISION REQUIREMENTS:
1. Address all feedback points while maintaining the article's core content
2. Improve readability, engagement, and natural language flow
3. Keep the same outline structure and HTML formatting
4. Maintain SEO optimization
5. Make the writing sound more natural and less AI-generated
6. Add variety to sentence structure and word choice
7. Ensure the article remains informative and valuable

Return the complete revised article with the same HTML structure (H1, H2, H3, paragraphs)."""

        try:
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an expert editor who improves article quality while maintaining SEO and content value."
                    },
                    {
                        "role": "user",
                        "content": revision_prompt
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 4000
            }
            
            logger.info(f"Revising article (attempt {revision_count + 1})")
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=120
            )
            response.raise_for_status()
            
            result = response.json()
            revised_content = result["choices"][0]["message"]["content"]
            
            # Post-process to ensure proper HTML structure
            revised_content = self._format_article_html(revised_content, outline)
            
            return revised_content
            
        except Exception as e:
            logger.error(f"Error revising article: {e}")
            # Return original if revision fails
            return article_content

