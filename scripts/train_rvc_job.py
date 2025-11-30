#!/usr/bin/env python
import argparse
import datetime
import subprocess
from pathlib import Path


def run_rvc_train(
    rvc_repo_dir: Path,
    dataset_dir: Path,
    output_dir: Path,
    experiment_name: str,
    sample_rate: int = 48000,
    gpu_id: int = 0,
):
    """
    RVC repo'sunun train script'ini subprocess ile çağırır.

    ⚠️ ÖNEMLİ:
    Buradaki `cmd` listesini kendi kullandığın RVC fork'una göre güncelle.
    Bu sadece örnek bir komut.
    """

    output_dir.mkdir(parents=True, exist_ok=True)

    date_str = datetime.datetime.now().strftime("%Y%m%d")
    model_name = f"{experiment_name}_{date_str}"
    model_path = output_dir / f"{model_name}.pth"

    print("=== RVC Train Job Başladı ===")
    print(f"RVC repo:      {rvc_repo_dir}")
    print(f"Dataset dir:   {dataset_dir}")
    print(f"Output dir:    {output_dir}")
    print(f"Experiment:    {experiment_name}")
    print(f"Target model:  {model_path}")
    print()

    # TODO: Burada kendi RVC train komutunu kullan.
    cmd = [
        "python",
        "train.py",
        "-g",
        str(gpu_id),
        "-sr",
        str(sample_rate),
        "-n",
        model_name,
        "-v",
        str(dataset_dir),
        "-te",
        "12000",  # örnek step/epoch sayısı
    ]

    print("[CMD]", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=str(rvc_repo_dir))

    print("=== RVC Train Job Bitti ===")
    print(f"Model (tahmini): {model_path}")
    print("Gerçek .pth yolunu RVC output klasöründen kontrol etmelisin.")

    return model_path


def main():
    parser = argparse.ArgumentParser(
        description="Belirli bir kullanıcı için RVC train job'u çalıştırır."
    )
    parser.add_argument(
        "--user-id",
        required=True,
        help="Kullanıcı ID'si (örn: 123 veya tugberk).",
    )
    parser.add_argument(
        "--base-data-dir",
        default="data",
        help="Veri klasörünün kökü. (default: data)",
    )
    parser.add_argument(
        "--rvc-repo-dir",
        default="rvc/repo",
        help="RVC git reposu klasörü. (default: rvc/repo)",
    )
    parser.add_argument(
        "--checkpoints-dir",
        default="rvc/checkpoints",
        help="Eğitilmiş model dosyalarının yazılacağı kök klasör. (default: rvc/checkpoints)",
    )
    parser.add_argument(
        "--sample-rate",
        type=int,
        default=48000,
        help="Sample rate (default: 48000).",
    )
    parser.add_argument(
        "--gpu-id",
        type=int,
        default=0,
        help="Kullanılacak GPU ID (default: 0).",
    )
    parser.add_argument(
        "--experiment-prefix",
        default="voiceclone",
        help="Deneme ismi için prefix (örn: voiceclone_user123).",
    )

    args = parser.parse_args()

    user_id = args.user_id
    base_data_dir = Path(args.base_data_dir)
    rvc_repo_dir = Path(args.rvc_repo_dir)
    checkpoints_root = Path(args.checkpoints_dir)

    dataset_dir = base_data_dir / "rvc_dataset" / user_id
    output_dir = checkpoints_root / user_id
    experiment_name = f"{args.experiment_prefix}_user{user_id}"

    if not dataset_dir.exists():
        raise FileNotFoundError(f"RVC dataset klasörü yok: {dataset_dir}")

    if not rvc_repo_dir.exists():
        raise FileNotFoundError(f"RVC repo klasörü yok: {rvc_repo_dir}")

    model_path = run_rvc_train(
        rvc_repo_dir=rvc_repo_dir,
        dataset_dir=dataset_dir,
        output_dir=output_dir,
        experiment_name=experiment_name,
        sample_rate=args.sample_rate,
        gpu_id=args.gpu_id,
    )

    print(f"\nEğitim script'i bitti. Model yolu (tahmini): {model_path}")


if __name__ == "__main__":
    main()
