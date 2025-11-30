import subprocess
import uuid
from pathlib import Path
from typing import Optional

from .config import settings


class RVCEngine:
    """
    RVC inference wrapper.
    Burada RVC repo'daki infer script'ini subprocess ile çağırıyoruz.

    ⚠️ ÖNEMLİ:
    - Aşağıdaki komut yapısını kendi RVC fork'unun usage'ına göre güncelle.
    - Örnekte 'infer.py' diye varsaydım; sende 'inference.py' vs olabilir.
    """

    def __init__(
        self,
        checkpoint_path: Path,
        rvc_repo_dir: Optional[Path] = None,
        f0_method: str = "rmvpe",
        index_rate: float = 0.5,
    ):
        self.checkpoint_path = Path(checkpoint_path)
        self.rvc_repo_dir = rvc_repo_dir or settings.rvc_repo_dir
        self.rvc_repo_dir = Path(self.rvc_repo_dir)
        self.f0_method = f0_method
        self.index_rate = index_rate

        if not self.rvc_repo_dir.exists():
            raise FileNotFoundError(f"RVC repo dizini bulunamadı: {self.rvc_repo_dir}")
        if not self.checkpoint_path.exists():
            raise FileNotFoundError(f"RVC checkpoint bulunamadı: {self.checkpoint_path}")

    def convert(
        self,
        input_wav: Path,
        out_dir: Optional[Path] = None,
    ) -> Path:
        """
        RVC üzerinden ses dönüştürme.
        input_wav -> senin sesinde output_wav
        """
        input_wav = Path(input_wav)
        if not input_wav.exists():
            raise FileNotFoundError(f"Girdi WAV yok: {input_wav}")

        out_dir = out_dir or settings.final_out_dir
        out_dir.mkdir(parents=True, exist_ok=True)

        out_path = out_dir / f"{uuid.uuid4().hex}.wav"

        # TODO: Burada kendi RVC fork'unun infer komutuna göre argümanları düzenle.
        # Örnek (tamamen temsili):
        cmd = [
            "python",
            "infer.py",  # veya "inference.py" / "infer-web.py" / vs.
            "--model", str(self.checkpoint_path),
            "--input", str(input_wav),
            "--output", str(out_path),
            "--f0method", self.f0_method,
            "--index_rate", str(self.index_rate),
        ]

        print("[RVC CMD]", " ".join(cmd))
        subprocess.run(cmd, check=True, cwd=str(self.rvc_repo_dir))

        if not out_path.exists():
            raise RuntimeError(f"RVC çıktı dosyası bulunamadı: {out_path}")

        return out_path
