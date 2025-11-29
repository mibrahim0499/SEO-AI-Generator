"""SEO validation service for article quality checks."""
import re
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


class SEOValidator:
    """Service for validating SEO requirements in generated articles."""
    
    def validate_article(
        self,
        article_content: str,
        topic: str,
        target_word_count: int,
        seo_metadata: Dict[str, str]
    ) -> Dict[str, any]:
        """
        Validate that the article meets SEO requirements.
        
        Args:
            article_content: Generated article content
            topic: Primary keyword/topic
            target_word_count: Target word count
            seo_metadata: SEO metadata (title, meta description)
            
        Returns:
            Dictionary with validation results and issues
        """
        validation_results = {
            "is_valid": True,
            "issues": [],
            "warnings": [],
            "score": 100
        }
        
        # Extract text content (remove HTML tags for analysis)
        text_content = self._extract_text(article_content)
        word_count = len(text_content.split())
        
        # Validate word count
        word_count_result = self._validate_word_count(word_count, target_word_count)
        validation_results["word_count"] = word_count
        validation_results["word_count_valid"] = word_count_result["valid"]
        if not word_count_result["valid"]:
            validation_results["issues"].append(word_count_result["issue"])
            validation_results["score"] -= 10
        
        # Validate heading structure
        heading_result = self._validate_heading_structure(article_content)
        validation_results["heading_structure_valid"] = heading_result["valid"]
        if not heading_result["valid"]:
            validation_results["issues"].extend(heading_result["issues"])
            validation_results["score"] -= len(heading_result["issues"]) * 5
        
        # Validate keyword placement
        keyword_result = self._validate_keyword_placement(
            article_content, text_content, topic, seo_metadata
        )
        validation_results["keyword_placement_valid"] = keyword_result["valid"]
        if not keyword_result["valid"]:
            validation_results["issues"].extend(keyword_result["issues"])
            validation_results["score"] -= len(keyword_result["issues"]) * 10
        
        # Validate keyword density
        density_result = self._validate_keyword_density(text_content, topic)
        validation_results["keyword_density"] = density_result["density"]
        validation_results["keyword_density_valid"] = density_result["valid"]
        if not density_result["valid"]:
            validation_results["warnings"].append(density_result["warning"])
            validation_results["score"] -= 5
        
        # Check for keyword stuffing
        stuffing_result = self._check_keyword_stuffing(text_content, topic)
        if stuffing_result["detected"]:
            validation_results["warnings"].append(stuffing_result["warning"])
            validation_results["score"] -= 10
        
        # Validate SEO metadata
        metadata_result = self._validate_seo_metadata(seo_metadata, topic)
        validation_results["metadata_valid"] = metadata_result["valid"]
        if not metadata_result["valid"]:
            validation_results["issues"].extend(metadata_result["issues"])
            validation_results["score"] -= len(metadata_result["issues"]) * 5
        
        # Determine overall validity
        if validation_results["score"] < 70:
            validation_results["is_valid"] = False
        
        return validation_results
    
    def _extract_text(self, html_content: str) -> str:
        """Extract plain text from HTML content."""
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', ' ', html_content)
        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def _validate_word_count(self, actual: int, target: int) -> Dict[str, any]:
        """Validate word count is within acceptable range."""
        tolerance = 0.1  # 10% tolerance
        min_words = int(target * (1 - tolerance))
        max_words = int(target * (1 + tolerance))
        
        if min_words <= actual <= max_words:
            return {"valid": True}
        elif actual < min_words:
            return {
                "valid": False,
                "issue": f"Word count ({actual}) is below target ({target}). Minimum: {min_words}"
            }
        else:
            return {
                "valid": False,
                "issue": f"Word count ({actual}) exceeds target ({target}). Maximum: {max_words}"
            }
    
    def _validate_heading_structure(self, content: str) -> Dict[str, any]:
        """Validate proper heading hierarchy (H1, H2, H3)."""
        issues = []
        
        # Check for H1
        h1_count = len(re.findall(r'<h1[^>]*>.*?</h1>', content, re.IGNORECASE | re.DOTALL))
        if h1_count == 0:
            issues.append("Missing H1 heading")
        elif h1_count > 1:
            issues.append(f"Multiple H1 headings found ({h1_count}). Should have exactly one.")
        
        # Check for H2
        h2_count = len(re.findall(r'<h2[^>]*>.*?</h2>', content, re.IGNORECASE | re.DOTALL))
        if h2_count == 0:
            issues.append("Missing H2 headings (main sections)")
        elif h2_count < 3:
            issues.append(f"Only {h2_count} H2 headings found. Recommended: at least 3-5 main sections.")
        
        # Check for H3 (optional but recommended)
        h3_count = len(re.findall(r'<h3[^>]*>.*?</h3>', content, re.IGNORECASE | re.DOTALL))
        if h3_count == 0:
            issues.append("No H3 headings found. Consider adding subsections for better structure.")
        
        # Check heading order (H2 should not appear before H1, etc.)
        headings = re.findall(r'<h([1-3])[^>]*>', content, re.IGNORECASE)
        if headings:
            first_heading = int(headings[0])
            if first_heading != 1:
                issues.append(f"First heading is H{first_heading}, should be H1")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "h1_count": h1_count,
            "h2_count": h2_count,
            "h3_count": h3_count
        }
    
    def _validate_keyword_placement(
        self,
        html_content: str,
        text_content: str,
        topic: str,
        seo_metadata: Dict[str, str]
    ) -> Dict[str, any]:
        """Validate primary keyword placement."""
        issues = []
        topic_lower = topic.lower()
        text_lower = text_content.lower()
        
        # Check in H1
        h1_matches = re.findall(r'<h1[^>]*>(.*?)</h1>', html_content, re.IGNORECASE | re.DOTALL)
        if h1_matches:
            h1_text = h1_matches[0].lower()
            if topic_lower not in h1_text:
                issues.append(f"Primary keyword '{topic}' not found in H1 heading")
        else:
            issues.append("Cannot validate keyword in H1: H1 not found")
        
        # Check in first paragraph (first 200 words)
        first_200_words = ' '.join(text_lower.split()[:200])
        if topic_lower not in first_200_words:
            issues.append(f"Primary keyword '{topic}' not found in first 200 words (introduction)")
        
        # Check in title tag
        title_tag = seo_metadata.get("title_tag", "").lower()
        if title_tag and topic_lower not in title_tag:
            issues.append(f"Primary keyword '{topic}' not found in title tag")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues
        }
    
    def _validate_keyword_density(self, text_content: str, topic: str) -> Dict[str, any]:
        """Validate keyword density (should be 1-2%)."""
        text_lower = text_content.lower()
        topic_lower = topic.lower()
        
        # Count keyword occurrences
        # Split topic into words and count each
        topic_words = topic_lower.split()
        if len(topic_words) == 1:
            # Single word keyword
            keyword_count = text_lower.split().count(topic_lower)
        else:
            # Phrase keyword - count phrase occurrences
            keyword_count = text_lower.count(topic_lower)
        
        total_words = len(text_content.split())
        if total_words == 0:
            return {
                "valid": False,
                "density": 0,
                "warning": "Cannot calculate keyword density: no words found"
            }
        
        density = (keyword_count / total_words) * 100
        
        # Ideal range: 1-2%
        if 1.0 <= density <= 2.0:
            return {
                "valid": True,
                "density": round(density, 2),
                "count": keyword_count
            }
        elif density < 1.0:
            return {
                "valid": False,
                "density": round(density, 2),
                "count": keyword_count,
                "warning": f"Keyword density ({density:.2f}%) is below recommended 1-2%"
            }
        else:
            return {
                "valid": False,
                "density": round(density, 2),
                "count": keyword_count,
                "warning": f"Keyword density ({density:.2f}%) exceeds recommended 2% - may be keyword stuffing"
            }
    
    def _check_keyword_stuffing(self, text_content: str, topic: str) -> Dict[str, any]:
        """Check for keyword stuffing patterns."""
        text_lower = text_content.lower()
        topic_lower = topic.lower()
        
        # Check for keyword appearing too frequently in short spans
        sentences = re.split(r'[.!?]+', text_content)
        stuffing_detected = False
        
        for sentence in sentences[:10]:  # Check first 10 sentences
            sentence_lower = sentence.lower()
            keyword_count = sentence_lower.count(topic_lower)
            if keyword_count > 2:  # More than 2 occurrences in a sentence
                stuffing_detected = True
                break
        
        if stuffing_detected:
            return {
                "detected": True,
                "warning": "Potential keyword stuffing detected: keyword appears too frequently in sentences"
            }
        
        return {"detected": False}
    
    def _validate_seo_metadata(self, seo_metadata: Dict[str, str], topic: str) -> Dict[str, any]:
        """Validate SEO metadata (title tag and meta description)."""
        issues = []
        
        title_tag = seo_metadata.get("title_tag", "")
        meta_description = seo_metadata.get("meta_description", "")
        
        # Validate title tag
        if not title_tag:
            issues.append("Title tag is missing")
        elif len(title_tag) > 60:
            issues.append(f"Title tag is too long ({len(title_tag)} characters, max 60)")
        elif len(title_tag) < 30:
            issues.append(f"Title tag is too short ({len(title_tag)} characters, recommended 30-60)")
        
        # Validate meta description
        if not meta_description:
            issues.append("Meta description is missing")
        elif len(meta_description) > 160:
            issues.append(f"Meta description is too long ({len(meta_description)} characters, max 160)")
        elif len(meta_description) < 120:
            issues.append(f"Meta description is too short ({len(meta_description)} characters, recommended 120-160)")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues
        }

