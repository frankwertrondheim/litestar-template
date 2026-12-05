FROM python:3.13-slim

WORKDIR /app

# Install dependencies first for better layer caching
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir -e .

EXPOSE 8000

CMD ["uvicorn", "litestar_template.app:app", "--host", "0.0.0.0", "--port", "8000"]