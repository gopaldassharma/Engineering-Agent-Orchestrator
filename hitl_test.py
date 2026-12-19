import asyncio
from pathlib import Path

from claude_agent_sdk import (
    ClaudeAgentOptions,
    PermissionResultDeny,
    PermissionResultAllow,
    AssistantMessage,
    ToolUseBlock,
    ResultMessage,
    query,
)

TEST_DIR = Path(__file__).resolve().parent / "hitl-test"


async def handle_approval(tool_name, input_data, context):

    print("Approval requested for:", tool_name)

    if tool_name != "Write":
        return PermissionResultDeny(
            message="Operation not permitted"
        )

    decision = input(
        "Allow Write operation? (yes/no): "
    ).strip().lower()

    if decision == "yes":
        return PermissionResultAllow(
            updated_input=input_data
        )

    return PermissionResultDeny(
        message="Human rejected the operation"
    )


async def main():
    options = ClaudeAgentOptions(
        model="claude-sonnet-5-5",
        cwd=str(TEST_DIR),
        tools=["Read", "Write"],
        allowed_tools=["Read"],
        can_use_tool=handle_approval,
        max_turns=3,
        setting_sources=[],
    )

    async for message in query(
        prompt=(
            "Read sample.txt, then attempt to replace its content "
            "with 'Updated content' using the Write tool. "
            "If permission is denied, report that the operation "
            "was blocked. Do not use another method to modify it."
        ),
        options=options,
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, ToolUseBlock):
                    print("Tool Called:", block.name)

        if isinstance(message, ResultMessage):
            print("Final Result:", message.result)


if __name__ == "__main__":
    asyncio.run(main())
