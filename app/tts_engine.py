from pathlib import Path
from typing import Optional

from TTS.api import TTS

from .config import settings


class TTSEngine:
    """
    XTTS v2 tabanlı TTS wrapper.
    - İlk çağrıda modeli indirir/ayarlar.
    - text -> wav üretir.
    """

    def __init__(
        self,
        model_name: Optional[str] = None,
        out_dir: Optional[Path] = None,
        gpu: bool = True,
    ):
        self.model_name = model_name or settings.tts_model_name
        self.out_dir = out_dir or settings.tts_out_dir
        self.out_dir.mkdir(parents=True, exist_ok=True)

        # Lazy load istersen burayı daha da erteleyebilirsin
        self.tts = TTS(model_name=self.model_name, progress_bar=False, gpu=gpu)

    def synthesize(
        self,
        text: str,
        lang: Optional[str] = None,
        speaker: str = "random",
        out_file_name: str = "tts_tmp.wav",
    ) -> Path:
        """
        Verilen metni WAV dosyasına çevirir ve yolunu döner.
        """
        lang = lang or settings.default_lang

        out_path = self.out_dir / out_file_name

        self.tts.tts_to_file(
            text=text,
            file_path=str(out_path),
            language=lang,
            speaker=speaker,
        )

        return out_path
