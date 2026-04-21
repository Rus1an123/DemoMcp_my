import pytest
import asyncio
import os
from dotenv import load_dotenv
from fastmcp import FastMCP, Client
from tools import get_issue, create_issue, add_comment, get_comments, update_issue

# Load environment variables for Jira authentication
load_dotenv()

@pytest.fixture(scope="session")
def mcp():
    """Setup MCP server with Jira tools for integration testing"""
    if not os.getenv("JIRA_URL"):
        pytest.fail("JIRA_URL not found. Ensure .env file is present and correct.")
        
    server = FastMCP("JiraMCP-Full-Test")
    get_issue.register(server)
    create_issue.register(server)
    add_comment.register(server)
    get_comments.register(server)
    update_issue.register(server)
    return server

# --- STANDARD VALIDATION TESTS (EXPECTED TO PASS) ---

@pytest.mark.asyncio
async def test_get_issue_valid(mcp):
    """Verify connectivity and data retrieval for an existing issue"""
    async with Client(mcp) as client:
        result = await client.call_tool_mcp("get_issue", {"issue_key": "KAN-1"})
        assert result.isError is False
        assert result.structuredContent["key"] == "KAN-1"

@pytest.mark.asyncio
async def test_get_issue_invalid_format(mcp):
    """Verify that a malformed key returns an error"""
    async with Client(mcp) as client:
        result = await client.call_tool_mcp("get_issue", {"issue_key": "INVALID"})
        assert result.isError is True

@pytest.mark.asyncio
async def test_create_issue_empty_summary(mcp):
    """Verify that creating an issue without a summary is blocked"""
    async with Client(mcp) as client:
        result = await client.call_tool_mcp("create_issue", {"summary": "", "issue_type": "Bug"})
        assert result.isError is True

# --- BUG REPRODUCTION TESTS (EXPECTED TO FAIL) ---

@pytest.mark.BUG
@pytest.mark.asyncio
async def test_add_comment_response_fields_correct(mcp):
    """
    BUG: Detailed check of all response fields. 
    Comparing as a dictionary ensures we see all swapped fields at once.
    """
    async with Client(mcp) as client:
        issue_key = "KAN-1"
        test_comment = "Integrity Test"
        
        result = await client.call_tool_mcp("add_comment", {
            "issue_key": issue_key, 
            "comment": test_comment
        })
        
        # Mapping actual results from the tool
        actual_fields = {
            "issue_key": result.structuredContent.get("issue_key"),
            "author": result.structuredContent.get("author"),
            "comment": result.structuredContent.get("comment")
        }
        
        # Defining what a perfect response should look like
        expected_fields = {
            "issue_key": issue_key,
            "author": "Ruslan Kovrov", # Your Jira display name
            "comment": test_comment
        }
        
        # Pytest will show a full DIFF of these two dictionaries if they don't match
        assert actual_fields == expected_fields, f"Field mapping mismatch! Details: {actual_fields}"

@pytest.mark.BUG
@pytest.mark.asyncio
async def test_get_comments_trailing_space(mcp):
    """BUG: Verify if tool fails to sanitize trailing spaces in key"""
    async with Client(mcp) as client:
        result = await client.call_tool_mcp("get_comments", {"issue_key": "KAN-1 "})
        assert result.isError is False

@pytest.mark.BUG
@pytest.mark.asyncio
async def test_get_comments_leading_space(mcp):
    """BUG: Verify if tool fails to sanitize leading spaces in key"""
    async with Client(mcp) as client:
        result = await client.call_tool_mcp("get_comments", {"issue_key": " KAN-1"})
        assert result.isError is False

@pytest.mark.BUG
@pytest.mark.asyncio
async def test_get_comments_enter(mcp):
    """BUG: Verify if newline character causes transport/API failure"""
    async with Client(mcp) as client:
        result = await client.call_tool_mcp("get_comments", {"issue_key": "KAN-1\n"})
        assert result.isError is False

@pytest.mark.BUG
@pytest.mark.asyncio
async def test_description_wipe_bug(mcp):
    """BUG: Verify if a single space update unexpectedly wipes the description"""
    async with Client(mcp) as client:
        issue_key = "KAN-1"
        safe_text = "INTEGRATION_TEST_STAY"
        
        # Step 1: Set known state
        await client.call_tool_mcp("update_issue", {"issue_key": issue_key, "description": safe_text})
        await asyncio.sleep(1)
        
        # Step 2: Trigger potential wipe bug
        await client.call_tool_mcp("update_issue", {"issue_key": issue_key, "description": " "})
        await asyncio.sleep(2) # Sync delay
        
        # Step 3: Final check
        result = await client.call_tool_mcp("get_issue", {"issue_key": issue_key})
        final_desc = result.structuredContent.get("description")
        
        # Should fail if bug is present (it will return 'No description' or ' ')
        assert final_desc == safe_text, f"Description was lost! Got: '{final_desc}'"