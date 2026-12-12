FROM python:3.12-slim
WORKDIR /app
RUN mkdir -p /app/workspace /app/output
COPY workspace/ /app/workspace/
RUN chmod -R a-w /app/workspace
RUN chown 65534:65534 /app/output
USER 65534:65534
