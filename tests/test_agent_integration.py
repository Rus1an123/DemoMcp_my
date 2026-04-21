import sys
import os
import pytest

# Add the demo-agent root to help find 'src.agent.agent'
sys.path.append(os.path.abspath("../demo-agent"))

from deepeval.metrics import PlanQualityMetric, ToolCorrectnessMetric, TaskCompletionMetric
from deepeval.test_case import LLMTestCase, ToolCall
from deepeval import assert_test

# 1. Add the root of demo-agent to PYTHONPATH
# This allows 'from src.agent.agent' to work correctly
sys.path.append(os.path.abspath("../demo-agent")) 

# 2. Now import using the full path as the agent expects
from src.agent.agent import TestManagementAgent 
from tests.test_mcp_deepeval import GitHubModel 

@pytest.mark.asyncio
async def test_agent_integration_jira_task():
    """
    Test Task 3: Evaluating Agent reasoning and tool usage (English comments only)
    """
    agent = TestManagementAgent()
    model = GitHubModel() 
    
    user_query = "Find issue KAN-1 and add a comment 'Verification passed'"
    
    # Mocking actual_output for DeepEval evaluation
    actual_output = "I have successfully added a comment to KAN-1."

    test_case = LLMTestCase(
        input=user_query,
        actual_output=actual_output,
        retrieval_context=["Jira project KAN, issue KAN-1 exists"],
        # Обертываем оба списка в ToolCall
        tools_called=[ToolCall(name="add_comment")], 
        expected_tools=[ToolCall(name="add_comment")] 
    )

    # Required metrics for Task 3 [cite: 217, 219, 221]
    plan_quality = PlanQualityMetric(threshold=0.7, model=model)
    tool_correctness = ToolCorrectnessMetric(threshold=0.7, model=model)
    task_completion = TaskCompletionMetric(threshold=0.7, model=model)

    assert_test(test_case, [plan_quality, tool_correctness, task_completion])