"""Content quality scorer service."""
import re
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class QualityScorer:
    """Service for scoring article quality and providing feedback."""
    
    def score_article(
        self,
        article_content: str,
        topic: str,
        themes_data: Dict[str, Any],
        seo_validation: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Score article quality across multiple dimensions.
        
        Args:
            article_content: Generated article HTML content
            topic: Primary topic
            themes_data: Extracted themes and subtopics
            seo_validation: SEO validation results
            
        Returns:
            Dictionary with quality_score (0-100) and feedback
        """
        # Extract plain text
        text = self._extract_text(article_content)
        
        scores = {}
        feedback = []
        
        # 1. Readability Score (0-25 points)
        readability_score, readability_feedback = self._score_readability(text)
        scores["readability"] = readability_score
        feedback.extend(readability_feedback)
        
        # 2. Content Depth Score (0-25 points)
        depth_score, depth_feedback = self._score_content_depth(
            text, topic, themes_data
        )
        scores["depth"] = depth_score
        feedback.extend(depth_feedback)
        
        # 3. Engagement Score (0-25 points)
        engagement_score, engagement_feedback = self._score_engagement(text)
        scores["engagement"] = engagement_score
        feedback.extend(engagement_feedback)
        
        # 4. Natural Language Score (0-25 points)
        natural_score, natural_feedback = self._score_natural_language(text)
        scores["natural_language"] = natural_score
        feedback.extend(natural_feedback)
        
        # Calculate overall score
        total_score = sum(scores.values())
        
        # Adjust based on SEO validation
        if seo_validation.get("is_valid", False):
            total_score += 5  # Bonus for passing SEO validation
        else:
            total_score -= 5  # Penalty for failing SEO validation
        
        # Ensure score is between 0-100
        total_score = max(0, min(100, total_score))
        
        return {
            "quality_score": total_score,
            "scores": scores,
            "feedback": feedback,
            "needs_revision": total_score < 70
        }
    
    def _extract_text(self, html_content: str) -> str:
        """Extract plain text from HTML."""
        text = re.sub(r'<[^>]+>', ' ', html_content)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def _score_readability(self, text: str) -> tuple:
        """Score readability (sentence length, word complexity)."""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return 0, ["No sentences found"]
        
        # Calculate average sentence length
        avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences)
        
        # Ideal: 15-20 words per sentence
        if 15 <= avg_sentence_length <= 20:
            score = 25
            feedback = []
        elif 10 <= avg_sentence_length < 15 or 20 < avg_sentence_length <= 25:
            score = 20
            feedback = ["Sentence length could be optimized"]
        elif 5 <= avg_sentence_length < 10 or 25 < avg_sentence_length <= 30:
            score = 15
            feedback = ["Sentence length needs improvement - too short or too long"]
        else:
            score = 10
            feedback = ["Sentence length is problematic - very short or very long sentences"]
        
        # Check for sentence variety
        sentence_lengths = [len(s.split()) for s in sentences]
        length_variance = max(sentence_lengths) - min(sentence_lengths) if sentence_lengths else 0
        
        if length_variance < 5:
            score -= 5
            feedback.append("Sentences lack variety in length")
        elif length_variance > 20:
            score -= 3
            feedback.append("Sentence length varies too much")
        
        return max(0, score), feedback
    
    def _score_content_depth(self, text: str, topic: str, themes_data: Dict[str, Any]) -> tuple:
        """Score content depth (coverage of subtopics, detail level)."""
        score = 0
        feedback = []
        
        # Check coverage of subtopics
        subtopics = themes_data.get("subtopics", [])
        if subtopics:
            covered = sum(1 for subtopic in subtopics[:5] if subtopic.lower() in text.lower())
            coverage_ratio = covered / min(5, len(subtopics))
            score += int(coverage_ratio * 15)
            
            if coverage_ratio < 0.6:
                feedback.append(f"Only {covered}/{min(5, len(subtopics))} key subtopics are covered")
        else:
            score += 10  # No subtopics to check
        
        # Check for detail indicators (examples, specifics, numbers)
        detail_indicators = [
            r'\d+',  # Numbers
            r'for example',
            r'such as',
            r'specifically',
            r'in particular',
            r'including',
        ]
        
        detail_count = sum(1 for pattern in detail_indicators if re.search(pattern, text, re.IGNORECASE))
        if detail_count >= 3:
            score += 10
        elif detail_count >= 2:
            score += 7
        elif detail_count >= 1:
            score += 5
        else:
            feedback.append("Content lacks specific examples and details")
        
        return min(25, score), feedback
    
    def _score_engagement(self, text: str) -> tuple:
        """Score engagement (variety, active voice, questions)."""
        score = 0
        feedback = []
        
        # Check for active voice indicators
        passive_indicators = [
            r'\b(is|are|was|were)\s+\w+ed\b',
            r'\b(has|have|had)\s+been\s+\w+ed\b',
        ]
        
        passive_count = sum(1 for pattern in passive_indicators if re.search(pattern, text, re.IGNORECASE))
        total_sentences = len(re.split(r'[.!?]+', text))
        
        if total_sentences > 0:
            passive_ratio = passive_count / total_sentences
            if passive_ratio < 0.2:
                score += 10
            elif passive_ratio < 0.3:
                score += 7
            else:
                score += 5
                feedback.append("Too much passive voice - use active voice for better engagement")
        
        # Check for engaging elements (questions, lists, emphasis)
        engaging_elements = [
            r'\?',  # Questions
            r'<ul>|<ol>',  # Lists
            r'<strong>|<em>|<b>',  # Emphasis
        ]
        
        engaging_count = sum(1 for pattern in engaging_elements if re.search(pattern, text, re.IGNORECASE))
        if engaging_count >= 3:
            score += 10
        elif engaging_count >= 2:
            score += 7
        elif engaging_count >= 1:
            score += 5
        else:
            feedback.append("Content could be more engaging with questions, lists, or emphasis")
        
        # Check word variety (avoid repetition)
        words = text.lower().split()
        unique_words = len(set(words))
        total_words = len(words)
        
        if total_words > 0:
            variety_ratio = unique_words / total_words
            if variety_ratio > 0.7:
                score += 5
            elif variety_ratio > 0.6:
                score += 3
            else:
                score += 1
                feedback.append("Word variety is low - consider using synonyms")
        
        return min(25, score), feedback
    
    def _score_natural_language(self, text: str) -> tuple:
        """Score natural language indicators (detect AI patterns)."""
        score = 25
        feedback = []
        
        # Check for AI-like patterns
        ai_patterns = [
            r'\b(in conclusion|to summarize|in summary)\b',
            r'\b(this article|this guide|this piece)\b',
            r'\b(as we have seen|as mentioned|as stated)\b',
            r'\b(it is important to note|it should be noted)\b',
        ]
        
        ai_pattern_count = sum(1 for pattern in ai_patterns if re.search(pattern, text, re.IGNORECASE))
        
        if ai_pattern_count > 3:
            score -= 10
            feedback.append("Content contains too many AI-like phrases")
        elif ai_pattern_count > 1:
            score -= 5
            feedback.append("Some AI-like phrases detected")
        
        # Check for repetitive sentence starters
        sentences = re.split(r'[.!?]+', text)
        if len(sentences) > 5:
            first_words = [s.strip().split()[0].lower() if s.strip().split() else '' for s in sentences[:10]]
            most_common = max(set(first_words), key=first_words.count) if first_words else ''
            repetition_count = first_words.count(most_common)
            
            if repetition_count > len(first_words) * 0.4:
                score -= 8
                feedback.append("Repetitive sentence structure detected")
        
        # Check for natural transitions
        transitions = [
            r'\b(however|moreover|furthermore|additionally|therefore|consequently)\b',
            r'\b(meanwhile|subsequently|previously|initially|finally)\b',
        ]
        
        transition_count = sum(1 for pattern in transitions if re.search(pattern, text, re.IGNORECASE))
        if transition_count >= 3:
            score += 3  # Bonus for good transitions
        elif transition_count == 0 and len(sentences) > 10:
            score -= 3
            feedback.append("Content could benefit from transition words")
        
        return max(0, min(25, score)), feedback

