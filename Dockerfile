FROM python:3.9-slim
WORKDIR /app
RUN pip install flask
COPY app.py .
# יצירת תיקיית הנתונים בתוך האימג'
RUN mkdir /app/data
EXPOSE 5000
CMD ["python", "app.py"]
