from fastapi import FastAPI

app = FastAPI(title="agentic-workflow")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
