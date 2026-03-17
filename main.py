from flask import Flask, request, jsonify, render_template, send_from_directory
import os
import uuid
from pathlib import Path
from dotenv import load_dotenv
from moviepy.editor import AudioFileClip, VideoFileClip, concatenate_videoclips

from playground_function import (
    add_audio,
    add_audio_loop_video,
    add_business_name_top_left_wrapped,
    add_caption_text,
    add_pulse_caption,
    text_to_image,
    text_to_image_flux,
    prompt_generation,
    image_to_video,
    image_to_video_generation_pixverse,
    add_caption_to_video,
    create_image_url
)

load_dotenv()

app = Flask(__name__)

os.environ["REPLICATE_API_TOKEN"] = os.getenv("REPLICATE_API_TOKEN")

# ==== OUTPUT DIRECTORIES ====
OUTPUT_DIR = "output/images"
os.makedirs(OUTPUT_DIR, exist_ok=True)

VIDEO_DIR = "output/video"
os.makedirs(VIDEO_DIR, exist_ok=True)

VIDEO_FINAL_DIR = "output/final_video"
os.makedirs(VIDEO_FINAL_DIR, exist_ok=True)

AUDIO_DIR = "output/audio"
os.makedirs(AUDIO_DIR, exist_ok=True)

ROOT = Path(__file__).resolve().parent
OUTPUT_FOLDER = ROOT / "outputs"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)




@app.route("/happy-new-year",methods=['POST'])
def happy_new_year():
    business_name = (request.form.get("business_name") or "").upper()
    product_name = request.form.get("product_name") or ""
    video_prompt = request.form.get("video_prompt")
    
    audio_file = request.files.get("audio_path")  # FileStorage

    if not audio_file:
        return jsonify({"error": "Audio file is required"}), 400

    # Save audio to disk
    os.makedirs("audio_uploads", exist_ok=True)
    ext = os.path.splitext(audio_file.filename)[1] or ".m4a"
    audio_filename = f"audio_{uuid.uuid4().hex[:10]}{ext}"
    audio_path = os.path.join("audio_uploads", audio_filename)
    audio_file.save(audio_path)

    input_prompt = f"{business_name}|{product_name}"

    system_prompt = """
        You are an expert prompt creator for AI image models. Generate visually
        appealing “Happy New Year 2026” greeting card prompts for Indian small
        and medium businesses.
        Input: Business Name: “AB3 Akkad Bakkad Bombay Boo” + Product/Service: “Restaurant”
        Task: Produce one detailed image-generation prompt optimized for Qwen3.
        Rules:
        • Start prompt with 'A bright and minimalist greeting card featuring a stylized illustration of ..'
        • Wish line (max 10 words) beginning with Wishing You a inside double quotes,
            themed around Happy New Year 2026 and creatively referencing the Product/Service.
        • Mention position on Centre of Image.
        • Do NOT include the business name.
        • Modern festive style, professional aesthetic.
        • No logo creation.
        • Avoid people in the design.
        • Use modern text fonts, not Devanagari-inspired.
        Output only the final prompt — no explanations, formatting notes, or extra text.
    """

    prompt = prompt_generation(system_prompt, input_prompt)
    file_path = text_to_image(prompt)
    image_name = os.path.basename(file_path)

    # Optional: captioned video logic
    video_result = image_to_video_generation_pixverse(file_path, video_prompt)
    

    captioned_video = add_pulse_caption(
        input_path=video_result,
        output_path=os.path.join(VIDEO_FINAL_DIR, f"caption_{uuid.uuid4().hex[:10]}.mp4"),
        caption_text=business_name,
        font_size=48,
        pulse_strength=0.12,
        pulse_speed=0.20,
        text_start_time=0,
        pulse_start_time=0,
    )

    final_video = add_audio(captioned_video, audio_path)
    video_name = os.path.basename(final_video)

    return jsonify({
        "status": "Success",
        "image_prompt": prompt,
        "image_url": f"/output/images/{image_name}",
        "video": f"/output/final_video/{video_name}",
    }), 200




@app.route("/christmas-tree-photos",methods=['POST'])
def christmas_tree_photos():
    business_name = (request.form.get("business_name") or "").upper()
    product_name = request.form.get("product_name") or ""
    input_prompt = f"{business_name}|{product_name}"
    video_prompt = request.form.get("video_prompt")
    
    audio_file = request.files.get("audio_path")  # FileStorage

    if not audio_file:
        return jsonify({"error": "Audio file is required"}), 400

    # Save audio to disk
    os.makedirs("audio_uploads", exist_ok=True)
    ext = os.path.splitext(audio_file.filename)[1] or ".m4a"
    audio_filename = f"audio_{uuid.uuid4().hex[:10]}{ext}"
    audio_path = os.path.join("audio_uploads", audio_filename)
    audio_file.save(audio_path)


    system_prompt = f"""
        You are an AI image-prompt generator.
        Input: Business Name: {business_name} + Product/Service: {product_name}.
        Task: Generate a polished image-generation prompt optimized for Qwen3.
        Rules:
        • Deep red gradient festive background.
        • A Christmas tree made from staggered square photo frames.
        • Each frame displays imagery representing the Product/Service.
        • A simple double-line golden star outline at the top.
        • Bottom text in elegant gold:
            – “Merry Christmas” in script font
            – “& Happy New Year” beneath in small caps
        Do not add logo and business name.
        Output Style: Only provide the final prompt, no explanations.
    """

    prompt = prompt_generation(system_prompt, input_prompt)
    file_path = text_to_image(prompt)
    image_name = os.path.basename(file_path)

    image_with_brand = add_business_name_top_left_wrapped(business_name, file_path)
    video_result = image_to_video_generation_pixverse(image_with_brand, video_prompt)

    final_video = add_audio(video_result, audio_path)
    video_name = os.path.basename(final_video)

    return jsonify({
        "status": "Success",
        "image_prompt": prompt,
        "image_url": f"/output/images/{image_name}",
        "image_with_caption": f"/output/images/{os.path.basename(image_with_brand)}",
        "video": f"/output/final_video/{video_name}",
    }), 200


@app.route("/futuristic-store",methods=['POST'])
def futuristic_store():
    business_name = (request.form.get("business_name") or "").upper()
    product_name = request.form.get("product_name") or ""
    input_prompt = f"{business_name}|{product_name}"
    video_prompt = request.form.get("video_prompt")


    audio_file = request.files.get("audio_path")  # FileStorage

    if not audio_file:
        return jsonify({"error": "Audio file is required"}), 400

    # Save audio to disk
    os.makedirs("audio_uploads", exist_ok=True)
    ext = os.path.splitext(audio_file.filename)[1] or ".m4a"
    audio_filename = f"audio_{uuid.uuid4().hex[:10]}{ext}"
    audio_path = os.path.join("audio_uploads", audio_filename)
    audio_file.save(audio_path)
        

    system_prompt = f"""
            Please fill in the placeholders in the prompt given below according to 
            Business Name: {business_name} Product/Service Name: {product_name}. 
            Keeping context as it is.
            Image generation prompt:
            Ultra-realistic vertical architectural concept of a futuristic [BRAND NAME] 
            showroom shaped exactly like a giant [PRODUCT SHAPE / ICON], 
            photographed in bright daytime (late-morning) natural light with soft shadows.
            The entire building follows the [PRODUCT SHAPE] silhouette as the main structure, 
            with hyper-detailed surface textures translating design elements into architecture. 
            Inside the structure, visible through transparent glass walls: multiple floors with seating areas, 
            customers interacting, an order counter with staff, warm glowing interiors.
            Curved glass balconies follow the shape geometry. 
            Materials and accents reflect [BRAND COLORS / SIGNATURE DESIGN ELEMENTS]. 
            Official [BRAND NAME] branding: Large illuminated flex board in front with [BRAND LOGO] and [BRAND NAME] in legible type, 
            using brand colors.Secondary side façade signage with the same scheme. 
            Street scene: lively urban life - diverse realistic people entering, ordering, sitting inside; families, couples, groups chatting; 
            [BRAND-SPECIFIC VEHICLES, if any] lined up; cars passing; wet/polished pavement with reflections.
            Cinematic composition, ultra-detailed photoreal materials, natural poses and micro-expressions, realistic skin tones and clothing. 
            Wide architectural framing with 24mm lens look. Ultra high resolution (16k). 
            Leave the lower third space for text overlay. Keywords: [BRAND NAME], [PRODUCT SHAPE]
            architecture, futuristic design, ultra-detailed, photorealistic, cinematic daylight, urban lifestyle, architectural photography.

            Output: Only the final prompt. No explanations, formatting, or extra text.

        """

  
    prompt = prompt_generation(system_prompt,input_prompt)
    file_path = text_to_image(prompt)
    image_name = os.path.basename(file_path)
    video_result = image_to_video_generation_pixverse(file_path, video_prompt)
    final_video = add_audio_loop_video(video_result, audio_path)
    video_name = os.path.basename(final_video)

    return jsonify({
        "status": "success",
        "image_prompt": prompt,
        "image": f"/output/images/{image_name}",
        "video": f"/output/final_video/{video_name}",
    }), 200




@app.route("/cgi-miniature",methods=['POST'])
def cgi_miniature():
    image_prompt = request.form.get('image_prompt')
    file_path = text_to_image(image_prompt)
    business_name = request.form.get("business_name").strip()
    image_name = os.path.basename(file_path)



    video_prompt = request.form.get("video_prompt")


    audio_file = request.files.get("audio_path")  # FileStorage

    if not audio_file:
        return jsonify({"error": "Audio file is required"}), 400

    # Save audio to disk
    os.makedirs("audio_uploads", exist_ok=True)
    ext = os.path.splitext(audio_file.filename)[1] or ".m4a"
    audio_filename = f"audio_{uuid.uuid4().hex[:10]}{ext}"
    audio_path = os.path.join("audio_uploads", audio_filename)
    audio_file.save(audio_path)


        # image_url = create_image_url(file_path)

        # No image caption needed → text will appear only on VIDEO
    video_result = image_to_video_generation_pixverse(file_path, video_prompt)

    final_video_path = os.path.join(VIDEO_FINAL_DIR, f"final_{uuid.uuid4().hex[:10]}.mp4")

        # Add caption to full video duration
    captioned_video = add_caption_to_video(
        video_result,
        final_video_path,
        caption_text=business_name,
        font_size=40,
        thickness=3,
    )

    # Add audio + loop video
    final_video = add_audio_loop_video(captioned_video, audio_path)

    video_name = os.path.basename(final_video)

    return jsonify({
        "status": "success",
        "prompt": image_prompt,
        "image": f"/output/images/{image_name}",
        "video": f"/output/final_video/{video_name}",
    }), 200

   

@app.route("/cake-cut-video",methods=['POST'])
def cake_cut_video_template():
    image_prompt = request.form.get('image_prompt')
    file_path = text_to_image(image_prompt)
    image_name = os.path.basename(file_path)
    
    video_prompt = request.form.get("video_prompt")

    audio_file = request.files.get("audio_path")  # FileStorage

    if not audio_file:
        return jsonify({"error": "Audio file is required"}), 400

    # Save audio to disk
    os.makedirs("audio_uploads", exist_ok=True)
    ext = os.path.splitext(audio_file.filename)[1] or ".m4a"
    audio_filename = f"audio_{uuid.uuid4().hex[:10]}{ext}"
    audio_path = os.path.join("audio_uploads", audio_filename)
    audio_file.save(audio_path)



    video_result = image_to_video_generation_pixverse(file_path, video_prompt)
    final_video = add_audio(video_result, audio_path)
    video_name = os.path.basename(final_video)

    return jsonify({
        "status": "Success",
        "prompt": image_prompt,
        "image": f"/output/images/{image_name}",
        "video": f"/output/final_video/{video_name}",
    }), 200






if __name__ == "__main__":
    app.run(debug=True,port=5005)
