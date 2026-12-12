FROM python:3.13-alpine

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY --chown=65532:65532 server.py index.html ./

USER 65532:65532

EXPOSE 8080

CMD ["python", "server.py"]
