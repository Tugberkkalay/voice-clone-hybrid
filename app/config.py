from pathlib import Path
from pydantic import BaseModel


class Settings(BaseModel):
    # Proje kök dizini
    root_dir: Path = Path(__file__).resolve().parent.parent

    # Veri klasörü
    data_dir: Path = root_dir / "data"

    # Upload / processed / dataset / output klasörleri
    uploads_dir: Path = data_dir / "uploads"
    processed_dir: Path = data_dir / "processed"
    rvc_dataset_dir: Path = data_dir / "rvc_dataset"
    tts_out_dir: Path = data_dir / "tts_out"
    final_out_dir: Path = data_dir / "out"

    # RVC repo & checkpoint klasörleri
    rvc_repo_dir: Path = root_dir / "rvc" / "repo"
    rvc_checkpoints_dir: Path = root_dir / "rvc" / "checkpoints"

    # TTS model adı (Coqui XTTS v2)
    tts_model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2"

    # Varsayılan dil
    default_lang: str = "tr"

    class Config:
        arbitrary_types_allowed = True


settings = Settings()
