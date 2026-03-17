FROM python:3.10-slim

WORKDIR /usr/src/app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY templates/ templates/
COPY app.py .

EXPOSE 5000

CMD ["python", "app.py"]