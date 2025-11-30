#!/usr/bin/env python
import argparse
import math
import subprocess
from pathlib import Path
from typing import List

from pydub import AudioSegment

AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".flac", ".ogg"}
VIDEO_EXTS = {".mp4", ".mov", ".mkv"}


def find_media_files(upload_dir: Path) -> List[Path]:
    """upload klasöründeki desteklenen ses + video dosyalarını bul."""
    if not upload_dir.exists():
        raise FileNotFoundError(f"Upload klasörü yok: {upload_dir}")

    files = []
    for p in upload_dir.iterdir():
        if not p.is_file():
            continue
        ext = p.suffix.lower()
        if ext in AUDIO_EXTS or ext in VIDEO_EXTS:
            files.append(p)

    if not files:
        raise RuntimeError(f"Upload klasöründe desteklenen dosya yok: {upload_dir}")

    return sorted(files)


def to_wav_48k_mono(input_path: Path, out_dir: Path) -> Path:
    """
    Her şeyi 48kHz mono WAV'e çevir.
    ffmpeg kullanıyor; sistemde ffmpeg kurulu olmalı.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / (input_path.stem + "_48k_mono.wav")

    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(input_path),
        "-ac",
        "1",
        "-ar",
        "48000",
        str(out_path),
    ]
    print(f"[ffmpeg] {input_path.name} -> {out_path.name}")
    subprocess.run(cmd, check=True)
    return out_path


def concat_wavs(wavs: list[Path], out_path: Path) -> Path:
    """Tüm wav dosyalarını tek uzun bir WAV dosyada birleştir."""
    if not wavs:
        raise RuntimeError("Birleştirilecek WAV dosyası bulunamadı.")

    print(f"[concat] {len(wavs)} dosya birleştiriliyor -> {out_path}")
    combined = AudioSegment.empty()
    for w in wavs:
        seg = AudioSegment.from_wav(w)
        combined += seg

    out_path.parent.mkdir(parents=True, exist_ok=True)
    combined.export(out_path, format="wav")
    return out_path


def segment_audio(
    input_wav: Path,
    out_dir: Path,
    chunk_ms: int = 4000,
    min_chunk_ms: int = 1500,
) -> int:
    """
    Uzun WAV'i sabit uzunlukta segmentlere böler.
    - chunk_ms: her segmentin hedef uzunluğu (ms)
    - min_chunk_ms: son parça bundan kısaysa drop eder
    """
    print(f"[segment] {input_wav} dosyası segmentlere ayrılıyor...")
    audio = AudioSegment.from_wav(input_wav)
    duration_ms = len(audio)
    n_chunks = math.ceil(duration_ms / chunk_ms)

    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0

    for i in range(n_chunks):
        start = i * chunk_ms
        end = min((i + 1) * chunk_ms, duration_ms)
        chunk = audio[start:end]

        if len(chunk) < min_chunk_ms:
            continue

        out_path = out_dir / f"seg_{i:04d}.wav"
        chunk.export(out_path, format="wav")
        count += 1

    print(f"[segment] Toplam {count} segment üretildi. (target={chunk_ms}ms)")
    return count


def prepare_user_dataset(
    user_id: str,
    base_data_dir: Path = Path("data"),
    chunk_ms: int = 4000,
) -> None:
    """
    1) data/uploads/{user_id}/ altındaki dosyaları bul
    2) Hepsini 48kHz mono WAV'e çevir (data/processed/{user_id}/)
    3) Bu wav'leri tek uzun dosyada birleştir (data/processed/{user_id}/combined.wav)
    4) Segmentlere böl ve RVC dataset klasörüne yaz (data/rvc_dataset/{user_id}/)
    """

    uploads_dir = base_data_dir / "uploads" / user_id
    processed_dir = base_data_dir / "processed" / user_id
    rvc_dataset_dir = base_data_dir / "rvc_dataset" / user_id
    combined_wav = processed_dir / "combined_48k_mono.wav"

    print(f"=== Ses Hazırlama Başladı | user_id={user_id} ===")
    print(f"Upload klasörü:   {uploads_dir}")
    print(f"Processed klasörü:{processed_dir}")
    print(f"RVC dataset:      {rvc_dataset_dir}")

    media_files = find_media_files(uploads_dir)
    print(f"[scan] {len(media_files)} medya dosyası bulundu.")

    wavs = []
    for f in media_files:
        wav = to_wav_48k_mono(f, processed_dir)
        wavs.append(wav)

    combined = concat_wavs(wavs, combined_wav)

    n_segments = segment_audio(combined, rvc_dataset_dir, chunk_ms=chunk_ms)

    if n_segments == 0:
        raise RuntimeError("Hiç segment üretilmedi. Kayıtlar çok kısa olabilir.")

    print(f"=== Ses Hazırlama Tamamlandı | user_id={user_id}, segments={n_segments} ===")
    print(f"RVC dataset klasörü: {rvc_dataset_dir}")


def main():
    parser = argparse.ArgumentParser(
        description="Kullanıcının yüklediği ses/video dosyalarından RVC dataset hazırlar."
    )
    parser.add_argument(
        "--user-id",
        required=True,
        help="Kullanıcı ID'si (ör: 123 veya tugberk).",
    )
    parser.add_argument(
        "--base-data-dir",
        default="data",
        help="Veri klasörünün kökü. (default: data)",
    )
    parser.add_argument(
        "--chunk-ms",
        type=int,
        default=4000,
        help="Segment uzunluğu (ms cinsinden, default: 4000 = 4sn).",
    )

    args = parser.parse_args()

    prepare_user_dataset(
        user_id=args.user_id,
        base_data_dir=Path(args.base_data_dir),
        chunk_ms=args.chunk_ms,
    )


if __name__ == "__main__":
    main()
