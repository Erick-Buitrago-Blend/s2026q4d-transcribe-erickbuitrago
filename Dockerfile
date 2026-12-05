# Start from a slim Python image matching the project's Python requirement.
FROM python:3.14-slim

# Install FFmpeg and remove apt metadata and cached package files in this layer.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

# Copy the uv executable from its official image for fast, locked installs.
COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /uvx /usr/local/bin/

# Keep application files and the virtual environment together under /app.
WORKDIR /app

# Copy dependency metadata first so dependency layers can be cached.
COPY pyproject.toml uv.lock README.md ./

# Install locked runtime dependencies before copying frequently changing source.
RUN uv sync --frozen --no-dev --no-install-project

# Copy the application package and install the project entry points.
COPY src ./src
RUN uv sync --frozen --no-dev

# Install the user-facing command wrapper into a directory on the system PATH.
COPY docker/transcribir /usr/local/bin/transcribir
RUN chmod +x /usr/local/bin/transcribir

# Use the project's virtual environment when Python commands are invoked.
ENV PATH="/app/.venv/bin:${PATH}"

# Keep the container available for commands issued with docker exec.
CMD ["tail", "-f", "/dev/null"]
