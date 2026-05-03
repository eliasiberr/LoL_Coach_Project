FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
RUN uv pip install --system .

EXPOSE 9087
CMD ["python", "-m", "replay_renderer.mock_worker", "--host", "0.0.0.0", "--port", "9087"]
