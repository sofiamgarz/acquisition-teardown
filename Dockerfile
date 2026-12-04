FROM python:3.13-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY config ./config
RUN pip install --no-cache-dir .
ENV PYTHONUNBUFFERED=1
# Default config/, data/ and reports/ paths are relative to /app.
ENTRYPOINT ["teardown"]
CMD ["report"]
