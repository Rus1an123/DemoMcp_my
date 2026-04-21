import pytest
import asyncio
import os
from dotenv import load_dotenv
from fastmcp import FastMCP, Client
from tools import get_issue, update_issue

# Initialize environment variables
load_dotenv()

@pytest.fixture
def mcp():
    """Setup a dedicated MCP server instance for bug reproduction"""
    server = FastMCP("Debug-Server")
    get_issue.register(server)
    update_issue.register(server)
    return server

@pytest.mark.asyncio
async def test_description_wipe_debug(mcp):
    """
    BUG REPRODUCTION: Verifying if updating description with a space character 
    unexpectedly overwrites existing data with 'No description'.
    """
    async with Client(mcp) as client:
        issue_key = "KAN-1"
        test_text = "PROOFS_STAY_HERE"
        
        # 1. Setting initial state
        print(f"\n[1] STEP: Setting initial description to: '{test_text}'")
        await client.call_tool_mcp("update_issue", {"issue_key": issue_key, "description": test_text})
        
        # 1.5. Intermediate verification (The 'Trust but Verify' step)
        await asyncio.sleep(1) # Small sync delay
        initial_check = await client.call_tool_mcp("get_issue", {"issue_key": issue_key})
        confirmed_text = initial_check.structuredContent.get("description")
        print(f"[1.5] VERIFY: Current description in Jira is: '{confirmed_text}'")
        
        # 2. Triggering the bug
        print("[2] STEP: Attempting to update description with a single space ' '...")
        await client.call_tool_mcp("update_issue", {"issue_key": issue_key, "description": " "})
        
        # 3. Waiting for Jira to process the change
        print("[3] STEP: Waiting 2 seconds for Jira synchronization...")
        await asyncio.sleep(2)
        
        # 4. Final verification
        result = await client.call_tool_mcp("get_issue", {"issue_key": issue_key})
        final_desc = result.structuredContent.get("description")
        
        print(f"[4] FINAL RESULT: Description is now: '{final_desc}'")
        
        # ASSERTION: If the bug is active, final_desc will be 'No description' or ' ', 
        # which is NOT our original test_text.
        assert final_desc == test_text, (
            f"BUG DETECTED! Expected to keep '{test_text}', "
            f"but Jira returned '{final_desc}' after space update."
        )