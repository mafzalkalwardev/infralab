FROM restic/restic:0.20.0 AS restic
FROM python:3.12.16-alpine
COPY --from=restic /usr/bin/restic /usr/local/bin/restic
RUN mkdir /repository /keys && chown 10001:10001 /repository /keys
COPY backup/job.py /job.py
USER 10001:10001
ENTRYPOINT ["python","/job.py"]
