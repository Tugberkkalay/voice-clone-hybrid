# Buraya RunPod'un PyTorch + Python 3.10 tabanlı bir imajını koyacaksın.
# Örnek (uydurma):
# FROM runpod/pytorch:2.2.0-cuda11.8-py3.10
FROM python:3.10-slim

# Sisteme ffmpeg kur
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace

# Projeyi kopyala
COPY . /workspace

# Python paketleri
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# (Opsiyonel) RVC repo'yu burada clone edip requirements'ını kurabilirsin:
# RUN git clone https://github.com/....git rvc/repo
# RUN pip install -r rvc/repo/requirements.txt

# Uygulama portu (FastAPI)
EXPOSE 8000

# Entry script
RUN chmod +x runpod_start.sh
CMD ["./runpod_start.sh"]
