"""
Test Claude CLI integration

This script tests the Claude CLI service to ensure it works correctly.
"""

import asyncio
import sys
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.claude import ClaudeCliService


async def test_claude_cli_integration():
    """Test Claude CLI integration functions"""
    print("Testing Claude CLI Integration...")
    print("=" * 50)

    claude_service = ClaudeCliService()

    # Test 1: Generate keywords
    print("\n1. Testing keyword generation...")
    try:
        topic = "machine learning for natural language processing"
        keywords = await claude_service.generate_keywords(topic, num_keywords=5)
        print(f"   Topic: {topic}")
        print(f"   Generated keywords: {keywords}")
        print("   ✅ Keyword generation test PASSED")
    except Exception as e:
        print(f"   ❌ Keyword generation test FAILED: {e}")

    # Test 2: Paper summarization
    print("\n2. Testing paper summarization...")
    try:
        title = "Attention Is All You Need"
        abstract = "The dominant sequence transduction models are based on complex recurrent or convolutional neural networks in an encoder-decoder configuration. The best performing models also connect the encoder and decoder through an attention mechanism. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely."
        authors = ["Ashish Vaswani", "Noam Shazeer", "Niki Parmar"]
        categories = ["cs.CL", "cs.AI"]

        summary = await claude_service.summarize_paper(title, abstract, authors, categories)
        print(f"   Title: {title}")
        print(f"   Summary keys: {list(summary.keys())}")
        print(f"   Summary preview: {summary.get('summary', '')[:100]}...")
        print("   ✅ Paper summarization test PASSED")
    except Exception as e:
        print(f"   ❌ Paper summarization test FAILED: {e}")

    # Test 3: Weekly report generation
    print("\n3. Testing weekly report generation...")
    try:
        mock_papers = [
            {
                "title": "Test Paper 1",
                "summary": "这是一篇关于机器学习的测试论文"
            },
            {
                "title": "Test Paper 2",
                "summary": "这是一篇关于深度学习的测试论文"
            }
        ]
        user_topics = ["机器学习", "自然语言处理"]
        date_range = "2024-01-01 to 2024-01-07"

        report = await claude_service.generate_weekly_report(mock_papers, user_topics, date_range)
        print(f"   Date range: {date_range}")
        print(f"   Report keys: {list(report.keys())}")
        print(f"   Report title: {report.get('title', '')}")
        print("   ✅ Weekly report generation test PASSED")
    except Exception as e:
        print(f"   ❌ Weekly report generation test FAILED: {e}")

    print("\n" + "=" * 50)
    print("Claude CLI integration tests completed!")


if __name__ == "__main__":
    asyncio.run(test_claude_cli_integration())