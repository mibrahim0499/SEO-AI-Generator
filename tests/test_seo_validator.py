"""Tests for SEO validator service."""
import pytest
from app.services.seo_validator import SEOValidator


def test_word_count_validation():
    """Test word count validation."""
    validator = SEOValidator()
    
    # Valid word count (within 10% tolerance)
    result = validator._validate_word_count(1500, 1500)
    assert result["valid"] is True
    
    # Too few words
    result = validator._validate_word_count(1200, 1500)
    assert result["valid"] is False
    assert "below" in result["issue"].lower()
    
    # Too many words
    result = validator._validate_word_count(1800, 1500)
    assert result["valid"] is False
    assert "exceeds" in result["issue"].lower()


def test_heading_structure_validation():
    """Test heading structure validation."""
    validator = SEOValidator()
    
    # Valid structure
    html = """
    <h1>Main Title</h1>
    <h2>Section 1</h2>
    <h3>Subsection 1.1</h3>
    <h2>Section 2</h2>
    <h3>Subsection 2.1</h3>
    """
    result = validator._validate_heading_structure(html)
    assert result["valid"] is True
    assert result["h1_count"] == 1
    assert result["h2_count"] == 2
    assert result["h3_count"] == 2
    
    # Missing H1
    html = "<h2>Section</h2>"
    result = validator._validate_heading_structure(html)
    assert result["valid"] is False
    assert "missing h1" in result["issues"][0].lower()
    
    # Multiple H1s
    html = "<h1>Title 1</h1><h1>Title 2</h1>"
    result = validator._validate_heading_structure(html)
    assert result["valid"] is False
    assert "multiple" in result["issues"][0].lower()


def test_keyword_placement_validation():
    """Test keyword placement validation."""
    validator = SEOValidator()
    
    topic = "productivity tools"
    html = f'<h1>{topic.title()}</h1><p>This article discusses {topic} in detail.</p>'
    text = f"This article discusses {topic} in detail."
    metadata = {"title_tag": f"Best {topic.title()}", "meta_description": f"Learn about {topic}"}
    
    result = validator._validate_keyword_placement(html, text, topic, metadata)
    assert result["valid"] is True
    
    # Missing keyword in H1
    html = "<h1>Different Title</h1><p>Content here.</p>"
    result = validator._validate_keyword_placement(html, "Content here.", topic, metadata)
    assert result["valid"] is False


def test_keyword_density_validation():
    """Test keyword density validation."""
    validator = SEOValidator()
    
    topic = "tools"
    # Create text with ~1.5% keyword density (15 occurrences in 1000 words)
    words = ["word"] * 985 + [topic] * 15
    text = " ".join(words)
    
    result = validator._validate_keyword_density(text, topic)
    assert result["valid"] is True
    assert 1.0 <= result["density"] <= 2.0
    
    # Too low density
    words = ["word"] * 999 + [topic] * 1
    text = " ".join(words)
    result = validator._validate_keyword_density(text, topic)
    assert result["valid"] is False


def test_extract_text():
    """Test HTML text extraction."""
    validator = SEOValidator()
    
    html = "<h1>Title</h1><p>Paragraph one.</p><p>Paragraph two.</p>"
    text = validator._extract_text(html)
    
    assert "Title" in text
    assert "Paragraph one" in text
    assert "Paragraph two" in text
    assert "<h1>" not in text
    assert "<p>" not in text

