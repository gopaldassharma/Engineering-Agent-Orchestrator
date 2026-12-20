import asyncio
from claude_agent_sdk import AssistantMessage, TextBlock
from pathlib import Path
import os
import base64
from claude_agent_sdk import ToolUseBlock
from claude_agent_sdk import AgentDefinition
from claude_agent_sdk import PermissionResultDeny
import time

from claude_agent_sdk import (
    ClaudeAgentOptions,
    ResultMessage,
    query
)
async def main(prompt: str | None = None):
    credentials = (
        "mcp-client:" + os.environ["MCP_DEV_PASSWORD"]
    )
    encoded = base64.b64encode(
        credentials.encode("utf-8")
    ).decode("ascii")
    options = ClaudeAgentOptions(
        model="claude-sonnet-5-5",
        can_use_tool=handle_tool_approval,
        system_prompt=(
            "You are the Engineering Intelligence Coordinator Agent. "

            "Your responsibility is to coordinate specialized "
            "Java code reviews and produce a unified report. "

            "For security analysis, delegate to security-reviewer. "
            "For test coverage analysis, delegate to testing-reviewer. "

            "Do not perform these specialized reviews yourself "
            "when the corresponding subagent is available. "

            "Wait for the requested subagents to complete. "

            "Combine their findings into these sections: "
            "1. Security Findings "
            "2. Testing Recommendations "
            "3. Overall Risk Assessment "
            "4. Prioritized Improvements. "

            "Avoid duplicate findings. "
            "Mention the affected Java classes. "
            "Do not invent findings or modify files. "

            "If a subagent fails or returns incomplete information, "
            "explicitly identify the missing analysis instead "
            "of presenting it as verified."
        ),
        tools=["Glob", "Grep", "Read", "Agent"],
        allowed_tools=[
            "Read",
            "Glob",
            "Grep",
            "Agent",
            "mcp__engineering-mcp__search_jira_issue"
        ],
        max_turns=6,
        cwd=r"C:\Users\hp\Desktop\Engineering Iintelligence\Engineering-Iintelligence",
        setting_sources=[],
        mcp_servers={
            "engineering-mcp": {
                "type": "http",
                "url": "http://127.0.0.1:8081/mcp",
                "headers": {
                    "Authorization": f"Basic {encoded}"
                }
            }
        },
        agents={
            "security-reviewer": AgentDefinition(
                description=(
                    "Specialist for reviewing Java code "
                    "for security vulnerabilities."
                ),
                prompt=(
                    "You are a senior Java application security engineer. "
                    "Inspect Java source files and identify authentication, "
                    "authorization, input validation, and sensitive data risks. "
                    "For each finding, mention the affected class and "
                    "recommend a fix. "
                    "Do not modify files or invent missing implementations."
                ),
                tools=["Read", "Glob", "Grep"],
                model="sonnet"
            ),
            "testing-reviewer": AgentDefinition(
                description=(
                    "Specialist for identifying missing Java unit tests "
                    "and testing weaknesses."
                ),
                prompt=(
                    "You are a senior Java test engineer. "
                    "Inspect Java source files and identify missing "
                    "unit tests, edge cases, and failure scenarios. "
                    "Recommend JUnit 5 test cases for each class. "
                    "Mention the relevant class for every recommendation. "
                    "Do not modify files or invent implementations."
                ),
                tools=["Read", "Glob", "Grep"],
                model="sonnet"
            )
        },
    )
    final_result = None
    start_time = time.perf_counter()
    async for message in query(
        prompt=prompt or (
            "Review AuthService.java, UserRepository.java, "
            "and LoginController.java. "
            "Delegate security analysis to security-reviewer "
            "and testing analysis to testing-reviewer. "
            "Combine their findings into a unified report."
        ),
        options=options
    ):


        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, ToolUseBlock):
                    print("Tool Called:", block.name)

                    if block.name == "Agent":
                        print("Delegated To:", block.input.get("subagent_type"))
                    else:
                        print("Tool Input:", block.input)

        if isinstance(message, ResultMessage):

            print("Agent Status:", message.subtype)
            print("Agent Error:", message.is_error)

            if message.is_error or message.subtype != "success":
                raise RuntimeError(
                    f"Agent execution failed: {message.subtype}"
                )

            if not message.result or not message.result.strip():
                raise RuntimeError(
                    "Agent completed without a review"
                )
            execution_time = time.perf_counter() - start_time

            print("\n=== Agent Execution Metrics ===")
            print(f"Execution Time: {execution_time:.2f} seconds")
            print("Agent Turns:", message.num_turns)
            print("Estimated Cost (USD):", message.total_cost_usd)
            print("Token Usage:", message.usage)
            print("===============================")

            final_result = message.result
    return final_result

async def handle_tool_approval(tool_name, input_data, context):

    print("Approval requested for:", tool_name)

    return PermissionResultDeny(
        message="Operation requires human approval."
    )

if __name__ == "__main__":
    asyncio.run(main())