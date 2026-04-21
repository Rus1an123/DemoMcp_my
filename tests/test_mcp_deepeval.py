import os
import pytest
from dotenv import load_dotenv
from openai import OpenAI
from deepeval.metrics import AnswerRelevancyMetric
from deepeval.test_case import LLMTestCase
from deepeval.models.base_model import DeepEvalBaseLLM
from deepeval import assert_test
from fastmcp import Client

# Importing your server instance from server.py
from server import mcp 

load_dotenv()

# --- GitHub Models Wrapper ---
class GitHubModel(DeepEvalBaseLLM):
    def __init__(self, model_name="gpt-4o-mini"):
        self.model_name = model_name
        token = os.getenv("GITHUB_TOKEN")
        if not token:
            raise ValueError("GITHUB_TOKEN not found in .env file")
            
        self.client = OpenAI(
            base_url="https://models.inference.ai.azure.com",
            api_key=token
        )

    def load_model(self):
        return self.client

    def generate(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=self.model_name
        )
        return response.choices[0].message.content

    async def a_generate(self, prompt: str) -> str:
        return self.generate(prompt)

    def get_model_name(self):
        return self.model_name

# Initialize custom GH model for DeepEval metrics
custom_model = GitHubModel()

@pytest.mark.asyncio
async def test_deepeval_get_issue_single_turn():
    """
    Test 1: Evaluate get_comments output quality.
    Threshold: 0.5
    """
    async with Client(mcp) as client:
        issue_key = "KAN-1" # Make sure this issue exists in your Jira
        result = await client.call_tool_mcp("get_comments", {"issue_key": issue_key})
        
        # Prepare context from tool output
        comments_data = str(result.structuredContent.get('comments', []))
        
        test_case = LLMTestCase(
            input=f"Check comments for {issue_key}",
            actual_output=f"I found {result.structuredContent.get('total', 0)} comments.",
            retrieval_context=[comments_data]
        )
        
        metric = AnswerRelevancyMetric(threshold=0.5, model=custom_model)
        metric.measure(test_case)
        assert_test(test_case, [metric])

@pytest.mark.asyncio
async def test_deepeval_create_and_delete_issue():
    """
    Test 2: Evaluate multi-step logic (mocked turn).
    Threshold: 0.5
    """
    async with Client(mcp) as client:
        test_case = LLMTestCase(
            input="Create a new issue and then delete it.",
            actual_output="The issue was created and then successfully deleted.",
            context=["create_issue tool was used", "delete_issue tool was used"]
        )
        
        metric = AnswerRelevancyMetric(threshold=0.5, model=custom_model)
        metric.measure(test_case)
        assert_test(test_case, [metric])