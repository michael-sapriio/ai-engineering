# Build from repo root: docker build -f projects/ai-security-redteam/Dockerfile .
FROM python:3.11-slim
WORKDIR /app
COPY libs/ /app/libs/
COPY projects/ai-security-redteam/ /app/project/
RUN pip install --no-cache-dir /app/libs/llm_client /app/libs/eval_kit /app/libs/guardrails /app/project
EXPOSE 8000
CMD ["uvicorn", "ai_security_redteam.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
