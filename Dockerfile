
FROM python:3.12-slim

WORKDIR /app

COPY requirements-business.txt .

RUN pip install --no-cache-dir -r requirements-business.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "projects.business_automation.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
