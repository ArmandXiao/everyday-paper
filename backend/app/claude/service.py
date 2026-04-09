"""
Claude CLI integration service

This service uses subprocess to call Claude CLI commands instead of the Claude API.
This provides local execution, cost efficiency, and privacy benefits.
"""

from __future__ import annotations

import asyncio
import json
import logging
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class ClaudeCliError(Exception):
    """Custom exception for Claude CLI errors"""
    pass


class ClaudeCliService:
    """Service for interacting with Claude CLI"""

    def __init__(self):
        self.command = settings.claude_cli_command
        self.timeout = settings.claude_cli_timeout

    async def _run_claude_command(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Run a Claude CLI command with the given prompt

        Args:
            prompt: The user prompt to send to Claude
            system_prompt: Optional system prompt
            model: Optional model to use (sonnet, haiku, etc.)
            **kwargs: Additional arguments for claude command

        Returns:
            The response from Claude CLI

        Raises:
            ClaudeCliError: If the command fails
        """
        try:
            # Build command arguments
            cmd = [self.command]

            if model:
                cmd.extend(["--model", model])

            # Use temporary file for longer prompts to avoid command line limits
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
                f.write(prompt)
                prompt_file = f.name

            try:
                # Add system prompt if provided
                if system_prompt:
                    cmd.extend(["--system", system_prompt])

                # Add prompt file
                cmd.extend(["--file", prompt_file])

                # Run command asynchronously
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    **kwargs
                )

                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=self.timeout
                )

                if process.returncode != 0:
                    error_msg = stderr.decode() if stderr else "Unknown error"
                    logger.error(f"Claude CLI command failed: {error_msg}")
                    raise ClaudeCliError(f"Claude CLI error: {error_msg}")

                return stdout.decode().strip()

            finally:
                # Clean up temporary file
                Path(prompt_file).unlink()

        except asyncio.TimeoutError:
            logger.error("Claude CLI command timed out")
            raise ClaudeCliError("Claude CLI command timed out")
        except Exception as e:
            logger.error(f"Error running Claude CLI command: {e}")
            raise ClaudeCliError(f"Failed to run Claude CLI: {str(e)}")

    async def generate_keywords(self, topic: str, num_keywords: int = 7) -> List[str]:
        """
        Generate academic keywords for a research topic

        Args:
            topic: The research topic
            num_keywords: Number of keywords to generate (default: 7)

        Returns:
            List of generated keywords
        """
        system_prompt = """You are an academic research assistant. Generate relevant academic keywords that would be effective for searching arXiv papers.

Return ONLY a JSON array of keywords, no additional text or explanation."""

        prompt = f"""Generate {num_keywords} specific, technical academic keywords for searching recent papers on this topic: "{topic}"

Requirements:
- Use precise academic terminology
- Include both broad and specific terms
- Consider synonyms and related concepts
- Focus on keywords that would appear in paper titles and abstracts

Return the result as a JSON array of strings."""

        try:
            response = await self._run_claude_command(
                prompt,
                system_prompt=system_prompt,
                model="sonnet"
            )

            # Parse JSON response
            keywords = json.loads(response)
            if isinstance(keywords, list) and all(isinstance(k, str) for k in keywords):
                logger.info(f"Generated {len(keywords)} keywords for topic: {topic}")
                return keywords[:num_keywords]  # Ensure we don't exceed requested number
            else:
                logger.warning(f"Invalid keywords format from Claude: {response}")
                # Fallback: try to extract keywords from text
                return self._extract_keywords_fallback(response, num_keywords)

        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse keywords JSON: {e}")
            return self._extract_keywords_fallback(response, num_keywords)

    async def summarize_paper(
        self,
        title: str,
        abstract: str,
        authors: List[str],
        categories: List[str]
    ) -> Dict[str, Any]:
        """
        Generate a Chinese summary and analysis of a paper

        Args:
            title: Paper title
            abstract: Paper abstract
            authors: List of authors
            categories: Paper categories

        Returns:
            Dictionary with summary, key_points, significance, and relevance_score
        """
        system_prompt = """你是一个学术论文分析专家。请为给定的论文生成中文摘要和分析。

返回格式必须是有效的JSON，包含以下字段：
- summary: 论文的中文摘要（200-300字）
- key_points: 关键要点列表（3-5个要点）
- methodology: 研究方法简述
- significance: 学术意义和贡献
- relevance_score: 相关度评分（1-10，10为最高）"""

        authors_str = ", ".join(authors)
        categories_str = ", ".join(categories)

        prompt = f"""请分析以下学术论文：

标题: {title}
作者: {authors_str}
分类: {categories_str}
摘要: {abstract}

请生成包含以下内容的中文分析：
1. 论文的中文摘要（200-300字，用通俗易懂的语言解释）
2. 关键技术要点（3-5个）
3. 研究方法简述
4. 学术意义和潜在应用价值
5. 与当前研究热点的相关度评分（1-10分）

返回结果必须是有效的JSON格式。"""

        try:
            response = await self._run_claude_command(
                prompt,
                system_prompt=system_prompt,
                model="sonnet"
            )

            # Parse JSON response
            summary_data = json.loads(response)

            # Validate required fields
            required_fields = ['summary', 'key_points', 'methodology', 'significance', 'relevance_score']
            if all(field in summary_data for field in required_fields):
                logger.info(f"Generated summary for paper: {title[:50]}...")
                return summary_data
            else:
                logger.warning(f"Missing fields in summary response: {summary_data}")
                return self._create_fallback_summary(title, abstract)

        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse summary JSON: {e}")
            return self._create_fallback_summary(title, abstract)

    async def generate_weekly_report(
        self,
        papers: List[Dict[str, Any]],
        user_topics: List[str],
        date_range: str
    ) -> Dict[str, Any]:
        """
        Generate a weekly research report based on collected papers

        Args:
            papers: List of paper data with summaries
            user_topics: User's research topics
            date_range: Date range for the report (e.g., "2024-01-01 to 2024-01-07")

        Returns:
            Dictionary with report content
        """
        system_prompt = """你是一个学术研究助手。根据本周收集的论文，生成一份详细的中文研究周报。

返回格式必须是有效的JSON，包含：
- title: 周报标题
- summary: 本周概述
- trending_topics: 热门研究话题列表
- notable_papers: 重点论文推荐（最多5篇）
- insights: 研究趋势洞察
- recommendations: 下周关注建议"""

        topics_str = ", ".join(user_topics)
        papers_summary = []

        for paper in papers[:20]:  # Limit to top 20 papers
            paper_info = f"- {paper.get('title', 'Unknown')}\n  摘要: {paper.get('summary', 'No summary')[:100]}..."
            papers_summary.append(paper_info)

        papers_text = "\n".join(papers_summary)

        prompt = f"""生成本周学术论文研究报告（{date_range}）

用户关注的研究领域: {topics_str}

本周收集的论文：
{papers_text}

请生成包含以下内容的中文周报：
1. 本周概述（100-150字）
2. 热门研究话题（5-7个话题）
3. 重点推荐论文（最多5篇，包含标题、关键贡献、推荐理由）
4. 研究趋势洞察（分析技术发展方向）
5. 下周关注建议（给出具体的研究方向建议）

返回结果必须是有效的JSON格式。"""

        try:
            response = await self._run_claude_command(
                prompt,
                system_prompt=system_prompt,
                model="sonnet"
            )

            report_data = json.loads(response)
            logger.info(f"Generated weekly report for {date_range}")
            return report_data

        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse weekly report JSON: {e}")
            return self._create_fallback_report(date_range, len(papers))

    def _extract_keywords_fallback(self, text: str, num_keywords: int) -> List[str]:
        """Fallback method to extract keywords from text response"""
        # Simple extraction - look for quoted words or comma-separated terms
        import re

        # Try to find quoted terms
        quoted = re.findall(r'"([^"]*)"', text)
        if quoted and len(quoted) >= num_keywords // 2:
            return quoted[:num_keywords]

        # Fallback to simple splitting
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        keywords = []

        for line in lines:
            if ',' in line:
                words = [w.strip().strip('"-.,') for w in line.split(',')]
                keywords.extend([w for w in words if w and len(w) > 2])
            elif line and len(line.split()) <= 3:  # Likely a keyword phrase
                keywords.append(line.strip('"-.,'))

        return keywords[:num_keywords] if keywords else [f"keyword{i}" for i in range(num_keywords)]

    def _create_fallback_summary(self, title: str, abstract: str) -> Dict[str, Any]:
        """Create a basic fallback summary when parsing fails"""
        return {
            "summary": f"论文《{title}》的摘要：{abstract[:200]}...",
            "key_points": ["待分析", "需要进一步处理"],
            "methodology": "待确定",
            "significance": "需要详细分析",
            "relevance_score": 5
        }

    def _create_fallback_report(self, date_range: str, paper_count: int) -> Dict[str, Any]:
        """Create a basic fallback report when generation fails"""
        return {
            "title": f"学术论文周报 ({date_range})",
            "summary": f"本周共收集了{paper_count}篇论文，涵盖多个研究领域。",
            "trending_topics": ["人工智能", "机器学习", "深度学习"],
            "notable_papers": [],
            "insights": "需要进一步分析本周的研究趋势。",
            "recommendations": "建议关注最新的研究动向和技术发展。"
        }