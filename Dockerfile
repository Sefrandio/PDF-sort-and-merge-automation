# Use the official uv image for a fast build
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

# Set the working directory inside the container
WORKDIR /app

# Copy dependency files first (for caching)
COPY pyproject.toml uv.lock ./

# Install dependencies using uv
RUN uv sync --frozen

# Copy the rest of your script
COPY . .

# Run the script when the container starts
CMD ["uv", "run", "main.py"]