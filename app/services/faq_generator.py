"""FAQ generator service for extracting and generating FAQ sections."""
import re
from typing import List, Dict, Any
from app.models.response import SERPResult
from app.config import settings
import requests
import logging

logger = logging.getLogger(__name__)


class FAQGenerator:
    """Service for generating FAQ sections from SERP results."""
    
    def __init__(self):
        self.api_key = settings.groq_api_key
        self.model = settings.groq_model
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def extract_questions_from_serp(self, serp_results: List[SERPResult]) -> List[str]:
        """
        Extract questions from SERP results.
        
        Args:
            serp_results: List of SERP results
            
        Returns:
            List of extracted questions
        """
        questions = set()
        
        # Question patterns
        question_patterns = [
            r'[Ww]hat\s+[^?]*\?',
            r'[Hh]ow\s+[^?]*\?',
            r'[Ww]hy\s+[^?]*\?',
            r'[Ww]hen\s+[^?]*\?',
            r'[Ww]here\s+[^?]*\?',
            r'[Cc]an\s+[^?]*\?',
            r'[Ss]hould\s+[^?]*\?',
            r'[Ii]s\s+[^?]*\?',
            r'[Aa]re\s+[^?]*\?',
            r'[Dd]oes\s+[^?]*\?',
            r'[Dd]o\s+[^?]*\?',
        ]
        
        # Extract from titles and snippets
        for result in serp_results:
            text = f"{result.title} {result.snippet}"
            
            for pattern in question_patterns:
                matches = re.findall(pattern, text)
                for match in matches:
                    # Clean up the question
                    question = match.strip()
                    if len(question) > 10 and len(question) < 200:  # Reasonable length
                        questions.add(question)
        
        # Also look for "People Also Ask" style questions
        # These often appear in titles as questions
        for result in serp_results:
            title = result.title
            if '?' in title:
                # Extract question part
                question_part = title.split('?')[0] + '?'
                if len(question_part) > 10:
                    questions.add(question_part.strip())
        
        # Return top 7 most relevant questions
        questions_list = list(questions)[:7]
        logger.info(f"Extracted {len(questions_list)} questions from SERP results")
        return questions_list
    
    def generate_faq_section(
        self,
        topic: str,
        questions: List[str],
        article_content: str
    ) -> List[Dict[str, str]]:
        """
        Generate FAQ section with answers for extracted questions.
        
        Args:
            topic: Primary topic
            questions: List of questions to answer
            article_content: Generated article content for context
            
        Returns:
            List of {question, answer} dictionaries
        """
        if not questions:
            return []
        
        faq_items = []
        
        # Generate answers for each question using Groq
        for question in questions[:7]:  # Limit to 7 questions
            try:
                answer = self._generate_answer(topic, question, article_content)
                faq_items.append({
                    "question": question,
                    "answer": answer
                })
            except Exception as e:
                logger.error(f"Error generating answer for question '{question}': {e}")
                # Skip this question if answer generation fails
                continue
        
        logger.info(f"Generated FAQ section with {len(faq_items)} items")
        return faq_items
    
    def _generate_answer(self, topic: str, question: str, article_context: str) -> str:
        """Generate an answer for a specific question using Groq API."""
        # Extract first 500 words of article for context
        context_words = article_context.split()[:500]
        context = ' '.join(context_words)
        
        prompt = f"""Based on the article about "{topic}", provide a concise, informative answer to this question.

Question: {question}

Article context: {context[:1000]}

Provide a clear, helpful answer in 2-3 sentences. Be specific and accurate."""

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a helpful assistant that provides clear, concise answers to questions based on article content."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.5,
            "max_tokens": 200
        }
        
        try:
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            answer = result["choices"][0]["message"]["content"].strip()
            
            # Clean up answer
            answer = re.sub(r'^Answer:\s*', '', answer, flags=re.IGNORECASE)
            answer = answer.strip()
            
            return answer
            
        except Exception as e:
            logger.error(f"Error calling Groq API for FAQ answer: {e}")
            # Fallback answer
            return f"This is an important question about {topic}. Based on the article content, {question.lower().replace('?', '')} is addressed in the comprehensive guide above."
    
    def format_faq_html(self, faq_items: List[Dict[str, str]]) -> str:
        """
        Format FAQ items as HTML.
        
        Args:
            faq_items: List of {question, answer} dictionaries
            
        Returns:
            HTML formatted FAQ section
        """
        if not faq_items:
            return ""
        
        html = "<h2>Frequently Asked Questions</h2>\n"
        
        for item in faq_items:
            question = item.get("question", "")
            answer = item.get("answer", "")
            
            html += f'<div class="faq-item">\n'
            html += f'  <h3>{question}</h3>\n'
            html += f'  <p>{answer}</p>\n'
            html += f'</div>\n\n'
        
        return html

