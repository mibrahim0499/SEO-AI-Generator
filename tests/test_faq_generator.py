"""Tests for FAQ generator service."""
import pytest
from app.services.faq_generator import FAQGenerator
from app.models.response import SERPResult


def test_extract_questions_from_serp():
    """Test extracting questions from SERP results."""
    generator = FAQGenerator()
    
    serp_results = [
        SERPResult(
            rank=1,
            url="https://example.com",
            title="What are the best productivity tools?",
            snippet="Discover what productivity tools work best for remote teams..."
        ),
        SERPResult(
            rank=2,
            url="https://example.com",
            title="How to choose productivity tools",
            snippet="Learn how to choose the right tools for your team."
        ),
        SERPResult(
            rank=3,
            url="https://example.com",
            title="Productivity Tools Guide",
            snippet="Why do teams need productivity tools? Here's everything you need to know."
        )
    ]
    
    questions = generator.extract_questions_from_serp(serp_results)
    
    assert len(questions) > 0
    assert any("what" in q.lower() or "how" in q.lower() or "why" in q.lower() for q in questions)


def test_extract_questions_no_questions():
    """Test extraction when no questions are found."""
    generator = FAQGenerator()
    
    serp_results = [
        SERPResult(
            rank=1,
            url="https://example.com",
            title="Productivity Tools Guide",
            snippet="This guide covers productivity tools for teams."
        )
    ]
    
    questions = generator.extract_questions_from_serp(serp_results)
    # Should return empty list or handle gracefully
    assert isinstance(questions, list)


def test_format_faq_html():
    """Test formatting FAQ items as HTML."""
    generator = FAQGenerator()
    
    faq_items = [
        {"question": "What is X?", "answer": "X is a tool."},
        {"question": "How does X work?", "answer": "X works by..."}
    ]
    
    html = generator.format_faq_html(faq_items)
    
    assert "<h2>Frequently Asked Questions</h2>" in html
    assert "What is X?" in html
    assert "X is a tool." in html
    assert "How does X work?" in html


def test_format_faq_html_empty():
    """Test formatting empty FAQ list."""
    generator = FAQGenerator()
    
    html = generator.format_faq_html([])
    assert html == ""

