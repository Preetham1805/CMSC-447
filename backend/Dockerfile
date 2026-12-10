FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY retriever_essentials.db /app/bundled-sample.db
COPY docker-start.sh /app/docker-start.sh
EXPOSE 8000
CMD ["sh", "/app/docker-start.sh"]
