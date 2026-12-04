FROM python:3.10-alpine

WORKDIR /code

COPY ./requirements.txt /code/requirements.txt

RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt
RUN pip install --no-cache-dir pytest

COPY ./main.py /code/main.py
COPY ./test_main.py /code/test_main.py

CMD ["fastapi", "run", "main.py", "--port", "8000"]
