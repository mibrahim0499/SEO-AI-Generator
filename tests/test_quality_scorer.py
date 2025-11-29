"""Tests for quality scorer service."""
import pytest
from app.services.quality_scorer import QualityScorer


def test_score_readability():
    """Test readability scoring."""
    scorer = QualityScorer()
    
    # Good readability text (15-20 words per sentence)
    good_text = "This is a sentence with about fifteen words in it. Another sentence follows with similar length. The text flows naturally."
    
    score, feedback = scorer._score_readability(good_text)
    assert 0 <= score <= 25
    assert isinstance(feedback, list)
    
    # Poor readability (very short sentences)
    poor_text = "Short. Very short. Too short. Not good."
    
    score, feedback = scorer._score_readability(poor_text)
    assert score < 25
    assert len(feedback) > 0


def test_score_content_depth():
    """Test content depth scoring."""
    scorer = QualityScorer()
    
    text = "This article covers productivity tools. For example, we discuss task management. Specifically, tools like Trello and Asana. Including features such as collaboration."
    topic = "productivity tools"
    themes_data = {
        "subtopics": ["task management", "collaboration", "project management"]
    }
    
    score, feedback = scorer._score_content_depth(text, topic, themes_data)
    assert 0 <= score <= 25
    assert isinstance(feedback, list)


def test_score_engagement():
    """Test engagement scoring."""
    scorer = QualityScorer()
    
    # Engaging text with questions and variety
    engaging_text = "What makes a good tool? It should be easy to use. Moreover, it needs collaboration features. Additionally, it must integrate well."
    
    score, feedback = scorer._score_engagement(engaging_text)
    assert 0 <= score <= 25


def test_score_natural_language():
    """Test natural language scoring."""
    scorer = QualityScorer()
    
    # Natural text
    natural_text = "Productivity tools help teams work better. They provide features that streamline workflows. Many teams use them daily."
    
    score, feedback = scorer._score_natural_language(natural_text)
    assert 0 <= score <= 25
    
    # AI-like text with patterns
    ai_text = "In conclusion, this article has covered productivity tools. To summarize, they are important. As we have seen, they help teams."
    
    score, feedback = scorer._score_natural_language(ai_text)
    assert score < 25
    assert len(feedback) > 0


def test_score_article():
    """Test complete article scoring."""
    scorer = QualityScorer()
    
    article_content = """
    <h1>Productivity Tools</h1>
    <p>Productivity tools help teams work better. They provide features that streamline workflows.</p>
    <p>For example, task management tools like Trello help organize work. Specifically, they use boards and cards.</p>
    <p>Many teams use these tools daily. They improve collaboration and efficiency.</p>
    """
    
    topic = "productivity tools"
    themes_data = {
        "subtopics": ["task management", "collaboration"]
    }
    seo_validation = {
        "is_valid": True
    }
    
    result = scorer.score_article(article_content, topic, themes_data, seo_validation)
    
    assert "quality_score" in result
    assert 0 <= result["quality_score"] <= 100
    assert "scores" in result
    assert "feedback" in result
    assert "needs_revision" in result
    assert isinstance(result["needs_revision"], bool)

