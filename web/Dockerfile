FROM python:latest
WORKDIR /usr/scr/app
COPY requirement.txt ./
RUN pip install --no-cache-dir -r requirement.txt
COPY . .
RUN pip install -U pip setuptools wheel
RUN pip install -U 'spacy==3.7.2'
RUN pip install ./en_core_web_sm-3.8.0.tar.gz
CMD ["python","app.py"]
