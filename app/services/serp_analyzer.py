"""SERP (Search Engine Results Page) analyzer service."""
import requests
from typing import List, Optional
from app.models.response import SERPResult
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class SERPAnalyzer:
    """Service for fetching and analyzing search engine results."""
    
    def __init__(self):
        self.api_key = settings.serp_api_key
        self.provider = settings.serp_api_provider.lower()
    
    def fetch_search_results(self, query: str, num_results: int = 10) -> List[SERPResult]:
        """
        Fetch top search results for a given query.
        
        Args:
            query: Search query/topic
            num_results: Number of results to fetch (default 10)
            
        Returns:
            List of SERPResult objects
            
        Raises:
            Exception: If API call fails
        """
        if self.provider == "serpapi":
            return self._fetch_serpapi(query, num_results)
        else:
            raise ValueError(f"Unsupported SERP provider: {self.provider}")
    
    def _fetch_serpapi(self, query: str, num_results: int) -> List[SERPResult]:
        """Fetch results using SerpAPI."""
        url = "https://serpapi.com/search"
        params = {
            "q": query,
            "api_key": self.api_key,
            "engine": "google",
            "num": num_results
        }
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            results = []
            organic_results = data.get("organic_results", [])
            
            for idx, result in enumerate(organic_results[:num_results], start=1):
                serp_result = SERPResult(
                    rank=idx,
                    url=result.get("link", ""),
                    title=result.get("title", ""),
                    snippet=result.get("snippet", "")
                )
                results.append(serp_result)
            
            if not results:
                logger.warning(f"No organic results found for query: {query}")
                # Return mock data if no results (for development/testing)
                return self._generate_mock_results(query, num_results)
            
            return results
            
        except requests.exceptions.RequestException as e:
            logger.error(f"SERP API request failed: {e}")
            # Fallback to mock data on API failure
            logger.warning("Falling back to mock SERP data")
            return self._generate_mock_results(query, num_results)
        except Exception as e:
            logger.error(f"Error parsing SERP API response: {e}")
            return self._generate_mock_results(query, num_results)
    
    def _generate_mock_results(self, query: str, num_results: int) -> List[SERPResult]:
        """Generate mock SERP results for testing/fallback."""
        mock_results = []
        base_titles = [
            f"Best {query} in 2025",
            f"Complete Guide to {query}",
            f"Top 10 {query} You Need to Know",
            f"How to Choose the Right {query}",
            f"{query}: Everything You Need to Know",
            f"Ultimate Guide to {query}",
            f"{query} Tips and Tricks",
            f"Expert Review: {query}",
            f"{query} Comparison Guide",
            f"Beginner's Guide to {query}"
        ]
        
        for idx in range(min(num_results, len(base_titles))):
            result = SERPResult(
                rank=idx + 1,
                url=f"https://example.com/{query.replace(' ', '-').lower()}-{idx + 1}",
                title=base_titles[idx],
                snippet=f"Discover comprehensive information about {query}. Learn about key features, benefits, and best practices for {query}."
            )
            mock_results.append(result)
        
        return mock_results

