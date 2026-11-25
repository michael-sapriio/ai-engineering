from fastapi import FastAPI

app = FastAPI(title="ai-security-redteam")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
