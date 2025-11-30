from pathlib import Path
from typing import Optional

import librosa
import soundfile as sf

from .config import settings
from .tts_engine import TTSEngine
from .rvc_engine import RVCEngine


def resample_to_48k_mono(in_path: Path, out_path: Path) -> Path:
    """
    Her türlü wav'ı alıp 48 kHz mono'ya convert eder.
    """
    y, sr = librosa.load(str(in_path), sr=None, mono=True)
    y_48k = librosa.resample(y, orig_sr=sr, target_sr=48000)
    sf.write(str(out_path), y_48k, 48000)
    return out_path


class HybridVoiceService:
    """
    Text -> TTS (XTTS) -> RVC (senin sesin)
    """

    def __init__(
        self,
        rvc_checkpoint: Path,
        tts_model_name: Optional[str] = None,
    ):
        self.settings = settings
        self.tts_engine = TTSEngine(model_name=tts_model_name)
        self.rvc_engine = RVCEngine(
            checkpoint_path=rvc_checkpoint,
            rvc_repo_dir=self.settings.rvc_repo_dir,
        )

        # Geçici klasörler
        self.settings.tts_out_dir.mkdir(parents=True, exist_ok=True)
        self.settings.final_out_dir.mkdir(parents=True, exist_ok=True)

    def text_to_voice(
        self,
        text: str,
        lang: Optional[str] = None,
        speaker: str = "random",
    ) -> Path:
        """
        Verilen metni, RVC ile kişiselleştirilmiş sese dönüştür.
        1) TTS -> nötr AI ses
        2) 48k mono resample
        3) RVC -> senin sesin
        """
        lang = lang or self.settings.default_lang

        # 1) TTS üretimi
        tmp_tts_path = self.tts_engine.synthesize(
            text=text,
            lang=lang,
            speaker=speaker,
            out_file_name="tts_tmp.wav",
        )

        # 2) 48 kHz mono'ya resample
        resampled_path = self.settings.tts_out_dir / "tts_tmp_48k.wav"
        resample_to_48k_mono(tmp_tts_path, resampled_path)

        # 3) RVC ile dönüştür
        out_wav = self.rvc_engine.convert(
            input_wav=resampled_path,
            out_dir=self.settings.final_out_dir,
        )
        return out_wav
