# Use the official uv image with Python 3.14 Alpine
FROM ghcr.io/astral-sh/uv:python3.14-alpine

# Set working directory
WORKDIR /app

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Disable development dependencies
ENV UV_NO_DEV=1

# Install dependencies
RUN uv sync --locked --no-cache

# Copy application code and migrations
COPY app/ ./app/

# Expose port
EXPOSE 8000

# Run application
CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]