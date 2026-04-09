"""
arXiv API service for fetching papers

This service handles interaction with the arXiv API to search and retrieve papers.
"""

from __future__ import annotations

import asyncio
import logging
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from urllib.parse import quote

import aiohttp
import feedparser

from ..config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class ArxivAPIError(Exception):
    """Custom exception for arXiv API errors"""
    pass


class ArxivService:
    """Service for interacting with arXiv API"""

    def __init__(self):
        self.base_url = "http://export.arxiv.org/api/query"
        self.delay = settings.arxiv_delay_seconds
        self.max_results = settings.arxiv_max_results

    async def search_papers(
        self,
        keywords: List[str],
        categories: Optional[List[str]] = None,
        max_results: Optional[int] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None
    ) -> List[Dict]:
        """
        Search for papers using keywords and optional filters

        Args:
            keywords: List of search keywords
            categories: Optional list of arXiv categories (e.g., ['cs.AI', 'cs.CL'])
            max_results: Maximum number of results to return
            date_from: Search papers from this date
            date_to: Search papers until this date

        Returns:
            List of paper dictionaries

        Raises:
            ArxivAPIError: If the API request fails
        """
        if max_results is None:
            max_results = self.max_results

        try:
            # Build search query
            query_parts = []

            # Add keyword searches
            if keywords:
                keyword_queries = []
                for keyword in keywords:
                    # Search in title, abstract, and comments
                    keyword_query = f'(ti:"{keyword}" OR abs:"{keyword}")'
                    keyword_queries.append(keyword_query)
                query_parts.append(f"({' OR '.join(keyword_queries)})")

            # Add category filters
            if categories:
                cat_queries = [f'cat:{cat}' for cat in categories]
                query_parts.append(f"({' OR '.join(cat_queries)})")

            # Combine query parts
            search_query = ' AND '.join(query_parts) if query_parts else 'all'

            # Add date filtering if specified
            if date_from or date_to:
                # arXiv uses submittedDate format: YYYYMMDDHHMMSS
                if date_from:
                    date_str = date_from.strftime('%Y%m%d0000')
                    search_query += f' AND submittedDate:[{date_str} TO *]'
                if date_to:
                    date_str = date_to.strftime('%Y%m%d2359')
                    search_query += f' AND submittedDate:[* TO {date_str}]'

            logger.info(f"Searching arXiv with query: {search_query}")

            # Make API request
            params = {
                'search_query': search_query,
                'start': 0,
                'max_results': max_results,
                'sortBy': 'submittedDate',
                'sortOrder': 'descending'
            }

            papers = await self._fetch_papers(params)
            logger.info(f"Retrieved {len(papers)} papers from arXiv")

            return papers

        except Exception as e:
            logger.error(f"Error searching arXiv: {e}")
            raise ArxivAPIError(f"Failed to search arXiv: {str(e)}")

    async def get_recent_papers(
        self,
        days: int = 1,
        categories: Optional[List[str]] = None,
        max_results: Optional[int] = None
    ) -> List[Dict]:
        """
        Get recent papers from the last N days

        Args:
            days: Number of days to look back
            categories: Optional list of arXiv categories
            max_results: Maximum number of results

        Returns:
            List of recent papers
        """
        date_from = datetime.now() - timedelta(days=days)
        return await self.search_papers(
            keywords=[],
            categories=categories,
            max_results=max_results,
            date_from=date_from
        )

    async def get_paper_by_id(self, arxiv_id: str) -> Optional[Dict]:
        """
        Get a specific paper by its arXiv ID

        Args:
            arxiv_id: The arXiv ID (e.g., '1706.03762' or 'cs.AI/0001001')

        Returns:
            Paper dictionary or None if not found
        """
        try:
            params = {
                'id_list': arxiv_id,
                'max_results': 1
            }

            papers = await self._fetch_papers(params)
            return papers[0] if papers else None

        except Exception as e:
            logger.error(f"Error fetching paper {arxiv_id}: {e}")
            return None

    async def _fetch_papers(self, params: Dict) -> List[Dict]:
        """
        Internal method to fetch papers from arXiv API

        Args:
            params: Query parameters for the API request

        Returns:
            List of parsed paper dictionaries
        """
        async with aiohttp.ClientSession() as session:
            try:
                # Add delay to respect arXiv rate limits
                await asyncio.sleep(self.delay)

                async with session.get(self.base_url, params=params) as response:
                    if response.status != 200:
                        raise ArxivAPIError(f"HTTP {response.status}: {await response.text()}")

                    content = await response.text()
                    return self._parse_arxiv_response(content)

            except aiohttp.ClientError as e:
                raise ArxivAPIError(f"Network error: {str(e)}")

    def _parse_arxiv_response(self, xml_content: str) -> List[Dict]:
        """
        Parse arXiv API XML response into paper dictionaries

        Args:
            xml_content: XML response from arXiv API

        Returns:
            List of parsed paper dictionaries
        """
        papers = []

        try:
            # Use feedparser which handles arXiv's Atom format well
            feed = feedparser.parse(xml_content)

            for entry in feed.entries:
                paper = self._parse_paper_entry(entry)
                if paper:
                    papers.append(paper)

        except Exception as e:
            logger.error(f"Error parsing arXiv response: {e}")
            raise ArxivAPIError(f"Failed to parse arXiv response: {str(e)}")

        return papers

    def _parse_paper_entry(self, entry) -> Optional[Dict]:
        """
        Parse a single paper entry from the feed

        Args:
            entry: feedparser entry object

        Returns:
            Paper dictionary or None if parsing fails
        """
        try:
            # Extract arXiv ID from the URL
            arxiv_id = entry.id.split('/')[-1]

            # Parse authors
            authors = []
            if hasattr(entry, 'authors'):
                authors = [author.name for author in entry.authors]
            elif hasattr(entry, 'author'):
                authors = [entry.author]

            # Parse categories
            categories = []
            if hasattr(entry, 'tags'):
                categories = [tag.term for tag in entry.tags]

            # Parse dates
            published_date = None
            updated_date = None

            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                published_date = datetime(*entry.published_parsed[:6])

            if hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                updated_date = datetime(*entry.updated_parsed[:6])

            # Extract DOI if available
            doi = None
            if hasattr(entry, 'arxiv_doi'):
                doi = entry.arxiv_doi

            # Extract PDF URL
            pdf_url = None
            if hasattr(entry, 'links'):
                for link in entry.links:
                    if link.get('type') == 'application/pdf':
                        pdf_url = link.href
                        break

            # Get comment if available
            comment = getattr(entry, 'arxiv_comment', None)

            paper = {
                'arxiv_id': arxiv_id,
                'title': entry.title,
                'abstract': entry.summary,
                'authors': authors,
                'categories': categories,
                'published_date': published_date,
                'updated_date': updated_date,
                'pdf_url': pdf_url,
                'doi': doi,
                'comment': comment
            }

            return paper

        except Exception as e:
            logger.warning(f"Failed to parse paper entry: {e}")
            return None

    def get_category_names(self) -> Dict[str, str]:
        """
        Get mapping of arXiv category codes to human-readable names

        Returns:
            Dictionary mapping category codes to names
        """
        return {
            # Computer Science
            'cs.AI': 'Artificial Intelligence',
            'cs.CL': 'Computation and Language',
            'cs.CV': 'Computer Vision and Pattern Recognition',
            'cs.LG': 'Machine Learning',
            'cs.NE': 'Neural and Evolutionary Computing',
            'cs.RO': 'Robotics',
            'cs.IR': 'Information Retrieval',
            'cs.HC': 'Human-Computer Interaction',
            'cs.DB': 'Databases',
            'cs.DC': 'Distributed, Parallel, and Cluster Computing',
            'cs.CR': 'Cryptography and Security',
            'cs.SE': 'Software Engineering',

            # Mathematics
            'math.ST': 'Statistics Theory',
            'math.PR': 'Probability',
            'math.OC': 'Optimization and Control',
            'math.NA': 'Numerical Analysis',

            # Statistics
            'stat.ML': 'Machine Learning (Statistics)',
            'stat.AP': 'Applications',
            'stat.CO': 'Computation',
            'stat.ME': 'Methodology',

            # Physics
            'physics.data-an': 'Data Analysis, Statistics and Probability',
            'physics.comp-ph': 'Computational Physics',

            # Economics
            'econ.EM': 'Econometrics',
            'econ.TH': 'Theoretical Economics',

            # Quantitative Biology
            'q-bio.QM': 'Quantitative Methods',
            'q-bio.NC': 'Neurons and Cognition',

            # Quantitative Finance
            'q-fin.CP': 'Computational Finance',
            'q-fin.ST': 'Statistical Finance',
        }