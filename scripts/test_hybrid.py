#!/usr/bin/env python
"""
Basit test:
- Belirli bir user_id için en son RVC checkpoint'i bulur.
- HybridVoiceService ile text -> wav üretir.
"""

from pathlib import Path

from app.config import settings
from app.hybrid_service import HybridVoiceService


def get_latest_ckpt_for_user(user_id: str) -> Path:
    ckpt_dir = settings.rvc_checkpoints_dir / user_id
    if not ckpt_dir.exists():
        raise FileNotFoundError(f"Checkpoint klasörü yok: {ckpt_dir}")
    ckpts = sorted(ckpt_dir.glob("*.pth"))
    if not ckpts:
        raise FileNotFoundError(f"{ckpt_dir} içinde .pth bulunamadı.")
    return ckpts[-1]


def main():
    user_id = "tugberkk"  # test için
    ckpt_path = get_latest_ckpt_for_user(user_id)
    print(f"Checkpoint: {ckpt_path}")

    service = HybridVoiceService(rvc_checkpoint=ckpt_path)

    text = "Merhaba, bu ses Tuğberk'in sesine benzeyecek şekilde oluşturulmuştur."
    out_wav = service.text_to_voice(text=text, lang="tr")

    print(f"Çıktı dosyası: {out_wav}")


if __name__ == "__main__":
    main()
