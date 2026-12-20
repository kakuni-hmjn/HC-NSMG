# Development test image only; not a deployment image.
FROM python:3.12-slim
WORKDIR /app
RUN groupadd --gid 10001 nsmg && useradd --uid 10001 --gid 10001 --no-create-home nsmg
COPY nsmg /app/nsmg
COPY tests /app/tests
COPY LICENSE /app/LICENSE
USER 10001:10001
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
CMD ["python", "-m", "unittest", "discover", "-s", "tests", "-v"]
