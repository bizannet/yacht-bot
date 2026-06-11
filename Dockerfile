FROM python:3.11-slim
LABEL maintainer="your_email@example.com"
LABEL description="Telegram bot for yacht bookings"
WORKDIR /app
COPY .dockerignore .
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN mkdir -p data logs media
CMD ["python", "bot.py"]