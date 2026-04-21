import sys
import os
import pytest
from deepeval.metrics import PlanQualityMetric, ToolCorrectnessMetric, TaskCompletionMetric
from deepeval.test_case import LLMTestCase, ToolCall
from deepeval import assert_test

# Путь к твоему агенту
sys.path.append(os.path.abspath("../demo-agent")) 
from src.agent.agent import TestManagementAgent 
from tests.test_mcp_deepeval import GitHubModel 

@pytest.mark.asyncio
async def test_agent_integration_create_bug():
    agent = TestManagementAgent()
    model = GitHubModel() 
    
    # Запрос, требующий сложного описания (для GEval: Issue Quality)
    user_query = "Create a Bug: Login button missing. Steps: 1. Open app. Expected: button shows. Actual: no button."
    actual_output = "I've created Bug KAN-123 for the login issue."

    test_case = LLMTestCase(
        input=user_query,
        actual_output=actual_output,
        retrieval_context=["Jira project KAN exists"],
        tools_called=[ToolCall(name="create_issue")],
        expected_tools=[ToolCall(name="create_issue")]
    )

    metrics = [
        PlanQualityMetric(threshold=0.7, model=model),
        ToolCorrectnessMetric(threshold=0.7, model=model),
        TaskCompletionMetric(threshold=0.7, model=model)
    ]

    assert_test(test_case, metrics)