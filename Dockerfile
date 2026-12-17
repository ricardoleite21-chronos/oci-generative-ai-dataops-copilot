FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 10001 copilot
COPY --chown=copilot:copilot copilot copilot
COPY --chown=copilot:copilot data data
COPY --chown=copilot:copilot web web
RUN mkdir output && chown copilot:copilot output
USER copilot
ENV COPILOT_MODE=local
EXPOSE 8000
CMD ["uvicorn","copilot.api:build_app","--factory","--host","0.0.0.0","--port","8000"]
