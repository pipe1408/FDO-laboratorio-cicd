FROM python:3.11-slim-trixie
COPY --from=ghcr.io/astral-sh/uv:0.11.30 /uv /uvx /bin/

# Copy the project into the image
COPY . /app

# Disable development dependencies
ENV UV_NO_DEV=1

# Sync the project into a new environment, asserting the lockfile is up to date
WORKDIR /app
RUN uv sync --locked

# Presuming there is a `my_app` command provided by the project
CMD ["uv", "run", "fastapi", "run"]
