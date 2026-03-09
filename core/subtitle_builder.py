import os
from config import ZTTEAM_SUBTITLE_STYLE, ZTTEAM_VIDEO_CONFIG


def ztteam_group_words(words: list) -> list:
    """
    Gom words thành từng line subtitle.
    Ngắt khi đạt max_words, max_chars, hoặc khoảng lặng > 0.4s.
    """
    max_words = ZTTEAM_SUBTITLE_STYLE["max_words_per_line"]
    max_chars = ZTTEAM_SUBTITLE_STYLE["max_chars_per_line"]

    lines         = []
    current_line  = []
    current_chars = 0

    for i, word in enumerate(words):
        current_line.append(word)
        current_chars += len(word["word"]) + 1

        is_last        = (i == len(words) - 1)
        has_long_pause = (
            not is_last
            and words[i + 1]["start"] - word["end"] > 0.4
        )
        is_max_words = len(current_line) >= max_words
        is_max_chars = current_chars >= max_chars

        if is_last or has_long_pause or is_max_words or is_max_chars:
            lines.append(current_line)
            current_line  = []
            current_chars = 0

    return lines


def ztteam_seconds_to_ass(seconds: float) -> str:
    """
    Convert float seconds sang ASS timestamp H:MM:SS.CC
    """
    h  = int(seconds // 3600)
    m  = int((seconds % 3600) // 60)
    s  = int(seconds % 60)
    cs = int(round((seconds - int(seconds)) * 100))
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def ztteam_generate_ass(words: list, output_path: str) -> str:
    """
    Tạo file .ass với highlight từng từ dùng ASS override tags.

    Kỹ thuật:
    - Mỗi line tạo nhiều Dialogue events cùng start/end time
    - Event đầu: toàn dòng màu trắng (base layer)
    - Mỗi event tiếp theo: cùng thời gian của từng từ,
      build text với từ đó màu vàng, còn lại màu trắng
    - ASS renderer tự handle font metrics → position luôn khớp
    """
    s  = ZTTEAM_SUBTITLE_STYLE
    vw = ZTTEAM_VIDEO_CONFIG["resolution_w"]
    vh = ZTTEAM_VIDEO_CONFIG["resolution_h"]

    white  = "FFFFFF"
    yellow = "00FFFF"
    black  = "000000"

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {vw}
PlayResY: {vh}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{s['font_name']},{s['font_size']},&H00{white},&H00{yellow},&H00{black},&H80{black},{s['bold']},0,0,0,100,100,0,0,1,{s['outline_size']},{s['shadow_size']},{s['alignment']},{s['margin_l']},{s['margin_r']},{s['margin_v']},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    lines  = ztteam_group_words(words)
    events = []

    for line_words in lines:
        if not line_words:
            continue

        line_start = line_words[0]["start"]
        line_end   = line_words[-1]["end"]

        t_line_start = ztteam_seconds_to_ass(line_start)
        t_line_end   = ztteam_seconds_to_ass(line_end)

        # Event base: toàn dòng màu trắng
        base_text = " ".join(
            f"{{\\c&H00{white}&}}{w['word']}" for w in line_words
        )
        events.append(
            f"Dialogue: 0,{t_line_start},{t_line_end},Default,,0,0,0,,{base_text}"
        )

        # Event highlight: từng từ màu vàng đúng lúc nói
        for i, word in enumerate(line_words):
            t_w_start = ztteam_seconds_to_ass(word["start"])
            t_w_end   = ztteam_seconds_to_ass(word["end"])

            # build dòng: từ hiện tại vàng, còn lại trắng
            parts = []
            for j, w in enumerate(line_words):
                if j == i:
                    parts.append(f"{{\\c&H00{yellow}&}}{w['word']}")
                else:
                    parts.append(f"{{\\c&H00{white}&}}{w['word']}")

            highlight_text = " ".join(parts)

            events.append(
                f"Dialogue: 1,{t_w_start},{t_w_end},Default,,0,0,0,,{highlight_text}"
            )

    content = header + "\n".join(events) + "\n"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"[ZTTeam] ASS saved: {output_path}")
    return output_path
