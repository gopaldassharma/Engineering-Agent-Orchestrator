from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from claude_agent_sdk import ResultError
from architecture_agent import main as run_agent

app = FastAPI(title="Engineering Intelligence Agent API")


class ReviewRequest(BaseModel):
    prompt: str = Field(min_length=1)


@app.post("/agent/review")
async def review(request: ReviewRequest):
    try:
        result = await run_agent(request.prompt)

        if result is None:
            raise HTTPException(
                status_code=502,
                detail="Agent returned no final result"
            )

        return {"review": result}

    except HTTPException:
        raise

    except ResultError as e:
        raise HTTPException(
            status_code=502,
            detail="Agent execution failed or reached its execution limit"
        ) from e

    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail="Unexpected agent execution failure"
        ) from e