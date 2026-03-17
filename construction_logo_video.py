from moviepy.editor import *
import numpy as np

# -----------------------
# PATHS
# -----------------------
IMAGE_PATH = "Chole house logo.png"
AUDIO_PATH = "audio (34).mp3"
OUTPUT = "final_video.mp4"


# ===============================
# VIDEO SETTINGS
# ===============================
W, H = 720, 1280          # 9:16
FPS = 30
TOTAL_DURATION = 12
PAN_DURATION = 7
ZOOM_DURATION = TOTAL_DURATION - PAN_DURATION
CROSSFADE_DURATION = 0.7   # 👈 change this only if needed

# ===============================
# AUDIO
# ===============================
audio = AudioFileClip(AUDIO_PATH).subclip(0, TOTAL_DURATION)

# ===============================
# ORIGINAL IMAGE
# ===============================
img_original = ImageClip(IMAGE_PATH)

# ======================================================
# EFFECT 1 → FULL 9:16 RIGHT → LEFT PAN
# ======================================================
img_pan = img_original.copy()

scale_factor = H / img_pan.h
img_pan = img_pan.resize(scale_factor)

pan_start_x = 0
pan_end_x = W - img_pan.w

def pan_position(t):
    x = pan_start_x + (pan_end_x - pan_start_x) * (t / PAN_DURATION)
    return (x, "center")

pan_clip = (
    img_pan
    .set_position(pan_position)
    .set_duration(PAN_DURATION)
    .fadeout(CROSSFADE_DURATION)
)

pan_clip = CompositeVideoClip(
    [pan_clip],
    size=(W, H)
)

# ======================================================
# EFFECT 2 → ORIGINAL 1:1 SIMPLE ZOOM IN
# ======================================================
img_zoom = img_original.copy()
img_zoom = img_zoom.resize(width=600)

TARGET_ZOOM = 2.1   # 👈 manual control

def simple_zoom(t):
    return 1 + (TARGET_ZOOM - 1) * (t / ZOOM_DURATION)

zoom_clip = (
    img_zoom
    .resize(simple_zoom)
    .set_position("center")
    .set_duration(ZOOM_DURATION)
    .fadein(CROSSFADE_DURATION)
)

zoom_clip = CompositeVideoClip(
    [zoom_clip],
    size=(W, H),
    bg_color=(0, 0, 0)
)

# ===============================
# FINAL VIDEO
# ===============================
final_video = concatenate_videoclips(
    [pan_clip, zoom_clip],
    method="compose",
    padding=-CROSSFADE_DURATION
).set_audio(audio)

# ===============================
# EXPORT
# ===============================
final_video.write_videofile(
    OUTPUT,
    fps=FPS,
    codec="libx264",
    audio_codec="aac"
)

# ===============================
# VIDEO SETTINGS
# ===============================
# W, H = 720, 1280          # MUST be even
# FPS = 30
# TOTAL_DURATION = 12
# PAN_DURATION = 7
# ZOOM_DURATION = TOTAL_DURATION - PAN_DURATION
# CROSSFADE_DURATION = 0.7

# # ===============================
# # AUDIO
# # ===============================
# audio = AudioFileClip(AUDIO_PATH).subclip(0, TOTAL_DURATION)

# # ===============================
# # ORIGINAL IMAGE
# # ===============================
# img_original = ImageClip(IMAGE_PATH)

# # ======================================================
# # EFFECT 1 → FULL 9:16 PAN
# # ======================================================
# img_pan = img_original.copy()
# img_pan = img_pan.resize(height=H)   # cover vertically

# pan_start_x = 0
# pan_end_x = W - img_pan.w

# def pan_position(t):
#     x = pan_start_x + (pan_end_x - pan_start_x) * (t / PAN_DURATION)
#     return (x, "center")

# pan_clip = (
#     img_pan
#     .set_position(pan_position)
#     .set_duration(PAN_DURATION)
#     .fadeout(CROSSFADE_DURATION)
# )

# pan_clip = CompositeVideoClip([pan_clip], size=(W, H))

# # ======================================================
# # EFFECT 2 → SHAKE-FREE SMOOTH ZOOM IN (1:1)
# # ======================================================

# # 🔒 IMPORTANT: EVEN WIDTH TO PREVENT SHAKE
# BASE_WIDTH = 640   # even number only
# img_zoom = img_original.copy().resize(width=BASE_WIDTH)

# TARGET_ZOOM = 2.2  # 👈 easy manual control

# def smooth_zoom(t):
#     progress = t / ZOOM_DURATION
#     return 1 + (TARGET_ZOOM - 1) * progress

# zoom_clip = (
#     img_zoom
#     .resize(smooth_zoom)
#     .set_position(("center", "center"))
#     .set_duration(ZOOM_DURATION)
#     .fadein(CROSSFADE_DURATION)
# )

# zoom_clip = CompositeVideoClip(
#     [zoom_clip],
#     size=(W, H),
#     bg_color=(0, 0, 0)
# )

# # ===============================
# # FINAL VIDEO
# # ===============================
# final_video = concatenate_videoclips(
#     [pan_clip, zoom_clip],
#     method="compose",
#     padding=-CROSSFADE_DURATION
# ).set_audio(audio)

# # ===============================
# # EXPORT
# # ===============================
# final_video.write_videofile(
#     OUTPUT,
#     fps=FPS,
#     codec="libx264",
#     audio_codec="aac"
# )
