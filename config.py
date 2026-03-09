import os

ZTTEAM_FONT_PATH = "/Users/haotran/Library/Fonts/Futura Extra Black font.ttf"
ZTTEAM_FONT_NAME = "Futura XBlk BT"

ZTTEAM_SUBTITLE_STYLE = {
    "font_path"           : ZTTEAM_FONT_PATH,
    "font_name"           : ZTTEAM_FONT_NAME,
    "font_size"           : 58,
    "bold"                : 1,
    "primary_color"       : "&H00FFFFFF",
    "highlight_color"     : "&H0000FFFF",
    "outline_color"       : "&H00000000",
    "shadow_color"        : "&HA0000000",
    "primary_color_hex"   : "white",
    "highlight_color_hex" : "yellow",
    "outline_color_hex"   : "black",
    "outline_size"        : 3,
    "shadow_size"         : 2,
    "alignment"           : 2,
    "margin_v"            : 100,
    "margin_l"            : 60,
    "margin_r"            : 60,
    "max_words_per_line"  : 5,
    "max_chars_per_line"  : 25,
}

ZTTEAM_VIDEO_CONFIG = {
    "resolution_w"  : 1080,
    "resolution_h"  : 1080,
    "fps"           : 30,
    "video_codec"   : "libx264",
    "audio_codec"   : "aac",
    "crf"           : 18,
    "preset"        : "slow",
    "audio_bitrate" : "192k",
    "max_duration"  : 59,
}

ZTTEAM_WHISPER_CONFIG = {
    "model"           : "medium",
    "language"        : "en",
    "device"          : "cpu",
    "compute_type"    : "int8",
    "word_timestamps" : True,
    "vad_filter"      : True,
    "beam_size"       : 5,
}

ZTTEAM_BATCH_CONFIG = {
    "input_dir"  : "input",
    "output_dir" : "output",
    "temp_dir"   : "temp",
    "max_workers": 2,
}

ZTTEAM_FFMPEG_PATH  = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
ZTTEAM_FFPROBE_PATH = "/opt/homebrew/opt/ffmpeg-full/bin/ffprobe"
