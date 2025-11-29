"""Topic extraction service for analyzing SERP results."""
from typing import List, Dict, Set
from collections import Counter
import re
from app.models.response import SERPResult
import logging

logger = logging.getLogger(__name__)


class TopicExtractor:
    """Service for extracting topics and themes from SERP results."""
    
    def extract_themes(self, serp_results: List[SERPResult]) -> Dict[str, any]:
        """
        Extract common themes and subtopics from SERP results.
        
        Args:
            serp_results: List of SERP results to analyze
            
        Returns:
            Dictionary containing:
                - common_themes: List of common themes
                - subtopics: List of identified subtopics
                - search_intent: Identified search intent
                - content_patterns: Common content structure patterns
        """
        if not serp_results:
            return {
                "common_themes": [],
                "subtopics": [],
                "search_intent": "informational",
                "content_patterns": []
            }
        
        # Extract text from all results
        all_titles = [result.title for result in serp_results]
        all_snippets = [result.snippet for result in serp_results]
        all_text = " ".join(all_titles + all_snippets)
        
        # Extract common themes (frequent words/phrases)
        common_themes = self._extract_common_themes(all_text, serp_results)
        
        # Extract subtopics from titles and snippets
        subtopics = self._extract_subtopics(all_titles, all_snippets)
        
        # Identify search intent
        search_intent = self._identify_search_intent(all_titles, all_snippets)
        
        # Identify content patterns
        content_patterns = self._identify_content_patterns(all_titles)
        
        return {
            "common_themes": common_themes,
            "subtopics": subtopics,
            "search_intent": search_intent,
            "content_patterns": content_patterns
        }
    
    def _extract_common_themes(self, text: str, serp_results: List[SERPResult]) -> List[str]:
        """Extract common themes from text."""
        # Common SEO-related words to ignore
        stop_words = {
            "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
            "of", "with", "by", "from", "as", "is", "are", "was", "were", "be",
            "been", "have", "has", "had", "do", "does", "did", "will", "would",
            "should", "could", "may", "might", "must", "can", "this", "that",
            "these", "those", "i", "you", "he", "she", "it", "we", "they"
        }
        
        # Extract meaningful phrases (2-3 words)
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        filtered_words = [w for w in words if w not in stop_words]
        
        # Count word frequencies
        word_counts = Counter(filtered_words)
        common_words = [word for word, count in word_counts.most_common(10)]
        
        # Extract common phrases from titles
        phrases = []
        for result in serp_results:
            title_words = re.findall(r'\b[a-zA-Z]{3,}\b', result.title.lower())
            # Extract 2-word phrases
            for i in range(len(title_words) - 1):
                phrase = f"{title_words[i]} {title_words[i+1]}"
                if phrase not in stop_words:
                    phrases.append(phrase)
        
        phrase_counts = Counter(phrases)
        common_phrases = [phrase for phrase, count in phrase_counts.most_common(5)]
        
        return common_words[:5] + common_phrases
    
    def _extract_subtopics(self, titles: List[str], snippets: List[str]) -> List[str]:
        """Extract subtopics from titles and snippets."""
        subtopics = set()
        
        # Common subtopic indicators
        subtopic_patterns = [
            r"best\s+(\w+(?:\s+\w+){0,2})",
            r"top\s+(\d+)\s+(\w+(?:\s+\w+){0,2})",
            r"guide\s+to\s+(\w+(?:\s+\w+){0,2})",
            r"how\s+to\s+(\w+(?:\s+\w+){0,2})",
            r"(\w+(?:\s+\w+){0,2})\s+tips",
            r"(\w+(?:\s+\w+){0,2})\s+vs\s+(\w+(?:\s+\w+){0,2})",
        ]
        
        all_text = " ".join(titles + snippets).lower()
        
        for pattern in subtopic_patterns:
            matches = re.findall(pattern, all_text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    subtopics.update([m for m in match if len(m) > 3])
                elif isinstance(match, str) and len(match) > 3:
                    subtopics.add(match)
        
        # Extract capitalized phrases (likely proper nouns or important terms)
        capitalized = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', " ".join(titles))
        subtopics.update([cap.lower() for cap in capitalized[:5]])
        
        return list(subtopics)[:10]
    
    def _identify_search_intent(self, titles: List[str], snippets: List[str]) -> str:
        """Identify search intent from titles and snippets."""
        all_text = " ".join(titles + snippets).lower()
        
        # Intent keywords
        informational_keywords = ["guide", "how to", "what is", "learn", "understand", "explain"]
        commercial_keywords = ["best", "top", "review", "compare", "buy", "price", "cost"]
        navigational_keywords = ["login", "sign in", "official", "website"]
        transactional_keywords = ["buy", "purchase", "download", "get", "order"]
        
        informational_score = sum(1 for kw in informational_keywords if kw in all_text)
        commercial_score = sum(1 for kw in commercial_keywords if kw in all_text)
        navigational_score = sum(1 for kw in navigational_keywords if kw in all_text)
        transactional_score = sum(1 for kw in transactional_keywords if kw in all_text)
        
        scores = {
            "informational": informational_score,
            "commercial": commercial_score,
            "navigational": navigational_score,
            "transactional": transactional_score
        }
        
        return max(scores, key=scores.get) if max(scores.values()) > 0 else "informational"
    
    def _identify_content_patterns(self, titles: List[str]) -> List[str]:
        """Identify common content structure patterns."""
        patterns = []
        
        # Check for list patterns
        list_pattern = r"top\s+\d+|best\s+\d+|\d+\s+ways|\d+\s+things"
        if any(re.search(list_pattern, title, re.IGNORECASE) for title in titles):
            patterns.append("list_format")
        
        # Check for guide patterns
        if any("guide" in title.lower() for title in titles):
            patterns.append("guide_format")
        
        # Check for comparison patterns
        if any("vs" in title.lower() or "compare" in title.lower() for title in titles):
            patterns.append("comparison_format")
        
        # Check for how-to patterns
        if any("how to" in title.lower() for title in titles):
            patterns.append("how_to_format")
        
        return patterns if patterns else ["general_format"]

