from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .config import settings
from .hybrid_service import HybridVoiceService

app = FastAPI(title="Hybrid Voice Clone API")


class TTSRequest(BaseModel):
    text: str
    lang: str | None = None
    speaker: str | None = "random"
    user_id: str | None = None  # ileride user bazlı checkpoint için


def get_hybrid_service_for_user(user_id: str | None = None) -> HybridVoiceService:
    """
    Basit versiyon:
    - Şimdilik tek bir checkpoint kullanıyor (ör. test için).
    - İleride user_id'ye göre farklı checkpoint seçebilirsin:
      rvc/checkpoints/{user_id}/model_xxx.pth
    """
    # Şimdilik hard-coded bir checkpoint yolu:
    # Örn: rvc/checkpoints/123/voiceclone_user123_20251130.pth
    if user_id is None:
        # Default bir test model yolu bekliyoruz
        ckpt_dir = settings.rvc_checkpoints_dir / "default"
        ckpt_path = sorted(ckpt_dir.glob("*.pth"))[-1] if ckpt_dir.exists() else None
    else:
        ckpt_dir = settings.rvc_checkpoints_dir / user_id
        ckpt_path = sorted(ckpt_dir.glob("*.pth"))[-1] if ckpt_dir.exists() else None

    if ckpt_path is None or not ckpt_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Kullanıcıya ait RVC modeli bulunamadı. Önce eğitim yapmalısın.",
        )

    return HybridVoiceService(rvc_checkpoint=ckpt_path)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/synthesize")
def synthesize(req: TTSRequest):
    service = get_hybrid_service_for_user(req.user_id)
    out_wav: Path = service.text_to_voice(
        text=req.text,
        lang=req.lang,
        speaker=req.speaker or "random",
    )

    # İlk versiyonda sadece yol dönüyoruz.
    # İleride: presigned URL, base64, streaming vs eklenebilir.
    return {
        "audio_path": str(out_wav),
        "relative_path": str(out_wav.relative_to(settings.root_dir)),
    }
