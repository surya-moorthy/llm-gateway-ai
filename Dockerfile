FROM python:3.14-slim

RUN pip install uv

WORKDIR /app

COPY pyproject.toml uv.lock ./

COPY . .

RUN uv sync --frozen

CMD ["uv", "run", "uvicorn", "src.llm_gateway_py.main:app", "--host", "0.0.0.0", "--port", "8000"]