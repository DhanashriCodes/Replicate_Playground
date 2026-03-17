import requests
import os
import replicate
from dotenv import load_dotenv
import random
import os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageStat,ImageFilter
from moviepy.editor import AudioFileClip,VideoFileClip,concatenate_videoclips


from datetime import datetime
import datetime 
import time
import json
import uuid
import cv2
import numpy as np
import math

import base64
import mimetypes



# Ensure output directory exists
OUTPUT_DIR = "output/images"
os.makedirs(OUTPUT_DIR, exist_ok=True)

VIDEO_DIR = "output/final_video"
os.makedirs(VIDEO_DIR, exist_ok=True)

VIDEO_FINAL_DIR = "output/final_video"
os.makedirs(VIDEO_FINAL_DIR, exist_ok=True)

AUDIO_DIR = "output/audio"
os.makedirs(VIDEO_FINAL_DIR, exist_ok=True)


ROOT = Path(__file__).resolve().parent
OUTPUT_FOLDER =ROOT/"outputs"
OUTPUT_FOLDER.mkdir(parents=True,exist_ok=True)






# Text to image using qwen model
def text_to_image(text):
    # Run Qwen Image model on Replicate
    output_urls = replicate.run(
        "qwen/qwen-image",
        input={
            "prompt": text,
            "go_fast": True,
            "guidance": 4,
            "strength": 0.9,
            "image_size": "optimize_for_quality",
            "lora_scale": 1,
            "aspect_ratio": "9:16",
            "output_format": "png",
            "enhance_prompt": True,
            "output_quality": 95,
            "negative_prompt": " Do not create logo, spelling mistakes,extra letters, avoid multiple lines",
            "num_inference_steps": 30
        }
    )

    image_url = output_urls[0]

    # Generate unique filename
    existing_files = os.listdir(OUTPUT_DIR)
    next_id = len(existing_files) + 1
    filename = f"img{next_id}.png"
    file_path = os.path.join(OUTPUT_DIR, filename)

    # Download & save the generated image
    img_data = requests.get(image_url).content
    with open(file_path, "wb") as handler:
        handler.write(img_data)

    # Return path relative to Flask app
    return f"output/images/{filename}"




#  Image to video using wan2.5
def image_to_video(image_url, prompt):
    output = replicate.run(
        "wan-video/wan-2.5-i2v",
        input={
            "image": image_url,
            "prompt": prompt,
            "duration": 10,
            "resolution": "480p",
            "negative_prompt": "",
            "enable_prompt_expansion": True
        }
    )

    # Replicate may return list, direct URL string, or FileOutput
    if isinstance(output, list):  
        video_url = output[0]

    elif hasattr(output, "url"):  
        # FileOutput → contains .url attribute
        video_url = output.url

    elif isinstance(output, str):  
        # Direct string
        video_url = output

    else:
        raise TypeError("Unexpected output type from Replicate model: " + str(type(output)))

    # Ensure output folder exists
    VIDEO_DIR = "output/final_video"
    os.makedirs(VIDEO_DIR, exist_ok=True)

    # Generate unique filename
    existing_files = os.listdir(VIDEO_DIR)
    next_id = len(existing_files) + 1
    filename = f"video{next_id}.mp4"
    file_path = os.path.join(VIDEO_DIR, filename)

    # Download video
    video_data = requests.get(video_url).content
    with open(file_path, "wb") as handler:
        handler.write(video_data)

    return f"output/final_video/{filename}"


def image_to_video_for_five_sec(image_uri, prompt):

    image_url = image_file_to_data_url(image_uri)

    output = replicate.run(
        "wan-video/wan-2.5-i2v",
        input={
            "image": image_url,
            "prompt": prompt,
            "duration": 5,
            "resolution": "480p",
            "negative_prompt": "no lip movement of news reporter. no extra lip movement of girl",
            "enable_prompt_expansion": True
        }
    )

    # Replicate may return list, direct URL string, or FileOutput
    if isinstance(output, list):  
        video_url = output[0]

    elif hasattr(output, "url"):  
        # FileOutput → contains .url attribute
        video_url = output.url

    elif isinstance(output, str):  
        # Direct string
        video_url = output

    else:
        raise TypeError("Unexpected output type from Replicate model: " + str(type(output)))

    # Ensure output folder exists
    VIDEO_DIR = "output/final_video"
    os.makedirs(VIDEO_DIR, exist_ok=True)

    # Generate unique filename
    existing_files = os.listdir(VIDEO_DIR)
    next_id = len(existing_files) + 1
    filename = f"video{next_id}.mp4"
    file_path = os.path.join(VIDEO_DIR, filename)

    # Download video
    video_data = requests.get(video_url).content
    with open(file_path, "wb") as handler:
        handler.write(video_data)

    return f"output/final_video/{filename}"    





# For prompt generation using meta-llama
def prompt_generation(main_prompt, input_prompt):
    
    result = replicate.run(
        "meta/llama-4-scout-instruct",
        input={
            "top_k": 50,
            "top_p": 1,
            "prompt": input_prompt,
            "max_tokens": 1024,
            "min_tokens": 0,
            "temperature": 0.6,
            "system_prompt": main_prompt,
            "stop_sequences": "",
            "prompt_template": "",
            "presence_penalty": 0,
            "frequency_penalty": 0
        }
    )

    
    if isinstance(result, list):
        final_text = "".join(result).strip()
        return final_text


    if isinstance(result, str):
        return result.strip()

    return ""




def prompt_generation(main_prompt, input_prompt):
    
    result = replicate.run(
        "meta/llama-4-scout-instruct",
        input={
            "top_k": 50,
            "top_p": 1,
            "prompt": input_prompt,
            "max_tokens": 1024,
            "min_tokens": 0,
            "temperature": 0.6,
            "system_prompt": main_prompt,
            "stop_sequences": "",
            "prompt_template": "",
            "presence_penalty": 0,
            "frequency_penalty": 0
        }
    )

    
    if isinstance(result, list):
        final_text = "".join(result).strip()
        return final_text


    if isinstance(result, str):
        return result.strip()

    return ""





def text_to_speech(text):
    
    prediction = replicate.run(
        "minimax/speech-02-hd",
        input={
            "text": text,
            "pitch": 0,
            "speed": 1,
            "volume": 1,
            "bitrate": 128000,
            "channel": "mono",
            "emotion": "happy",
            "voice_id": "Wise_Woman",
            "sample_rate": 32000,
            "audio_format": "mp3",
            "language_boost": "Hindi",
            "subtitle_enable": False,
            "english_normalization": True
        }
    )

    print("Prediction Output:", prediction)
    audio_url = prediction

    
    file_id = uuid.uuid4().hex
    save_path = os.path.join(AUDIO_DIR, f"audio_{file_id}.mp3")

    
    r = requests.get(audio_url)
    with open(save_path, "wb") as f:
        f.write(r.content)

    print("Saved file as:", save_path)
    return save_path



def generate_video(audio_path, video_path):

    with open(audio_path, "rb") as audio_file, open(video_path, "rb") as video_file:

        output_url = replicate.run(
            "pixverse/lipsync",
            input={
                "audio": audio_file,
                "video": video_file
            }
        )

    unique_id = uuid.uuid4().hex
    save_path = os.path.join(VIDEO_DIR, f"video_{unique_id}.mp4")

    r = requests.get(output_url)
    with open(save_path, "wb") as f:
        f.write(r.content)

    return save_path






# For image to image using qwen/qwen-image-edit

def image_to_image_model(image_uri, input_prompt):

    """
    Takes:
      - image_url (string URL)
      - input_prompt (string)

    Returns:
      - local image path (string)
    """

    # 1️⃣ Call Replicate (returns list of URLs)
    output = replicate.run(
        "qwen/qwen-image-edit",
        input={
            "image": image_uri,                 # ✅ URL STRING
            "prompt": input_prompt,             # ✅ TEXT PROMPT
            "go_fast": True,
            "aspect_ratio": "9:16",             # you can add aspect ratio - "match_input_image"
            "output_format": "webp",
            "output_quality": 95
        }
    )

    # 2️⃣ Extract generated image URL
    if not output or not isinstance(output, list):
        raise ValueError("Invalid output from Replicate")

    generated_image_url = output[0]   # ✅ STRING URL

    # 3️⃣ Download image
    img_data = requests.get(generated_image_url).content

    # 4️⃣ Save locally
    filename = f"img_{uuid.uuid4().hex[:10]}.png"
    file_path = os.path.join(OUTPUT_DIR, filename)

    with open(file_path, "wb") as f:
        f.write(img_data)

    # 5️⃣ Return relative path for Flask
    return f"output/images/{filename}"


# For adding audio
def add_audio(video_path,audio_path):

        video = VideoFileClip(video_path)
        audio = AudioFileClip(audio_path)

        # Match audio to video length
        if audio.duration > video.duration:
            audio = audio.subclip(0, video.duration)
        else:
            audio = audio.audio_loop(duration=video.duration)

        final_video = video.set_audio(audio)

        # Unique output filename
        unique_id = uuid.uuid4().hex[:10]
        output_path = os.path.join(VIDEO_FINAL_DIR, f"final_{unique_id}.mp4")

        final_video.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac",
            fps=video.fps
        )

        # Clean up
        video.close()
        audio.close()

        return output_path



def add_audio_loop_video(video_path, audio_path):

    video = VideoFileClip(video_path)
    audio = AudioFileClip(audio_path)

    audio_duration = audio.duration
    video_duration = video.duration

    # Loop ONLY the video to match audio length
    if video_duration < audio_duration:
        loops = math.ceil(audio_duration / video_duration)
        looped_video = concatenate_videoclips([video] * loops)
    else:
        looped_video = video.subclip(0, audio_duration)

    # Final video trimmed to match audio duration
    looped_video = looped_video.subclip(0, audio_duration)

    # Add audio (Do NOT loop audio)
    final_video = looped_video.set_audio(audio)

    # Unique filename
    unique_id = uuid.uuid4().hex[:10]
    output_path = os.path.join(VIDEO_FINAL_DIR, f"final_{unique_id}.mp4")

    final_video.write_videofile(
        output_path,
        codec="libx264",
        audio_codec="aac",
        fps=video.fps
    )

    # Cleanup
    video.close()
    audio.close()
    looped_video.close()

    return output_path


#  For add the business top left wrapped(side)
def add_business_name_top_left_wrapped(business_name, image_path):
    """
    Adds the business name in the TOP-LEFT area, wrapped
    so it never exceeds 40% of the image width.
    """

    GOLD_COLOR = (212, 175, 55)
    STROKE_COLOR = (0, 0, 0)
    STROKE_WIDTH = 2

    FONT_DIR = r"C:\Playground_replicate_AI\FONTS img"

    image = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(image)

    # Load fonts
    fonts = [os.path.join(FONT_DIR, f) for f in os.listdir(FONT_DIR)
             if f.lower().endswith((".ttf", ".otf"))]

    if not fonts:
        raise FileNotFoundError(f"No fonts found in {FONT_DIR}")

    font_path = random.choice(fonts)

    # Font selection
    font_size = max(55, image.width // 30)
    font = ImageFont.truetype(font_path, font_size)

    # ---------- WRAP SETTINGS ----------
    max_text_width = int(image.width * 0.40)  # 40% of the image width
    padding_x = int(image.width * 0.03)
    padding_y = int(image.height * 0.03)

    # --- Safe text width measurement using getbbox ---
    def measure_width(text):
        if not text:
            return 0
        bbox = font.getbbox(text)
        return bbox[2] - bbox[0]  # width

    # --------- TEXT WRAPPING FUNCTION ----------
    def wrap_text(text, font, max_width):
        words = text.split()
        lines = []
        current_line = ""

        for word in words:
            test_line = current_line + " " + word if current_line else word
            w = measure_width(test_line)

            if w <= max_width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word

        if current_line:
            lines.append(current_line)

        return lines

    # Wrap business name text
    lines = wrap_text(business_name, font, max_text_width)

    # -------- DRAW WRAPPED TEXT --------
    y = padding_y

    for line in lines:
        draw.text(
            (padding_x, y),
            line,
            font=font,
            fill=GOLD_COLOR,
            stroke_width=STROKE_WIDTH,
            stroke_fill=STROKE_COLOR
        )

        # line height measurement
        bbox = font.getbbox(line)
        line_h = bbox[3] - bbox[1]

        y += line_h + 5

    # Save output
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    unique_id = uuid.uuid4().hex[:12]
    ext = os.path.splitext(image_path)[1].lower()

    filename = f"top_left_wrapped_{unique_id}{ext}"
    output_path = os.path.join(OUTPUT_DIR, filename)

    image.save(output_path, quality=95)

    return output_path




# For text to image using flux model
def text_to_image_flux(prompt):
    output_urls = replicate.run(
    "black-forest-labs/flux-schnell",
    input={
        "prompt": prompt,
        "go_fast": True,
        "megapixels": "1",
        "num_outputs": 1,
        "aspect_ratio": "9:16",
        "output_format": "webp",
        "output_quality": 80,
        "num_inference_steps": 4
    }
)

    image_url = output_urls[0]

    # Generate unique filename
    existing_files = os.listdir(OUTPUT_DIR)
    next_id = len(existing_files) + 1
    filename = f"img{next_id}.png"
    file_path = os.path.join(OUTPUT_DIR, filename)

    # Download & save the generated image
    img_data = requests.get(image_url).content
    with open(file_path, "wb") as handler:
        handler.write(img_data)

    return file_path


# For create the image url
def create_image_url(file_path):
    headers = {
    "User-Agent": "curl/8.0.1" 
    }

    with open(file_path, "rb") as f:
        response = requests.post(
            "https://0x0.st",
            files={"file": f},
            headers=headers
        )

    return response.text.strip()


# For image to video generation using pixverse model for 8 seconds
def image_to_video_generation_pixverse(image_uri,prompt):

    image_url = image_file_to_data_url(image_uri)



    output = replicate.run(
        "pixverse/pixverse-v5",
        input={
            "image": image_url,
            "prompt": prompt,
            "quality": "540p",
            "duration": 8,
            "aspect_ratio": "9:16",
            "negative_prompt": ""
        }
    )

    # output is a direct URL string
    print("Video URL:", output)

    # Download the video
    video_data = requests.get(output).content

    # Generate UNIQUE filename
    existing_files = os.listdir(VIDEO_DIR)
    next_id = len(existing_files) + 1
    filename = f"video_{next_id}.mp4"
    file_path = os.path.join(VIDEO_DIR, filename)

    # Save file
    with open(file_path, "wb") as f:
        f.write(video_data)

    return file_path








# For image to video generation using pixverse model for 5 sceonds video
def image_to_video_generation_pixverse_for_five_sec(image_uri,prompt):



    output = replicate.run(
        "pixverse/pixverse-v5",
        input={
            "image": image_uri,
            "effect": "None",
            "prompt": prompt,
            "quality": "540p",
            "duration": 5,
            "aspect_ratio": "9:16",
            "negative_prompt": ""
        }
    )

    # output is a direct URL string
    print("Video URL:", output)

    # Download the video
    video_data = requests.get(output).content

    # Generate UNIQUE filename
    existing_files = os.listdir(VIDEO_DIR)
    next_id = len(existing_files) + 1
    filename = f"video_{next_id}.mp4"
    file_path = os.path.join(VIDEO_DIR, filename)

    # Save file
    with open(file_path, "wb") as f:
        f.write(video_data)

    return file_path







#
def get_avg_brightness(image, region_height_ratio=0.25):
    """Compute average brightness in bottom region of image."""
    width, height = image.size
    region = image.crop((0, int(height * (1 - region_height_ratio)), width, height))
    stat = ImageStat.Stat(region)
    r, g, b = stat.mean[:3]
    # Perceptual brightness formula
    brightness = 0.2126*r + 0.7152*g + 0.0722*b
    return brightness

def choose_contrasting_color(brightness):
    """Choose text color based on brightness."""

    WHITE       = (255, 255, 255)
    # GOLD        = (212, 175, 55)
    # GOLDEN_YELL = (255, 215, 0)
    TEXT_COLORS = [WHITE]
    if brightness > 180:
        # Light background → prefer dark colors
        return random.choice([WHITE])
    elif brightness < 80:
        # Dark background → prefer light colors
        return random.choice([WHITE])
    else:
        # Mid brightness → neutral goldish tones
        return random.choice([WHITE])

def measure_line(s, font, draw):
    bbox = draw.textbbox((0, 0), s, font=font)
    return bbox[2]-bbox[0], bbox[3]-bbox[1]

def wrap_text(text, font, max_width, draw):
    words, lines, line = text.split(), [], ""
    for w in words:
        test = (line + " " + w).strip()
        lw, _ = measure_line(test, font, draw)
        if lw <= max_width or not line:
            line = test
        else:
            lines.append(line)
            line = w
    if line:
        lines.append(line)
    return lines

def measure_block(lines, font, draw):
    line_spacing = int(font.size * 0.05)
    total_h, max_w = 0, 0
    for ln in lines:
        lw, lh = measure_line(ln, font, draw)
        total_h += lh
        max_w = max(max_w, lw)
    total_h += line_spacing * max(0, len(lines)-1)
    return max_w, total_h, line_spacing

# Border color auto-adjust
def color_brightness(color):
    r, g, b = color
    return 0.2126*r + 0.7152*g + 0.0722*b


def add_caption_text(business_name, image_path):
    """
    Adds caption text with random font, automatic contrast color,
    and saves output with a unique file ID.
    """

    FONT_DIR = r"C:\Playground_replicate_AI\FONTS img"
    image = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(image)

    fonts = [os.path.join(FONT_DIR, f) for f in os.listdir(FONT_DIR)
             if f.lower().endswith((".ttf", ".otf"))]

    if not fonts:
        raise FileNotFoundError(f"No fonts found in {FONT_DIR}")

    font_path = random.choice(fonts)

    brightness = get_avg_brightness(image)
    text_color = choose_contrasting_color(brightness)

    base_font_size = max(20, image.width // 15)
    font = ImageFont.truetype(font_path, base_font_size)

    margin = int(image.width * 0.1)
    max_width = image.width - (2 * margin)
    lines = wrap_text(business_name, font, max_width, draw)

    block_w, block_h, line_spacing = measure_block(lines, font, draw)

    y = image.height - block_h - int(base_font_size * 1.5)
    stroke_width = 2
    stroke_color = (0, 0, 0)

    for line in lines:
        lw, lh = measure_line(line, font, draw)
        x = (image.width - lw) / 2

        # Stroke (border)
        for dx in range(-stroke_width, stroke_width + 1):
            for dy in range(-stroke_width, stroke_width + 1):
                if dx != 0 or dy != 0:
                    draw.text((x + dx, y + dy), line, font=font, fill=stroke_color)

        draw.text((x, y), line, font=font, fill=text_color)
        for line in lines:
            lw, lh = measure_line(line, font, draw)
            x = (image.width - lw) / 2

            # Stroke (border)
            for dx in range(-stroke_width, stroke_width + 1):
                for dy in range(-stroke_width, stroke_width + 1):
                    if dx != 0 or dy != 0:
                        draw.text((x + dx, y + dy), line, font=font, fill=stroke_color)

    draw.text((x, y), line, font=font, fill=text_color)

    # 🔥 Reduce line spacing (fixes extra gaps)
    y += int(font.size * 0.85)


    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    # -----------------------------
    #  GENERATE UNIQUE FILE NAME
    # -----------------------------
    unique_id = uuid.uuid4().hex[:12]   # 12-char unique ID
    ext = os.path.splitext(image_path)[1].lower()

    filename = f"captioned_{unique_id}{ext}"
    output_path = os.path.join(OUTPUT_FOLDER, filename)

    image.save(output_path, quality=95)

    return output_path

############################################################
#  CAPTION FUNCTION — Smooth Pulse Zoom + Safe Wrapping
############################################################


def cv2_font_scale(px):
    return px / 30.0

def wrap_text_cv(text, font, scale, thickness, max_width):

    words = str(text).split()
    lines, current = [], ""
    for w in words:
        test = current + " " + w if current else w
        if cv2.getTextSize(test, font, scale, thickness)[0][0] <= max_width:
            current = test
        else:
            lines.append(current)
            current = w
    if current:
        lines.append(current)
    return lines



def image_file_to_data_url(file_path):
    mime_type, _ = mimetypes.guess_type(file_path)
    if not mime_type:
        mime_type = "image/png"

    with open(file_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")

    return f"data:{mime_type};base64,{encoded}"





# def add_pulse_caption(
#     input_path,
#     output_path,
#     caption_text,
#     font_size=48,
#     thickness=4,
#     pulse_strength=0.12,
#     pulse_speed=0.18,
#     text_start_time=0.0,
#     pulse_start_time=0.0
# ):
#     caption_text = caption_text
#     cap = cv2.VideoCapture(input_path)

#     if not cap.isOpened():
#         print("❌ Cannot open input video")
#         return input_path

#     fps = int(cap.get(cv2.CAP_PROP_FPS))
#     width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

#     temp_no_audio = "temp_no_audio_caption.mp4"
#     out = cv2.VideoWriter(temp_no_audio, cv2.VideoWriter_fourcc(*'mp4v'), fps, (width, height))

#     font = cv2.FONT_HERSHEY_SIMPLEX
#     base_scale = cv2_font_scale(font_size)
#     max_width = int(width * 0.85)

#     frame_index = 0
#     text_start_frame = int(text_start_time * fps)
#     pulse_start_frame = int(pulse_start_time * fps)

#     while True:
#         ret, frame = cap.read()
#         if not ret:
#             break

#         if frame_index < text_start_frame:
#             out.write(frame)
#             frame_index += 1
#             continue

#         # PULSE ANIMATION
#         if frame_index >= pulse_start_frame:
#             pulse = (np.sin((frame_index - pulse_start_frame) * pulse_speed) + 1) / 2
#         else:
#             pulse = 0

#         scale_factor = 1 + pulse_strength * pulse

#         # CREATE TEXT BLOCK
#         overlay = np.zeros((height, width, 4), dtype=np.uint8)
#         lines = wrap_text_cv(caption_text, font, base_scale, thickness, max_width)

#         line_height = int(font_size * 1.25)
#         block_height = len(lines) * line_height
#         y = height - block_height - 50

#         for line in lines:
#             text_w = cv2.getTextSize(line, font, base_scale, thickness)[0][0]
#             x = (width - text_w) // 2

#             cv2.putText(
#                 overlay, line, (x, y),
#                 font, base_scale,
#                 (255, 255, 255, 255),
#                 thickness, cv2.LINE_AA
#             )
#             y += line_height

#         # APPLY ZOOM
#         scaled_w = int(width * scale_factor)
#         scaled_h = int(height * scale_factor)
#         scaled_overlay = cv2.resize(overlay, (scaled_w, scaled_h), interpolation=cv2.INTER_LINEAR)

#         # CENTER
#         x_offset = (width - scaled_w) // 2
#         y_offset = (height - scaled_h) // 2

#         final_overlay = np.zeros((height, width, 4), dtype=np.uint8)

#         # SAFE CROPPING
#         y1 = max(0, y_offset)
#         y2 = min(height, y_offset + scaled_h)
#         x1 = max(0, x_offset)
#         x2 = min(width, x_offset + scaled_w)

#         oy1 = y1 - y_offset
#         oy2 = oy1 + (y2 - y1)
#         ox1 = x1 - x_offset
#         ox2 = ox1 + (x2 - x1)

#         final_overlay[y1:y2, x1:x2] = scaled_overlay[oy1:oy2, ox1:ox2]

#         # MERGE
#         frame_bgra = cv2.cvtColor(frame, cv2.COLOR_BGR2BGRA)
#         alpha = final_overlay[:, :, 3] / 255.0

#         for c in range(3):
#             frame_bgra[:, :, c] = frame_bgra[:, :, c] * (1 - alpha) + final_overlay[:, :, c] * alpha

#         out.write(cv2.cvtColor(frame_bgra, cv2.COLOR_BGRA2BGR))
#         frame_index += 1

#     cap.release()
#     out.release()

#     # ADD AUDIO BACK
#     video_original = VideoFileClip(input_path)
#     video_processed = VideoFileClip(temp_no_audio)

#     if video_original.audio:
#         video_processed = video_processed.set_audio(video_original.audio)

#     video_processed.write_videofile(output_path, codec="libx264", audio_codec="aac")
#     os.remove(temp_no_audio)

#     return output_path





def add_pulse_caption(
    input_path,
    output_path,
    caption_text,
    font_size=48,
    thickness=4,
    pulse_strength=0.12,
    pulse_speed=0.18,
    text_start_time=0.0,
    pulse_start_time=0.0
):

    FONT_DIR = r"C:\Playground_replicate_AI\FONTS img"

    # FIX: GOLD MUST BE RGBA, NOT RGB
    GOLD = (212,175,55)# GOLDEN TEXT COLOR (RGBA)
    STROKE = (0, 0, 0, 255)        # BLACK OUTLINE (RGBA)

    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        print("❌ Cannot open input video")
        return input_path

    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    temp_no_audio = "temp_no_audio_caption.mp4"
    out = cv2.VideoWriter(temp_no_audio, cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))

    fonts = [os.path.join(FONT_DIR, f) for f in os.listdir(FONT_DIR)
             if f.lower().endswith((".ttf", ".otf"))]
    font_path = random.choice(fonts)
    base_font = ImageFont.truetype(font_path, font_size)

    def wrap(text):
        words = text.split()
        lines, current = [], ""
        for w in words:
            test = (current + " " + w).strip()
            if base_font.getlength(test) <= width * 0.85:
                current = test
            else:
                lines.append(current)
                current = w
        if current:
            lines.append(current)
        return lines

    lines = wrap(caption_text)
    line_height = int(font_size * 1.25)
    total_height = len(lines) * line_height
    bottom_y = height - total_height - 60

    frame_index = 0
    pulse_start = int(pulse_start_time * fps)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_index >= pulse_start:
            pulse = (np.sin((frame_index - pulse_start) * pulse_speed) + 1) / 2
        else:
            pulse = 0

        scale_factor = 1 + (pulse_strength * pulse)

        pil_overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(pil_overlay)

        y = bottom_y
        for line in lines:
            text_w = base_font.getlength(line)
            x = int((width - text_w) / 2)

            draw.text(
                (x, y),
                line,
                font=base_font,
                fill=GOLD,          # FIXED GOLD COLOR
                stroke_width=4,
                stroke_fill=STROKE  # OUTLINE
            )
            y += line_height

        # Convert PIL RGBA → OpenCV BGRA (prevents color shift)
        overlay_np = cv2.cvtColor(np.array(pil_overlay), cv2.COLOR_RGBA2BGRA)


        sw = int(width * scale_factor)
        sh = int(height * scale_factor)
        scaled_overlay = cv2.resize(overlay_np, (sw, sh), interpolation=cv2.INTER_LINEAR)

        final_overlay = np.zeros((height, width, 4), dtype=np.uint8)

        ox = (width - sw) // 2
        oy = (height - sh) // 2

        y1, y2 = max(0, oy), min(height, oy + sh)
        x1, x2 = max(0, ox), min(width, ox + sw)
        sy1, sy2 = y1 - oy, y1 - oy + (y2 - y1)
        sx1, sx2 = x1 - ox, x1 - ox + (x2 - x1)

        final_overlay[y1:y2, x1:x2] = scaled_overlay[sy1:sy2, sx1:sx2]

        frame_bgra = cv2.cvtColor(frame, cv2.COLOR_BGR2BGRA)
        alpha = final_overlay[:, :, 3] / 255.0

        for c in range(3):
            frame_bgra[:, :, c] = frame_bgra[:, :, c] * (1 - alpha) + final_overlay[:, :, c] * alpha

        out.write(cv2.cvtColor(frame_bgra, cv2.COLOR_BGRA2BGR))
        frame_index += 1

    cap.release()
    out.release()

    original = VideoFileClip(input_path)
    captioned = VideoFileClip(temp_no_audio).set_audio(original.audio)

    captioned.write_videofile(output_path, codec="libx264", audio_codec="aac")
    os.remove(temp_no_audio)

    return output_path


def add_caption_to_video(video_path, output_path, caption_text, font_size=40, thickness=3):

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("❌ Cannot open video")
        return video_path

    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    temp_video = "temp_caption_no_audio.mp4"
    out = cv2.VideoWriter(temp_video, cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))

    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = font_size / 30
    max_width = int(width * 0.90)

    # ---------- WRAP TEXT ----------
    def wrap(text):
        words = str(text).split()
        lines, current = [], ""
        for w in words:
            test = (current + " " + w).strip()
            if cv2.getTextSize(test, font, scale, thickness)[0][0] <= max_width:
                current = test
            else:
                lines.append(current)
                current = w
        if current:
            lines.append(current)
        return lines

    lines = wrap(caption_text)

    # ---------- SHRINK FONT UNTIL FITS ----------
    while True:
        largest_line = max(lines, key=lambda l: cv2.getTextSize(l, font, scale, thickness)[0][0])
        if cv2.getTextSize(largest_line, font, scale, thickness)[0][0] <= max_width:
            break
        scale = max(scale - 0.05, 0.3)
        lines = wrap(caption_text)

    # ---------- NORMAL LINE SPACING FIX ----------
    base_h = cv2.getTextSize("A", font, scale, thickness)[0][1]
    line_spacing = int(base_h * 0.20)     # 20% spacing (normal look)
    line_height = base_h + line_spacing
    # --------------------------------------------

    bottom_y = height - (len(lines) * line_height) - 30

    # ---------- WRITE FRAMES ----------
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        y = bottom_y
        for line in lines:
            text_w = cv2.getTextSize(line, font, scale, thickness)[0][0]
            x = (width - text_w) // 2
            cv2.putText(frame, line, (x, y), font, scale, (255,255,255), thickness, cv2.LINE_AA)
            y += line_height

        out.write(frame)

    cap.release()
    out.release()

    # Add audio back
    from moviepy.editor import VideoFileClip
    v_original = VideoFileClip(video_path)
    v_captioned = VideoFileClip(temp_video).set_audio(v_original.audio)

    v_captioned.write_videofile(output_path, codec="libx264", audio_codec="aac")
    os.remove(temp_video)

    return output_path





import os
import uuid

from moviepy.editor import (
    VideoFileClip,
    AudioFileClip,
    ImageSequenceClip,
    concatenate_videoclips
)


# =========================================================
# MAIN FUNCTION: Hook + Reverse + Audio (MoviePy ONLY)
# =========================================================
def build_hook_reverse_video_moviepy_only(
    generated_video_path: str,
    hook_video_path: str,
    audio_path: str,
    output_dir: str = "output/final_video",

):
    """
    MoviePy-only pipeline:
    1. Extract frames from generated video
    2. Reverse frames safely
    3. Normalize hook + reversed video to 9:16 (1080x1920)
    4. Concatenate hook + reversed
    5. Add background audio
    6. Export final video
    """

    # -----------------------------------------------------
    # Setup
    # -----------------------------------------------------
    os.makedirs(output_dir, exist_ok=True)
    uid = uuid.uuid4().hex[:8]
    final_path = os.path.join(output_dir, f"final_{uid}.mp4")

    TARGET_W, TARGET_H = 1080, 1920

    # -----------------------------------------------------
    # Load generated video
    # -----------------------------------------------------
    main_clip = VideoFileClip(generated_video_path)
    fps = main_clip.fps or 30

    # -----------------------------------------------------
    # Extract frames safely (NO get_frame(0))
    # -----------------------------------------------------
    frames = list(main_clip.iter_frames(fps=fps, dtype="uint8"))
    main_clip.close()

    if not frames:
        raise RuntimeError("Failed to extract frames from generated video")

    # -----------------------------------------------------
    # Reverse frames
    # -----------------------------------------------------
    reversed_clip = (
        ImageSequenceClip(frames[::-1], fps=fps)
        .resize(height=TARGET_H)
        .on_color(
            size=(TARGET_W, TARGET_H),
            color=(0, 0, 0),
            pos=("center", "center")
        )
    )

    # -----------------------------------------------------
    # Load hook video (no audio, normalized to 9:16)
    # -----------------------------------------------------
    hook_clip = (
        VideoFileClip(hook_video_path)
        .without_audio()
        .resize(height=TARGET_H)
        .on_color(
            size=(TARGET_W, TARGET_H),
            color=(0, 0, 0),
            pos=("center", "center")
        )
    )

    # -----------------------------------------------------
    # Concatenate hook + reversed
    # -----------------------------------------------------
    merged_clip = concatenate_videoclips(
        [hook_clip, reversed_clip],
        method="chain"
    )

    # -----------------------------------------------------
    # Load & fit background audio
    # -----------------------------------------------------
    audio = AudioFileClip(audio_path)

    if audio.duration < merged_clip.duration:
        audio = audio.audio_loop(duration=merged_clip.duration)
    else:
        audio = audio.subclip(0, merged_clip.duration)

    final_clip = merged_clip.set_audio(audio)

    # -----------------------------------------------------
    # Export final video
    # -----------------------------------------------------
    final_clip.write_videofile(
        final_path,
        codec="libx264",
        audio_codec="aac",
        fps=fps,
        threads=4,
        preset="medium"
    )

    # -----------------------------------------------------
    # Cleanup
    # -----------------------------------------------------
    hook_clip.close()
    reversed_clip.close()
    merged_clip.close()
    audio.close()
    final_clip.close()

    return final_path

