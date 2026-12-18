FROM python:3.13-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY server.py .
COPY web ./web
EXPOSE 8000
CMD ["python", "server.py"]