#!/bin/sh
set -eu
if [ ! -f /data/retriever_essentials.db ]; then
  cp /app/bundled-sample.db /data/retriever_essentials.db
fi
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
