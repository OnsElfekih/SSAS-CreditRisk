FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8080

WORKDIR /app

COPY visualization/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

COPY visualization/app.py /app/visualization/app.py
COPY visualization/config /app/visualization/config
COPY visualization/services /app/visualization/services
COPY visualization/pages /app/visualization/pages
COPY visualization/queries /app/visualization/queries
COPY visualization/snapshot /app/visualization/snapshot
COPY visualization/.streamlit /app/visualization/.streamlit

COPY experiments/final_results /app/experiments/final_results

WORKDIR /app/visualization

EXPOSE 8080

CMD ["sh", "-c", "exec streamlit run app.py --server.address=0.0.0.0 --server.port=${PORT} --server.headless=true"]
