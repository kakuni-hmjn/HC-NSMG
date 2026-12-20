FROM python:3.12-slim
WORKDIR /app
RUN groupadd --gid 10001 nsmg && useradd --uid 10001 --gid 10001 --no-create-home nsmg && mkdir /data && chown 10001:10001 /data
COPY nsmg /app/nsmg
COPY LICENSE /app/LICENSE
USER 10001:10001
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 NSMG_BIND=0.0.0.0 NSMG_DB_PATH=/data/nsmg.sqlite3
EXPOSE 8080
CMD ["python", "-m", "nsmg.server"]
