"""Outline generator service for creating article structure."""
from typing import List, Dict, Any
from app.models.response import SERPResult
import logging

logger = logging.getLogger(__name__)


class OutlineGenerator:
    """Service for generating structured article outlines."""
    
    def generate_outline(
        self,
        topic: str,
        serp_results: List[SERPResult],
        themes_data: Dict[str, Any],
        target_word_count: int = 1500
    ) -> Dict[str, Any]:
        """
        Generate a structured outline based on SERP analysis.
        
        Args:
            topic: Primary topic/keyword
            serp_results: SERP results analyzed
            themes_data: Extracted themes and subtopics
            target_word_count: Target word count for the article
            
        Returns:
            Dictionary containing outline structure with H1, H2, H3 hierarchy
        """
        # Determine outline structure based on content patterns
        content_patterns = themes_data.get("content_patterns", [])
        search_intent = themes_data.get("search_intent", "informational")
        subtopics = themes_data.get("subtopics", [])
        
        # Generate H1 (main title)
        h1 = self._generate_h1(topic, content_patterns, search_intent)
        
        # Generate H2 sections (main sections)
        h2_sections = self._generate_h2_sections(
            topic, subtopics, content_patterns, search_intent, target_word_count
        )
        
        # Generate H3 subsections for each H2
        outline = {
            "h1": h1,
            "sections": []
        }
        
        for h2 in h2_sections:
            h3_subsections = self._generate_h3_subsections(h2, topic, subtopics)
            outline["sections"].append({
                "h2": h2,
                "h3": h3_subsections
            })
        
        return outline
    
    def _generate_h1(self, topic: str, patterns: List[str], intent: str) -> str:
        """Generate H1 title."""
        # Capitalize topic properly
        topic_title = topic.title()
        
        if "list_format" in patterns:
            return f"Best {topic_title} in 2025: Complete Guide"
        elif "guide_format" in patterns:
            return f"Complete Guide to {topic_title}"
        elif "comparison_format" in patterns:
            return f"{topic_title} Comparison: Everything You Need to Know"
        elif "how_to_format" in patterns:
            return f"How to {topic_title}: Step-by-Step Guide"
        else:
            if intent == "commercial":
                return f"Best {topic_title}: Top Picks and Reviews"
            else:
                return f"{topic_title}: Complete Guide and Overview"
    
    def _generate_h2_sections(
        self,
        topic: str,
        subtopics: List[str],
        patterns: List[str],
        intent: str,
        word_count: int
    ) -> List[str]:
        """Generate H2 section headings."""
        sections = []
        
        # Always start with introduction
        sections.append(f"Introduction to {topic.title()}")
        
        # Add sections based on content patterns
        if "list_format" in patterns:
            sections.append(f"Top {topic.title()} Options")
            sections.append(f"Key Features to Consider")
            sections.append(f"How to Choose the Right {topic.title()}")
        elif "guide_format" in patterns:
            sections.append(f"What is {topic.title()}?")
            sections.append(f"Benefits of {topic.title()}")
            sections.append(f"Getting Started with {topic.title()}")
        elif "comparison_format" in patterns:
            sections.append(f"{topic.title()} Comparison")
            sections.append(f"Key Differences")
            sections.append(f"Which One Should You Choose?")
        elif "how_to_format" in patterns:
            sections.append(f"Prerequisites")
            sections.append(f"Step-by-Step Process")
            sections.append(f"Tips and Best Practices")
        else:
            # Default structure
            sections.append(f"Understanding {topic.title()}")
            sections.append(f"Key Features and Benefits")
            sections.append(f"Best Practices")
        
        # Add subtopic-based sections (limit to 2-3 additional)
        for subtopic in subtopics[:3]:
            if subtopic and len(subtopic) > 3:
                sections.append(f"{subtopic.title()}")
        
        # Add FAQ section if questions are likely (based on search intent)
        if intent == "informational" or "guide" in patterns or "how_to" in patterns:
            sections.append("Frequently Asked Questions")
        
        # Add conclusion
        sections.append("Conclusion")
        
        # Adjust based on word count (more sections for longer articles)
        if word_count > 2000:
            sections.insert(-1, "Advanced Tips and Strategies")
            sections.insert(-1, "Common Mistakes to Avoid")
        elif word_count < 1000:
            # Remove some sections for shorter articles
            sections = sections[:5] + [sections[-1]]
        
        return sections
    
    def _generate_h3_subsections(self, h2: str, topic: str, subtopics: List[str]) -> List[str]:
        """Generate H3 subsections for a given H2."""
        h2_lower = h2.lower()
        h3_list = []
        
        # Generate H3s based on H2 content
        if "introduction" in h2_lower:
            h3_list = [
                f"Why {topic.title()} Matters",
                "What to Expect in This Guide"
            ]
        elif "top" in h2_lower or "best" in h2_lower:
            h3_list = [
                "Top Recommendations",
                "Detailed Reviews",
                "Comparison Table"
            ]
        elif "features" in h2_lower or "consider" in h2_lower:
            h3_list = [
                "Essential Features",
                "Advanced Features",
                "What to Look For"
            ]
        elif "choose" in h2_lower or "select" in h2_lower:
            h3_list = [
                "Factors to Consider",
                "Decision Framework",
                "Making Your Choice"
            ]
        elif "what is" in h2_lower:
            h3_list = [
                "Definition and Overview",
                "Key Concepts",
                "Why It's Important"
            ]
        elif "benefits" in h2_lower:
            h3_list = [
                "Primary Benefits",
                "Secondary Benefits",
                "Real-World Applications"
            ]
        elif "getting started" in h2_lower or "step-by-step" in h2_lower:
            h3_list = [
                "Prerequisites",
                "Initial Setup",
                "First Steps"
            ]
        elif "comparison" in h2_lower:
            h3_list = [
                "Side-by-Side Comparison",
                "Pros and Cons",
                "Use Cases"
            ]
        elif "conclusion" in h2_lower:
            h3_list = [
                "Key Takeaways",
                "Next Steps",
                "Final Thoughts"
            ]
        else:
            # Generic H3s for other sections
            h3_list = [
                "Overview",
                "Key Points",
                "Important Considerations"
            ]
        
        return h3_list[:3]  # Limit to 3 H3s per H2

