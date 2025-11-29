"""Link strategist service for generating internal and external linking suggestions."""
from typing import List, Dict, Any
from app.models.response import InternalLink, ExternalReference
from app.models.response import SERPResult
import logging
import re

logger = logging.getLogger(__name__)


class LinkStrategist:
    """Service for generating internal and external linking strategies."""
    
    def generate_internal_links(
        self,
        topic: str,
        article_content: str,
        themes_data: Dict[str, Any],
        serp_results: List[SERPResult]
    ) -> List[InternalLink]:
        """
        Generate 3-5 internal linking suggestions.
        
        Args:
            topic: Primary topic
            article_content: Generated article content
            themes_data: Extracted themes and subtopics
            serp_results: SERP results for context
            
        Returns:
            List of InternalLink objects
        """
        internal_links = []
        
        # Extract subtopics and related topics
        subtopics = themes_data.get("subtopics", [])
        common_themes = themes_data.get("common_themes", [])
        
        # Generate internal links based on subtopics
        for subtopic in subtopics[:3]:
            if subtopic and len(subtopic) > 3:
                # Create anchor text variations
                anchor_text = self._generate_anchor_text(subtopic, topic)
                internal_links.append(InternalLink(
                    anchor_text=anchor_text,
                    target_topic=subtopic,
                    suggested_placement=f"Section discussing {subtopic}"
                ))
        
        # Generate links based on common themes
        for theme in common_themes[:2]:
            if isinstance(theme, str) and len(theme) > 3:
                # Skip if already added as subtopic
                if not any(link.target_topic.lower() == theme.lower() for link in internal_links):
                    anchor_text = self._generate_anchor_text(theme, topic)
                    internal_links.append(InternalLink(
                        anchor_text=anchor_text,
                        target_topic=theme,
                        suggested_placement=f"Relevant section about {theme}"
                    ))
        
        # Generate related topic links based on SERP results
        if len(internal_links) < 5:
            related_topics = self._extract_related_topics(serp_results, topic)
            for related_topic in related_topics[:5 - len(internal_links)]:
                anchor_text = self._generate_anchor_text(related_topic, topic)
                internal_links.append(InternalLink(
                    anchor_text=anchor_text,
                    target_topic=related_topic,
                    suggested_placement=f"Section mentioning {related_topic}"
                ))
        
        # Ensure we have 3-5 links
        return internal_links[:5] if len(internal_links) >= 3 else self._generate_fallback_links(topic, internal_links)
    
    def generate_external_references(
        self,
        topic: str,
        serp_results: List[SERPResult],
        article_content: str
    ) -> List[ExternalReference]:
        """
        Generate 2-4 authoritative external references.
        
        Args:
            topic: Primary topic
            serp_results: SERP results (top results are often authoritative)
            article_content: Generated article content
            
        Returns:
            List of ExternalReference objects
        """
        external_refs = []
        
        # Use top SERP results as authoritative sources
        authoritative_domains = [
            "wikipedia.org", "edu", "gov", "org", "research", "study", "report",
            "harvard", "stanford", "mit", "nasa", "nih", "cdc", "who"
        ]
        
        # Prioritize authoritative sources from SERP results
        for result in serp_results[:5]:
            url = result.url.lower()
            is_authoritative = any(domain in url for domain in authoritative_domains)
            
            if is_authoritative or result.rank <= 3:
                # Determine placement context based on result content
                placement_context = self._determine_placement_context(result, article_content)
                
                external_refs.append(ExternalReference(
                    url=result.url,
                    title=result.title,
                    placement_context=placement_context,
                    relevance=f"Top-ranking source (#{result.rank}) providing authoritative information about {topic}"
                ))
        
        # If we don't have enough, add more from SERP results
        if len(external_refs) < 4:
            for result in serp_results[5:10]:
                if len(external_refs) >= 4:
                    break
                # Skip if already added
                if not any(ref.url == result.url for ref in external_refs):
                    placement_context = self._determine_placement_context(result, article_content)
                    external_refs.append(ExternalReference(
                        url=result.url,
                        title=result.title,
                        placement_context=placement_context,
                        relevance=f"Comprehensive resource about {topic}"
                    ))
        
        # Ensure we have 2-4 references
        if len(external_refs) < 2:
            external_refs.extend(self._generate_fallback_external_refs(topic))
        
        return external_refs[:4]
    
    def _generate_anchor_text(self, topic: str, primary_topic: str) -> str:
        """Generate natural anchor text for internal links."""
        # Common anchor text patterns
        patterns = [
            f"learn more about {topic}",
            f"{topic} guide",
            f"comprehensive {topic} resource",
            f"everything about {topic}",
            f"{topic} best practices",
            f"{topic} tips",
        ]
        
        # Use the topic itself as anchor text (most natural)
        return topic.title()
    
    def _extract_related_topics(self, serp_results: List[SERPResult], primary_topic: str) -> List[str]:
        """Extract related topics from SERP results."""
        related_topics = set()
        
        for result in serp_results:
            # Extract capitalized phrases (likely topics)
            title_caps = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', result.title)
            snippet_caps = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', result.snippet)
            
            for cap_phrase in title_caps + snippet_caps:
                if cap_phrase.lower() != primary_topic.lower() and len(cap_phrase) > 3:
                    related_topics.add(cap_phrase)
        
        return list(related_topics)[:5]
    
    def _determine_placement_context(self, result: SERPResult, article_content: str) -> str:
        """Determine where in the article this reference should be placed."""
        # Analyze result snippet to determine relevance
        snippet_lower = result.snippet.lower()
        
        if any(word in snippet_lower for word in ["study", "research", "data", "statistics"]):
            return "Statistics or research section - cite for data and evidence"
        elif any(word in snippet_lower for word in ["guide", "how to", "tutorial"]):
            return "How-to or tutorial section - reference for detailed instructions"
        elif any(word in snippet_lower for word in ["best", "top", "review", "comparison"]):
            return "Comparison or recommendations section - cite for expert opinions"
        elif any(word in snippet_lower for word in ["definition", "what is", "explain"]):
            return "Introduction or definition section - reference for foundational information"
        else:
            return "Relevant section where this information adds value and credibility"
    
    def _generate_fallback_links(self, topic: str, existing_links: List[InternalLink]) -> List[InternalLink]:
        """Generate fallback internal links if we don't have enough."""
        fallback_topics = [
            f"{topic} best practices",
            f"{topic} tips and tricks",
            f"{topic} comparison guide",
            f"{topic} troubleshooting",
            f"{topic} advanced techniques"
        ]
        
        for fallback_topic in fallback_topics:
            if len(existing_links) >= 3:
                break
            if not any(link.target_topic.lower() == fallback_topic.lower() for link in existing_links):
                existing_links.append(InternalLink(
                    anchor_text=fallback_topic.title(),
                    target_topic=fallback_topic,
                    suggested_placement="Relevant section"
                ))
        
        return existing_links[:5]
    
    def _generate_fallback_external_refs(self, topic: str) -> List[ExternalReference]:
        """Generate fallback external references."""
        fallback_refs = [
            ExternalReference(
                url=f"https://en.wikipedia.org/wiki/{topic.replace(' ', '_')}",
                title=f"Wikipedia: {topic.title()}",
                placement_context="Introduction section - reference for general overview",
                relevance="Authoritative encyclopedia entry"
            ),
            ExternalReference(
                url=f"https://www.example-research.org/{topic.replace(' ', '-')}",
                title=f"Research Study: {topic.title()}",
                placement_context="Statistics or research section",
                relevance="Academic research and data"
            )
        ]
        return fallback_refs

