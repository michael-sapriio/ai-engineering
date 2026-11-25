from fastapi import FastAPI

app = FastAPI(title="llm-eval-platform")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
