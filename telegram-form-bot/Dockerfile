FROM ubuntu:22.04

# Cài LibreOffice, Python
RUN apt update && DEBIAN_FRONTEND=noninteractive apt install -y python3 python3-pip libreoffice \
    && apt clean

WORKDIR /app

COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

COPY . .

RUN chmod +x start.sh

CMD ["./start.sh"]
