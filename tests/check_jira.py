import pytest
import asyncio
import os
from dotenv import load_dotenv
from fastmcp import FastMCP, Client
from tools import get_issue, update_issue

load_dotenv()

@pytest.fixture
def mcp():
    server = FastMCP("Debug-Server")
    get_issue.register(server)
    update_issue.register(server)
    return server

@pytest.mark.asyncio
async def test_description_wipe_debug(mcp):
    """
    DEBUG TEST: Checking if description wipes when updated with a single space.
    """
    async with Client(mcp) as client:
        issue_key = "KAN-1"
        
        # 1. Сначала ставим заведомо известный текст
        print(f"\n[1] Setting initial description for {issue_key}...")
        await client.call_tool_mcp("update_issue", {"issue_key": issue_key, "description": "PROOFS"})
        
        # 2. Пытаемся затереть пробелом (тот самый потенциальный баг)
        print("[2] Attempting to wipe with a single space ' '...")
        await client.call_tool_mcp("update_issue", {"issue_key": issue_key, "description": " "})
        
        # 3. Ждем, пока Jira обновит индексы
        print("[3] Waiting 2 seconds for Jira sync...")
        await asyncio.sleep(2)
        
        # 4. Проверяем результат
        result = await client.call_tool_mcp("get_issue", {"issue_key": issue_key})
        current_desc = result.structuredContent.get("description")
        
        print(f"[4] Resulting description in Jira: '{current_desc}'")
        
        # Если описание стало None, "" или " ", значит баг подтвержден (тест упадет)
        assert current_desc not in [None, "", " "], "BUG CONFIRMED: Description was wiped by a space!"