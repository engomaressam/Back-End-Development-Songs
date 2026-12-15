FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# OpenShift runs containers as an arbitrary user in the root group: give that group the owner's rights.
RUN chgrp -R 0 /app && chmod -R g=u /app
USER 1001

ENV FLASK_APP=app
EXPOSE 8080

CMD ["flask", "run", "--host=0.0.0.0", "--port=8080"]
