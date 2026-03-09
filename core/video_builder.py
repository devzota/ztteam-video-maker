import os
import subprocess
from config import ZTTEAM_VIDEO_CONFIG, ZTTEAM_FFMPEG_PATH, ZTTEAM_FFPROBE_PATH
from core.subtitle_builder import ztteam_generate_ass


def ztteam_get_audio_duration(audio_path: str) -> float:
    cmd = [
        ZTTEAM_FFPROBE_PATH, "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        audio_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"[ZTTeam] ffprobe error: {result.stderr}")
    return float(result.stdout.strip())


def ztteam_render_video(
    image_path : str,
    audio_path : str,
    words      : list,
    output_path: str,
    temp_dir   : str = "temp",
) -> bool:
    cfg = ZTTEAM_VIDEO_CONFIG
    w   = cfg["resolution_w"]
    h   = cfg["resolution_h"]

    duration = min(
        ztteam_get_audio_duration(audio_path),
        cfg["max_duration"],
    )

    # generate ASS file vào temp/
    job_name = os.path.splitext(os.path.basename(output_path))[0]
    ass_path = os.path.join(temp_dir, f"{job_name}.ass")
    ztteam_generate_ass(words, ass_path)

    # escape ass path cho ffmpeg filter trên macOS
    ass_escaped = ass_path.replace("\\", "/")

    vf_filter = (
        f"scale={w}:{h}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h},"
        f"ass=filename='{ass_escaped}'"
    )

    cmd = [
        ZTTEAM_FFMPEG_PATH, "-y",
        "-loop", "1",
        "-framerate", str(cfg["fps"]),
        "-i", image_path,
        "-i", audio_path,
        "-vf", vf_filter,
        "-c:v", cfg["video_codec"],
        "-crf", str(cfg["crf"]),
        "-preset", cfg["preset"],
        "-c:a", cfg["audio_codec"],
        "-b:a", cfg["audio_bitrate"],
        "-t", str(duration),
        "-shortest",
        "-movflags", "+faststart",
        "-pix_fmt", "yuv420p",
        output_path,
    ]

    print(f"[ZTTeam] Rendering: {os.path.basename(output_path)}...")

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"[ZTTeam] FFmpeg error:\n{result.stderr[-2000:]}")
        return False

    # cleanup ass temp file
    if os.path.exists(ass_path):
        os.remove(ass_path)

    size_mb = os.path.getsize(output_path) / 1024 / 1024
    print(f"[ZTTeam] Done: {output_path} ({size_mb:.1f} MB)")
    return True
