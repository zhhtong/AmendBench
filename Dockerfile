FROM python:3.12-slim

WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir ".[documents]"
EXPOSE 8000
CMD ["python", "-m", "app.main"]
