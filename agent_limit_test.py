import asyncio
from claude_agent_sdk import ResultError
from claude_agent_sdk import (
    ClaudeAgentOptions,
    ResultMessage,
    query,
)


async def main():
    options = ClaudeAgentOptions(
        model="claude-sonnet-5-5",
        tools=["Read", "Glob"],
        allowed_tools=["Read", "Glob"],
        max_turns=1,
        setting_sources=[],
    )

    try:
        async for message in query(
            prompt=(
                "Use Glob to find Java files in this directory. "
                "Read one Java file and explain its architecture."
            ),
            options=options
        ):
            if isinstance(message, ResultMessage):
                print("Status:", message.subtype)
                print("Is Error:", message.is_error)

                if message.is_error:
                    print("Execution did not complete successfully.")

    except ResultError as e:
        print("Agent execution limit/error handled:", str(e))


if __name__ == "__main__":
    asyncio.run(main())