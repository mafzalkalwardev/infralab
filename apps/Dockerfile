FROM python:3.12.16-alpine
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && mkdir /data /keys && chown 10001:10001 /data /keys
ARG APP
COPY apps/shared/ /shared/
COPY apps/${APP}/ .
USER 10001:10001
ENV PYTHONDONTWRITEBYTECODE=1
CMD ["gunicorn","--bind","0.0.0.0:8000","--workers","1","--threads","4","app:create_app()"]
