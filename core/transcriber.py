"""
ZTTeam Transcriber
Dùng faster-whisper transcribe audio → word-level timestamps
"""

import os
from faster_whisper import WhisperModel
from config import ZTTEAM_WHISPER_CONFIG


def ztteam_load_model() -> WhisperModel:
    """
    Load Whisper model 1 lần duy nhất, dùng chung cho toàn batch.
    M1 Mac dùng cpu + int8 là tối ưu nhất hiện tại.
    """
    print(f"[ZTTeam] Loading Whisper model: {ZTTEAM_WHISPER_CONFIG['model']}...")

    model = WhisperModel(
        ZTTEAM_WHISPER_CONFIG["model"],
        device=ZTTEAM_WHISPER_CONFIG["device"],
        compute_type=ZTTEAM_WHISPER_CONFIG["compute_type"],
    )

    print("[ZTTeam] Model loaded OK")
    return model


def ztteam_transcribe(model: WhisperModel, audio_path: str) -> list:
    """
    Transcribe file audio → danh sách words có timestamp chính xác.

    Args:
        model     : WhisperModel đã load
        audio_path: đường dẫn file audio

    Returns:
        list of dict [{ word, start, end }]
    """
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"[ZTTeam] Không tìm thấy audio: {audio_path}")

    segments_generator, _ = model.transcribe(
        audio_path,
        language=ZTTEAM_WHISPER_CONFIG["language"],
        word_timestamps=ZTTEAM_WHISPER_CONFIG["word_timestamps"],
        vad_filter=ZTTEAM_WHISPER_CONFIG["vad_filter"],
        beam_size=ZTTEAM_WHISPER_CONFIG["beam_size"],
    )

    
    words = []
    for segment in segments_generator:
        if not segment.words:
            continue
        for w in segment.words:
            words.append({
                "word" : w.word.strip(),
                "start": round(w.start, 3),
                "end"  : round(w.end,   3),
            })

    print(f"[ZTTeam] Transcribed {len(words)} words from {os.path.basename(audio_path)}")
    return words
