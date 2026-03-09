import os
import sys
import time
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

from config import ZTTEAM_BATCH_CONFIG
from core.transcriber import ztteam_load_model, ztteam_transcribe
from core.video_builder import ztteam_render_video

ZTTEAM_AUDIO_EXTS = (".mp3", ".wav", ".m4a", ".aac")
ZTTEAM_IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp")


def ztteam_scan_jobs(input_dir: str) -> list:
    if not os.path.exists(input_dir):
        print(f"[ZTTeam] Không tìm thấy thư mục: {input_dir}")
        return []

    jobs = []

    for folder_name in sorted(os.listdir(input_dir)):
        folder_path = os.path.join(input_dir, folder_name)
        if not os.path.isdir(folder_path):
            continue

        audio_file = None
        image_file = None

        for filename in os.listdir(folder_path):
            filepath = os.path.join(folder_path, filename)
            ext      = os.path.splitext(filename)[1].lower()
            if ext in ZTTEAM_AUDIO_EXTS and audio_file is None:
                audio_file = filepath
            elif ext in ZTTEAM_IMAGE_EXTS and image_file is None:
                image_file = filepath

        if audio_file and image_file:
            jobs.append({
                "name" : folder_name,
                "audio": audio_file,
                "image": image_file,
            })
        else:
            missing = []
            if not audio_file: missing.append("audio")
            if not image_file: missing.append("image")
            print(f"[ZTTeam] Skip '{folder_name}': thiếu {', '.join(missing)}")

    return jobs[:10]


def ztteam_process_job(job: dict, model, output_dir: str, temp_dir: str) -> dict:
    name        = job["name"]
    output_path = os.path.join(output_dir, f"{name}.mp4")
    if os.path.exists(output_path):
        size_mb = os.path.getsize(output_path) / 1024 / 1024
        print(f"[ZTTeam] Skip '{name}': da ton tai ({size_mb:.1f} MB)")
        return {"name": name, "success": True, "output": output_path, "size_mb": size_mb, "skipped": True}
    try:
        words = ztteam_transcribe(model, job["audio"])
        if not words:
            return {"name": name, "success": False, "error": "Transcribe ra 0 words"}

        ok = ztteam_render_video(
            image_path  = job["image"],
            audio_path  = job["audio"],
            words       = words,
            output_path = output_path,
            temp_dir    = temp_dir,
        )

        if not ok:
            return {"name": name, "success": False, "error": "FFmpeg render thất bại"}

        size_mb = os.path.getsize(output_path) / 1024 / 1024
        return {"name": name, "success": True, "output": output_path, "size_mb": size_mb}

    except Exception as e:
        return {"name": name, "success": False, "error": str(e)}


def ztteam_run(input_dir: str, output_dir: str, temp_dir: str, max_workers: int):
    start_time = time.time()

    print("\n╔══════════════════════════════════╗")
    print("║   ZTTeam Batch Video Maker       ║")
    print("║   Audio + Image → MP4 + Sub      ║")
    print("╚══════════════════════════════════╝\n")

    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(temp_dir,   exist_ok=True)

    jobs = ztteam_scan_jobs(input_dir)
    if not jobs:
        print("[ZTTeam] Không có job nào. Thoát.")
        sys.exit(0)

    print(f"[ZTTeam] Tìm thấy {len(jobs)} jobs\n")

    model = ztteam_load_model()
    print()

    results = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(
                ztteam_process_job, job, model, output_dir, temp_dir
            ): job for job in jobs
        }
        with tqdm(total=len(jobs), desc="Processing", unit="video") as progress:
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
                progress.update(1)
                status = "✅" if result["success"] else "❌"
                progress.write(f"  {status} {result['name']}")

    elapsed      = time.time() - start_time
    success_list = [r for r in results if r["success"]]
    fail_list    = [r for r in results if not r["success"]]

    print("\n─────────────────────────────────")
    print("📊 KẾT QUẢ")
    print("─────────────────────────────────")
    for r in sorted(results, key=lambda x: x["name"]):
        if r.get("skipped"):
            print(f"  ⏭️  {r['name']}.mp4  (skipped)")
        elif r["success"]:
            print(f"  ✅ {r['name']}.mp4  ({r.get('size_mb', 0):.1f} MB)")
        else:
            print(f"  ❌ {r['name']}  → {r.get('error', 'unknown')}")
    print("─────────────────────────────────")
    print(f"  Tổng      : {len(jobs)} videos")
    print(f"  Thành công: {len(success_list)}")
    print(f"  Thất bại  : {len(fail_list)}")
    print(f"  Thời gian : {elapsed:.0f}s")
    print("─────────────────────────────────\n")


def ztteam_parse_args():
    cfg = ZTTEAM_BATCH_CONFIG
    parser = argparse.ArgumentParser(description="ZTTeam Batch Video Maker")
    parser.add_argument("--input",   default=cfg["input_dir"])
    parser.add_argument("--output",  default=cfg["output_dir"])
    parser.add_argument("--workers", type=int, default=cfg["max_workers"])
    return parser.parse_args()


if __name__ == "__main__":
    args = ztteam_parse_args()
    ztteam_run(
        input_dir   = args.input,
        output_dir  = args.output,
        temp_dir    = ZTTEAM_BATCH_CONFIG["temp_dir"],
        max_workers = args.workers,
    )
