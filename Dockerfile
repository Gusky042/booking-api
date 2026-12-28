FROM python:3.14-slim

ENV HOST=0.0.0.0
ENV DB_FILE=/app/data/bookings.db

WORKDIR /app
RUN mkdir -p /app/data

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]