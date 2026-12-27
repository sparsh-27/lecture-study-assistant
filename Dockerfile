FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app
# download the search models at build time, so the first visitor does not wait for them
RUN python -c "from fastembed import SparseTextEmbedding as S; from flashrank import Ranker; S('Qdrant/bm25', cache_dir='models_cache'); Ranker(model_name='ms-marco-TinyBERT-L-2-v2', cache_dir='models_cache')"
CMD ["sh", "-c", "uvicorn app.api:app --host 0.0.0.0 --port ${PORT:-8000}"]
