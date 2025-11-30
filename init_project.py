#!/usr/bin/env python3
import os
from pathlib import Path

# Proje kökü
ROOT = Path("voice-clone-hybrid")

# Oluşturulacak klasörler
FOLDERS = [
    "app",
    "data/uploads",
    "data/processed",
    "data/rvc_dataset",
    "data/tts_out",
    "data/out",
    "rvc/repo",
    "rvc/checkpoints",
    "rvc/configs",
    "scripts",
    "docker",
]

# Oluşturulacak boş .py dosyaları
PY_FILES = {
    "app/__init__.py": "",
    "app/api.py": "",
    "app/hybrid_service.py": "",
    "app/tts_engine.py": "",
    "app/rvc_engine.py": "",
    "app/config.py": "",

    "scripts/__init__.py": "",
    "scripts/prepare_audio.py": "",
    "scripts/train_rvc_job.py": "",
    "scripts/test_hybrid.py": "",

    # Opsiyonel ek dosya
    "runpod_start.sh": "#!/bin/bash\nuvicorn app.api:app --host 0.0.0.0 --port 8000\n",
    "requirements.txt": "",
    "README.md": "# Voice Clone Hybrid Project\n\nGenerated structure.\n",
}

def create_folders():
    print("📁 Klasörler oluşturuluyor...\n")
    for folder in FOLDERS:
        path = ROOT / folder
        path.mkdir(parents=True, exist_ok=True)
        print(f"  ✔ {path}")

def create_files():
    print("\n📄 Python dosyaları oluşturuluyor...\n")
    for file_path, content in PY_FILES.items():
        full_path = ROOT / file_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"  ✔ {full_path}")

def main():
    print("\n🚀 VOICE CLONE HYBRID PROJE YAPISI OLUŞTURULUYOR...\n")
    create_folders()
    create_files()
    print("\n🎉 İşlem tamam! Proje yapısı hazır:")
    print(f"\n  → {ROOT.absolute()}\n")

if __name__ == "__main__":
    main()
