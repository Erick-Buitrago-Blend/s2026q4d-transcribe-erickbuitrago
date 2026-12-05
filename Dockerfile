# Start from a slim Python image matching the project's Python requirement.
FROM python:3.14-slim

# Accept the host user's numeric identity so bind-mounted files stay user-owned.
ARG APP_UID=1000
ARG APP_GID=1000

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

# Give the runtime host user write access to the project and Whisper's cache.
RUN mkdir -p /home/transcriber/.cache/huggingface \
    && chown -R ${APP_UID}:${APP_GID} /app /home/transcriber

# Configure the model cache and use the project's virtual environment.
ENV HOME="/home/transcriber"
ENV HF_HOME="/home/transcriber/.cache/huggingface"
ENV PATH="/app/.venv/bin:${PATH}"

# Run FFmpeg, Whisper, and the CLI as the host user rather than root.
USER ${APP_UID}:${APP_GID}

# Keep the container available for commands issued with docker exec.
CMD ["tail", "-f", "/dev/null"]
