"""Article generation orchestrator that coordinates all services."""
import asyncio
from typing import Dict, Any, Optional
from app.models.request import ArticleRequest
from app.models.response import ArticleResponse, SERPResult, KeywordAnalysis, SEOMetadata
from app.services.serp_analyzer import SERPAnalyzer
from app.services.topic_extractor import TopicExtractor
from app.services.outline_generator import OutlineGenerator
from app.services.article_generator import ArticleGenerator
from app.services.seo_validator import SEOValidator
from app.services.link_strategist import LinkStrategist
from app.services.faq_generator import FAQGenerator
from app.services.quality_scorer import QualityScorer
from app.models.response import FAQItem
import logging

logger = logging.getLogger(__name__)


class ArticleOrchestrator:
    """Orchestrates the complete article generation process."""
    
    def __init__(self, job_manager=None):
        self.serp_analyzer = SERPAnalyzer()
        self.topic_extractor = TopicExtractor()
        self.outline_generator = OutlineGenerator()
        self.article_generator = ArticleGenerator()
        self.seo_validator = SEOValidator()
        self.link_strategist = LinkStrategist()
        self.faq_generator = FAQGenerator()
        self.quality_scorer = QualityScorer()
        self.job_manager = job_manager  # Optional, for state saving
    
    def _save_state(self, job_id: Optional[str], step: str, state: Dict[str, Any]) -> None:
        """Save intermediate state if job_manager is available."""
        if self.job_manager and job_id:
            # Convert SERPResult objects to dicts for JSON serialization
            serializable_state = {}
            for key, value in state.items():
                if isinstance(value, list) and value and isinstance(value[0], SERPResult):
                    serializable_state[key] = [r.model_dump() for r in value]
                elif hasattr(value, 'model_dump'):
                    serializable_state[key] = value.model_dump()
                else:
                    serializable_state[key] = value
            
            self.job_manager.save_intermediate_state(job_id, step, serializable_state)
            logger.debug(f"Saved state at step {step} for job {job_id}")
    
    async def generate_article(
        self,
        request: ArticleRequest,
        job_id: Optional[str] = None
    ) -> ArticleResponse:
        """
        Generate a complete SEO-optimized article.
        
        Args:
            request: Article generation request
            job_id: Optional job ID for state saving
            
        Returns:
            Complete ArticleResponse with all required fields
        """
        # Check for existing state to resume from
        if job_id and self.job_manager:
            state = self.job_manager.get_intermediate_state(job_id)
            if state:
                logger.info(f"Resuming job {job_id} from step {state.get('current_step')}")
                return await self.resume_from_state(request, job_id, state)
        
        try:
            # Step 1: Fetch SERP results
            logger.info(f"Fetching SERP results for topic: {request.topic}")
            serp_results = self.serp_analyzer.fetch_search_results(request.topic)
            self._save_state(job_id, "serp_analysis", {"serp_results": serp_results})
            
            # Step 2: Extract themes and topics
            logger.info("Extracting themes and topics from SERP results")
            themes_data = self.topic_extractor.extract_themes(serp_results)
            self._save_state(job_id, "topic_extraction", {
                "serp_results": serp_results,
                "themes_data": themes_data
            })
            
            # Step 3: Generate outline
            logger.info("Generating article outline")
            outline = self.outline_generator.generate_outline(
                request.topic,
                serp_results,
                themes_data,
                request.target_word_count
            )
            self._save_state(job_id, "outline_generation", {
                "serp_results": serp_results,
                "themes_data": themes_data,
                "outline": outline
            })
            
            # Step 4: Generate article content
            logger.info("Generating article content")
            article_content = self.article_generator.generate_article(
                request.topic,
                outline,
                serp_results,
                themes_data,
                request.target_word_count,
                request.language
            )
            
            # Step 4.5: Quality scoring and revision
            logger.info("Scoring article quality")
            validation_results = self.seo_validator.validate_article(
                article_content,
                request.topic,
                request.target_word_count,
                {}  # Will be filled after metadata generation
            )
            
            quality_result = self.quality_scorer.score_article(
                article_content,
                request.topic,
                themes_data,
                validation_results
            )
            
            revision_count = 0
            if quality_result["needs_revision"] and revision_count < 2:
                logger.info(f"Article quality score: {quality_result['quality_score']}, triggering revision")
                article_content = self.article_generator.revise_article(
                    article_content,
                    request.topic,
                    outline,
                    quality_result["feedback"],
                    revision_count
                )
                revision_count += 1
                
                # Re-score after revision
                validation_results = self.seo_validator.validate_article(
                    article_content,
                    request.topic,
                    request.target_word_count,
                    {}
                )
                quality_result = self.quality_scorer.score_article(
                    article_content,
                    request.topic,
                    themes_data,
                    validation_results
                )
            
            self._save_state(job_id, "article_generation", {
                "serp_results": serp_results,
                "themes_data": themes_data,
                "outline": outline,
                "article_content": article_content
            })
            
            # Step 5: Generate SEO metadata
            logger.info("Generating SEO metadata")
            seo_metadata_dict = self.article_generator.generate_seo_metadata(
                request.topic,
                article_content
            )
            seo_metadata = SEOMetadata(**seo_metadata_dict)
            
            # Step 6: Validate SEO requirements (re-validate with metadata)
            logger.info("Validating SEO requirements")
            validation_results = self.seo_validator.validate_article(
                article_content,
                request.topic,
                request.target_word_count,
                seo_metadata_dict
            )
            
            if not validation_results["is_valid"]:
                logger.warning(f"SEO validation found issues: {validation_results['issues']}")
                # Continue anyway, but log the issues
            
            # Update quality score with final SEO validation
            if not quality_result.get("quality_score"):
                quality_result = self.quality_scorer.score_article(
                    article_content,
                    request.topic,
                    themes_data,
                    validation_results
                )
            
            # Step 7: Generate linking strategy
            logger.info("Generating linking strategy")
            internal_links = self.link_strategist.generate_internal_links(
                request.topic,
                article_content,
                themes_data,
                serp_results
            )
            
            external_references = self.link_strategist.generate_external_references(
                request.topic,
                serp_results,
                article_content
            )
            
            # Step 8: Generate FAQ section
            logger.info("Generating FAQ section")
            questions = self.faq_generator.extract_questions_from_serp(serp_results)
            faq_items = []
            if questions:
                faq_items_data = self.faq_generator.generate_faq_section(
                    request.topic,
                    questions,
                    article_content
                )
                faq_items = [FAQItem(**item) for item in faq_items_data]
            
            # Step 9: Extract keyword analysis
            keyword_analysis = KeywordAnalysis(
                primary_keyword=request.topic,
                secondary_keywords=themes_data.get("subtopics", [])[:5]
            )
            
            # Step 10: Calculate word count
            word_count = len(self._extract_text(article_content).split())
            
            # Build complete response
            response = ArticleResponse(
                article_content=article_content,
                seo_metadata=seo_metadata,
                keyword_analysis=keyword_analysis,
                internal_links=internal_links,
                external_references=external_references,
                word_count=word_count,
                serp_results=serp_results,
                faq_section=faq_items,
                quality_score=quality_result.get("quality_score"),
                revision_count=revision_count,
                quality_feedback=quality_result.get("feedback", [])
            )
            
            logger.info(f"Article generation completed. Word count: {word_count}")
            return response
            
        except Exception as e:
            logger.error(f"Error generating article: {e}", exc_info=True)
            raise
    
    async def resume_from_state(
        self,
        request: ArticleRequest,
        job_id: str,
        state: Dict[str, Any]
    ) -> ArticleResponse:
        """
        Resume article generation from saved intermediate state.
        
        Args:
            request: Original article generation request
            job_id: Job identifier
            state: Saved intermediate state
            
        Returns:
            Complete ArticleResponse
        """
        current_step = state.get("current_step", "")
        logger.info(f"Resuming from step: {current_step}")
        
        try:
            # Reconstruct objects from state
            serp_results = [SERPResult(**r) for r in state.get("serp_results", [])]
            themes_data = state.get("themes_data", {})
            outline = state.get("outline", {})
            article_content = state.get("article_content")
            
            # Resume from the appropriate step
            if current_step == "serp_analysis":
                # Continue from topic extraction
                themes_data = self.topic_extractor.extract_themes(serp_results)
                self._save_state(job_id, "topic_extraction", {
                    "serp_results": serp_results,
                    "themes_data": themes_data
                })
                outline = self.outline_generator.generate_outline(
                    request.topic, serp_results, themes_data, request.target_word_count
                )
                self._save_state(job_id, "outline_generation", {
                    "serp_results": serp_results,
                    "themes_data": themes_data,
                    "outline": outline
                })
                article_content = self.article_generator.generate_article(
                    request.topic, outline, serp_results, themes_data,
                    request.target_word_count, request.language
                )
            elif current_step == "topic_extraction":
                # Continue from outline generation
                outline = self.outline_generator.generate_outline(
                    request.topic, serp_results, themes_data, request.target_word_count
                )
                self._save_state(job_id, "outline_generation", {
                    "serp_results": serp_results,
                    "themes_data": themes_data,
                    "outline": outline
                })
                article_content = self.article_generator.generate_article(
                    request.topic, outline, serp_results, themes_data,
                    request.target_word_count, request.language
                )
            elif current_step == "outline_generation":
                # Continue from article generation
                article_content = self.article_generator.generate_article(
                    request.topic, outline, serp_results, themes_data,
                    request.target_word_count, request.language
                )
            elif current_step == "article_generation" and article_content:
                # Article already generated, continue with metadata
                pass
            else:
                # Unknown step, start from beginning
                logger.warning(f"Unknown step {current_step}, starting from beginning")
                return await self.generate_article(request, job_id)
            
            # Continue with remaining steps (same as normal flow)
            seo_metadata_dict = self.article_generator.generate_seo_metadata(
                request.topic, article_content
            )
            seo_metadata = SEOMetadata(**seo_metadata_dict)
            
            validation_results = self.seo_validator.validate_article(
                article_content, request.topic, request.target_word_count, seo_metadata_dict
            )
            
            internal_links = self.link_strategist.generate_internal_links(
                request.topic, article_content, themes_data, serp_results
            )
            
            external_references = self.link_strategist.generate_external_references(
                request.topic, serp_results, article_content
            )
            
            # Generate FAQ section
            questions = self.faq_generator.extract_questions_from_serp(serp_results)
            faq_items = []
            if questions:
                faq_items_data = self.faq_generator.generate_faq_section(
                    request.topic,
                    questions,
                    article_content
                )
                faq_items = [FAQItem(**item) for item in faq_items_data]
            
            keyword_analysis = KeywordAnalysis(
                primary_keyword=request.topic,
                secondary_keywords=themes_data.get("subtopics", [])[:5]
            )
            
            word_count = len(self._extract_text(article_content).split())
            
            # Score quality for resumed articles
            validation_results = self.seo_validator.validate_article(
                article_content, request.topic, request.target_word_count, seo_metadata_dict
            )
            quality_result = self.quality_scorer.score_article(
                article_content, request.topic, themes_data, validation_results
            )
            
            response = ArticleResponse(
                article_content=article_content,
                seo_metadata=seo_metadata,
                keyword_analysis=keyword_analysis,
                internal_links=internal_links,
                external_references=external_references,
                word_count=word_count,
                serp_results=serp_results,
                faq_section=faq_items,
                quality_score=quality_result.get("quality_score"),
                revision_count=0,  # Resumed articles don't count revisions
                quality_feedback=quality_result.get("feedback", [])
            )
            
            logger.info(f"Resumed article generation completed. Word count: {word_count}")
            return response
            
        except Exception as e:
            logger.error(f"Error resuming article generation: {e}", exc_info=True)
            raise
    
    def _extract_text(self, html_content: str) -> str:
        """Extract plain text from HTML for word counting."""
        import re
        text = re.sub(r'<[^>]+>', ' ', html_content)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

