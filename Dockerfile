FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir fastapi uvicorn[standard] aiohttp pydantic
COPY app/ app/
COPY static/ static/
ENV TELEGRAM_BOT_TOKEN=""
ENV ETHERSCAN_API_KEY="ZBVB8FZVMHI1M8IFMCXFRUJSQQEPCHWFXC"
EXPOSE 8080
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
