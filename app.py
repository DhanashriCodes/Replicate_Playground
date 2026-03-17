from flask import Flask, request, jsonify, render_template, send_from_directory
import os
import uuid
from pathlib import Path
import uuid
import os
import requests
import replicate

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
    create_image_url,
    image_to_image_model,
    image_file_to_data_url,
    image_to_video_for_five_sec,
    image_to_video_generation_pixverse_for_five_sec,
    build_hook_reverse_video_moviepy_only,
    text_to_speech,
    generate_video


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


# ========= STATIC FILE SERVING FOR PREVIEWS =========

# Serve images: /output/images/<filename>
@app.route("/output/images/<path:filename>")
def serve_output_image(filename):
    return send_from_directory(OUTPUT_DIR, filename)


# Serve final videos: /output/final_video/<filename>
@app.route("/output/final_video/<path:filename>")
def serve_output_final_video(filename):
    return send_from_directory(VIDEO_FINAL_DIR, filename)


@app.route("/")
def home():
    return render_template("index.html")


# (Optional: keep your other endpoints as-is)
@app.route("/text-to-image", methods=["POST"])
def image_generation():
    prompt = (request.form.get("prompt") or "").strip()
    template = request.form.get("template")

    if not prompt:
        return jsonify({"error": "Prompt is required"}), 400

    try:
        file_path = text_to_image(prompt, template)  # e.g., "output/images/img74.png"
        filename = os.path.basename(file_path)
        return jsonify({
            "message": "success",
            "output": f"/output/images/{filename}",
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/image-to-video", methods=["POST"])
def video_generation():
    image_url = (request.form.get("image_url") or "").strip()
    prompt = request.form.get("prompt")

    file_path = image_to_video(image_url, prompt)
    filename = os.path.basename(file_path)

    return jsonify({
        "message": "success",
        "output": f"/output/video/{filename}",
    }), 200


# ============= MAIN PLAYGROUND API =============
@app.route("/playground-image-video", methods=["POST"])
def image_video_generation():
    template = request.form.get("template")
    image_prompt = request.form.get("image_prompt")
    video_prompt = request.form.get(("video_prompt") or "")
    

    

    # ========== HAPPY NEW YEAR ==========
    if template == "happy_new_year":
        business_name = (request.form.get("business_name") or "").upper()
        product_name = request.form.get("product_name") or ""
        input_prompt = f"{business_name}|{product_name}"

        audio_file = request.files.get("audio_path")

        if not audio_file:
            return jsonify({"error": "Audio file is required"}), 400

        # Save audio to disk
        os.makedirs("audio_uploads", exist_ok=True)
        ext = os.path.splitext(audio_file.filename)[1] or ".m4a"
        audio_filename = f"audio_{uuid.uuid4().hex[:10]}{ext}"
        audio_path = os.path.join("audio_uploads", audio_filename)
        audio_file.save(audio_path)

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

    # # ========== CGI MINIATURE ==========
    elif template == "cgi_miniature":
        file_path = text_to_image(image_prompt)
        image_name = os.path.basename(file_path)
    
        business_name = (request.form.get("business_name") or "").upper()


        audio_file = request.files.get("audio_path")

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


    # ========== FUTURISTIC STORE ==========
    elif template == "futuristic_store":
        business_name = (request.form.get("business_name") or "").upper()
        product_name = request.form.get("product_name") or ""
        input_prompt = f"{business_name}|{product_name}"

        audio_file = request.files.get("audio_path")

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
            "prompt": image_prompt,
            "image": f"/output/images/{image_name}",
            "video": f"/output/final_video/{video_name}",
        }), 200

    # ========== CHRISTMAS TREE PHOTOS ==========
    elif template == "christmas_tree_photos":
        business_name = (request.form.get("business_name") or "").upper()
        product_name = request.form.get("product_name") or ""
        input_prompt = f"{business_name}|{product_name}"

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

        
        audio_file = request.files.get("audio_path")

        if not audio_file:
            return jsonify({"error": "Audio file is required"}), 400

        # Save audio to disk
        os.makedirs("audio_uploads", exist_ok=True)
        ext = os.path.splitext(audio_file.filename)[1] or ".m4a"
        audio_filename = f"audio_{uuid.uuid4().hex[:10]}{ext}"
        audio_path = os.path.join("audio_uploads", audio_filename)
        audio_file.save(audio_path)
        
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

    # ========== CAKE CUT VIDEO ==========
    elif template == "cake_cut_video":
        file_path = text_to_image(image_prompt)
        image_name = os.path.basename(file_path)

        audio_file = request.files.get("audio_path")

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
    
    
    # # ========== Ballon Fly Product ==========
    elif template == "ballon_fly_product":

        image_file = request.files.get("image")
        video_prompt = request.form.get("video_prompt")
        img_to_img_prompt = request.form.get("image_prompt")

        audio_file = request.files.get("audio_path")

        if not audio_file:
            return jsonify({"error": "Audio file is required"}), 400

        # Save audio to disk
        os.makedirs("audio_uploads", exist_ok=True)
        ext = os.path.splitext(audio_file.filename)[1] or ".m4a"
        audio_filename = f"audio_{uuid.uuid4().hex[:10]}{ext}"
        audio_path = os.path.join("audio_uploads", audio_filename)
        audio_file.save(audio_path)

        if not image_file:
            return jsonify({"error": "Image file is required"}), 400

        # ----------------------------------
        # 1️⃣ SAVE UPLOADED IMAGE TO DISK
        # ----------------------------------
        UPLOAD_DIR = "image_uploads"
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        ext = os.path.splitext(image_file.filename)[1] or ".png"
        upload_filename = f"upload_{uuid.uuid4().hex[:10]}{ext}"
        upload_path = os.path.join(UPLOAD_DIR, upload_filename)

        

        image_file.save(upload_path)   # ✅ SAVE FILE
        # upload_path is now a STRING PATH

        # ----------------------------------
        # 2️⃣ CREATE PUBLIC IMAGE URL
        # ----------------------------------
        image_url = image_file_to_data_url(upload_path)   # ✅ PASS STRING PATH

        # ----------------------------------
        # 3️⃣ IMAGE → IMAGE (QWEN EDIT)
        # ----------------------------------
        edited_image_path = image_to_image_model(
            image_url=image_url,
            input_prompt=img_to_img_prompt
        )
        
        # edited_image_path = "output/images/img_xxxxx.png"

        # ----------------------------------
        # 4️⃣ IMAGE → VIDEO
        # ----------------------------------
        video_result = image_to_video_generation_pixverse(
            edited_image_path,
            video_prompt
        )

        final_video = add_audio(video_result, audio_path)
        video_name = os.path.basename(final_video)

        return jsonify({
            "status": "success",
            "image": f"/{edited_image_path}",          # ✅ STRING ONLY
            "video": f"/output/final_video/{video_name}"
        }), 200
    

    #  # ==========Giant logo construction==========
    elif template == 'giant_logo_construction':

        image_file = request.files.get("logo_file")
               

        if not image_file:
            return jsonify({"error": "Image file is required"}), 400

        if not image_prompt:
            return jsonify({"error": "Image prompt is required"}), 400

        # 1️⃣ Save uploaded image
        UPLOAD_DIR = "image_uploads"
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        ext = os.path.splitext(image_file.filename)[1] or ".png"
        upload_filename = f"upload_{uuid.uuid4().hex[:10]}{ext}"
        upload_path = os.path.join(UPLOAD_DIR, upload_filename)

        image_file.save(upload_path)

        # 2️⃣ Create public image URL
        image_url = create_image_url(upload_path)

        # 3️⃣ Image → Image (Qwen edit)
        edited_image_path = image_to_image_model(
            image_url=image_url,
            input_prompt=image_prompt
        )

        image_name = os.path.basename(edited_image_path)

        return jsonify({
            "status": "success",
            "final_image": f"/output/images/{image_name}"
        }), 200
    
    #  # ==========Giant product in fornt of taj==========
    elif template == 'giant_product_in_front_of_taj':
        image_file = request.files.get("image")
        # video_prompt = request.form.get("video_prompt")
        img_to_img_prompt = request.form.get("image_prompt")

        audio_file = request.files.get("audio_path")

        if not audio_file:
            return jsonify({"error": "Audio file is required"}), 400

        # Save audio to disk
        os.makedirs("audio_uploads", exist_ok=True)
        ext = os.path.splitext(audio_file.filename)[1] or ".m4a"
        audio_filename = f"audio_{uuid.uuid4().hex[:10]}{ext}"
        audio_path = os.path.join("audio_uploads", audio_filename)
        audio_file.save(audio_path)

        if not image_file:
            return jsonify({"error": "Image file is required"}), 400

        # ----------------------------------
        # 1️⃣ SAVE UPLOADED IMAGE TO DISK
        # ----------------------------------
        UPLOAD_DIR = "image_uploads"
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        ext = os.path.splitext(image_file.filename)[1] or ".png"
        upload_filename = f"upload_{uuid.uuid4().hex[:10]}{ext}"
        upload_path = os.path.join(UPLOAD_DIR, upload_filename)

        

        image_file.save(upload_path)   # ✅ SAVE FILE
        # upload_path is now a STRING PATH

        # ----------------------------------
        # 2️⃣ CREATE PUBLIC IMAGE URL
        # ----------------------------------
        image_url = image_file_to_data_url(upload_path)   # ✅ PASS STRING PATH

        # ----------------------------------
        # 3️⃣ IMAGE → IMAGE (QWEN EDIT)
        # ----------------------------------
        edited_image_path = image_to_image_model(
            image_uri=image_url,
            input_prompt=img_to_img_prompt
        )
        
        # edited_image_path = "output/images/img_xxxxx.png"

        # ----------------------------------
        # 4️⃣ IMAGE → VIDEO
        # ----------------------------------
        video_result = image_to_video_generation_pixverse(
            edited_image_path,
            video_prompt
        )

        final_video = add_audio(video_result, audio_path)
        video_name = os.path.basename(final_video)

        return jsonify({
            "status": "success",
            "image": f"/{edited_image_path}",          # ✅ STRING ONLY
            "video": f"/output/final_video/{video_name}"
        }), 200
    


    #  # ==========Model walk with bag==========
    elif template == "model_walk_with_bag":
        image_file = request.files.get("product_image")
        video_prompt = request.form.get("video_prompt")
        audio_file =request.files.get("audio") 

        if not audio_file:
            return jsonify({"error": "Audio file is required"}), 400
        
        if not image_file:
            return jsonify({"error":"Product image is required"}), 400


        # Save audio to disk
        os.makedirs("audio_uploads", exist_ok=True)
        audio_ext = os.path.splitext(audio_file.filename)[1] or ".m4a"
        audio_filename = f"audio_{uuid.uuid4().hex[:10]}{audio_ext}"
        audio_path = os.path.join("audio_uploads", audio_filename)
        audio_file.save(audio_path)

            # ---------------- SAVE PRODUCT IMAGE ----------------
        UPLOAD_DIR = "image_uploads"
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        img_ext = os.path.splitext(image_file.filename)[1] or ".png"
        upload_filename = f"product_{uuid.uuid4().hex[:10]}{img_ext}"
        upload_path = os.path.join(UPLOAD_DIR, upload_filename)

        image_file.save(upload_path)   # ✅ NOW upload_path EXISTS


        # ----------------------------------
        # 1️⃣ SAVE UPLOADED IMAGE TO DISK
        # ----------------------------------
        image_url = image_file_to_data_url(upload_path)  


        system_prompt = f"""Create a hyper-realistic luxury ad image.
        Generate a fair-skin Indian female model in a bold flowing saree
        with gradient colors inspired by the uploaded product, glossy semi-transparent fabric, 
        modern minimalist luxury jewellery and a small elegant bindi. 
        Her hair is open in natural waves, and she makes direct eye contact with the camera at eye level.
        She holds a realistic luxury shopping bag with sturdy
        handles, hanging to her elbow. The bag is solid, with only the front side transparent (Hermès-style).
        
        Inside the bag, show only the uploaded product (exact same design) in average giant size, 
        centered, sharp, with natural lighting and reflections.Background: a clear lively city street, c
        inematic but natural."""


        edited_image_path = image_to_image_model(
            image_uri=image_url,
            input_prompt=system_prompt
        )

        image_name = os.path.basename(edited_image_path)

        video_result = image_to_video_generation_pixverse(
            edited_image_path,
            video_prompt
        )

        final_video=add_audio_loop_video(video_result,audio_path)
        video_name = os.path.basename(final_video)

        return jsonify({
            "status" : "success",
            "image": f"/output/images/{image_name}",
            "video": f"/output/final_video/{video_name}"

        }),200
    
        #  # ==========Model walk with bag==========

    elif template == 'giant_mannequin_cat_walk':
        image_file = request.files.get("product_image")
        # video_prompt = request.form.get("video_prompt")
        audio_file = request.files.get("audio")

        if not audio_file:
            return jsonify({"error":"Auido file is required"})
        
        # if not video_prompt:
        #     return jsonify({"error":"Video prompt required"})


        # Save audio to disk
        os.makedirs("audio_uploads", exist_ok=True)
        audio_ext = os.path.splitext(audio_file.filename)[1] or ".m4a"
        audio_filename = f"audio_{uuid.uuid4().hex[:10]}{audio_ext}"
        audio_path = os.path.join("audio_uploads", audio_filename)
        audio_file.save(audio_path)

            # ---------------- SAVE PRODUCT IMAGE ----------------
        UPLOAD_DIR = "image_uploads"
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        img_ext = os.path.splitext(image_file.filename)[1] or ".png"
        upload_filename = f"product_{uuid.uuid4().hex[:10]}{img_ext}"
        upload_path = os.path.join(UPLOAD_DIR, upload_filename)

        image_file.save(upload_path)   # ✅ NOW upload_path EXISTS


        # ----------------------------------
        # 1️⃣ SAVE UPLOADED IMAGE TO DISK
        # ----------------------------------
        image_url = image_file_to_data_url(upload_path)  

        system_prompt = f"""Hyper-realistic scene: truly giant mannequins (towering over 8–10 story buildings) walking down a clean,
          recognizable urban Indian mall street . 
          Preserve exact clothing design, fabric, and color from source image. 
          A few Indian pedestrians (mix male , female , kids) on the sidewalk 
          take photos of mannequins looking up with phones/cameras. day light, shallow depth of field, sharp focus on garment.
         Background urban Indian metro mall but minimal. remove labels, remove other clothes, remove foot stand, keep mannequin only.
"""

        system_video_prompt = f"""make this image come alive, cinematic motion. 
        mannequins doing fast catwalk, people are following and capturing photoes of mannequins .
        camera flashes"""

        edited_image_path = image_to_image_model(
            image_uri=image_url,
            input_prompt=system_prompt
        )

        image_name = os.path.basename(edited_image_path)

        video_result = image_to_video_generation_pixverse(
            edited_image_path,
            system_video_prompt
        )

        final_video=add_audio_loop_video(video_result,audio_path)
        video_name = os.path.basename(final_video)

        return jsonify({
            "status" : "success",
            "image": f"/output/images/{image_name}",
            "video": f"/output/final_video/{video_name}"

        }),200
    



      #  # ==========Priyanka promoting instgram page==========
    elif template == 'priyanka_prompoting_instagram_page':
        image_file = request.files.get('image')
        business_name = request.form.get('business_name')
        product_name = request.form.get('product_name')
        input_prompt = f"{business_name}|{product_name}"


        # ---------------- VALIDATION ----------------
        if not image_file:
            return jsonify({"error": "Image file is required"}), 400

        if not business_name:
            return jsonify({"error": "Business name is required"}), 400

        if not product_name:
            return jsonify({"error": "Product name is required"}), 400

        


                    # ---------------- SAVE PRODUCT IMAGE ----------------
        UPLOAD_DIR = "image_uploads"
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        img_ext = os.path.splitext(image_file.filename)[1] or ".png"
        upload_filename = f"product_{uuid.uuid4().hex[:10]}{img_ext}"
        upload_path = os.path.join(UPLOAD_DIR, upload_filename)

        image_file.save(upload_path)

        image_name = os.path.basename(upload_path)  # ✅ FIXED


        # ----------------------------------
        # 1️⃣ SAVE UPLOADED IMAGE TO DISK
        # ----------------------------------
        image_url = image_file_to_data_url(upload_path)  

        system_prompt = f"""Please fill in the placeholders in the prompt given below according to 
        Business Name: {business_name}  Product/Service Name: {product_name}.
        a more emotional and modern style version of female ,More Convincing & Friendly 7 second script
    .   For example: "मैं दिल से कहूँगी कि आप ‘अनुजा नेल आर्ट’ का इंस्टाग्राम पेज ज़रूर देखें। इनके 'नेल आर्ट' प्रोडक्ट्स न सिर्फ खूबसूरत हैं, 
        बल्कि क्वालिटी भी कमाल की है।" 
        Output: Only the final prompt. No explanations, formatting, or extra text.

    """
        prompt = prompt_generation(system_prompt,input_prompt)
        video_result = image_to_video(image_url,prompt)
        video_name = os.path.basename(video_result)

        return jsonify({
            "status": "success",
            "prompt":prompt,
            "image": f"/output/images/{image_name}",
            "video": f"/output/final_video/{video_name}",
        }), 200





    #  # ==========News Reporter in front of store==========
    elif template == 'news_reporter_in_of_store':
        image_file = request.files.get('store_front_image')
        business_name = request.form.get('business_name')
        location_name = request.form.get('location_name')
        food_item_name = request.form.get('food_item_name')
        input_prompt = f"{business_name}|{location_name}|{food_item_name}"
        

        # ---------------- VALIDATION ----------------
        if not image_file:
            return jsonify({"error": "Store front image is required"}), 400

        if not business_name:
            return jsonify({"error": "Business name is required"}), 400

        if not location_name:
            return jsonify({"error": "Location name is required"}), 400

        if not food_item_name:
            return jsonify({"error": "Food item name is required"}), 400



                    # ---------------- SAVE PRODUCT IMAGE ----------------
        UPLOAD_DIR = "image_uploads"
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        img_ext = os.path.splitext(image_file.filename)[1] or ".png"
        upload_filename = f"product_{uuid.uuid4().hex[:10]}{img_ext}"
        upload_path = os.path.join(UPLOAD_DIR, upload_filename)

        image_file.save(upload_path)

        image_name = os.path.basename(upload_path)  # ✅ FIXED


        # ----------------------------------
        # 1️⃣ SAVE UPLOADED IMAGE TO DISK
        # ----------------------------------
        image_url = image_file_to_data_url(upload_path)  

        system_prompt = f"""You generate short Hindi phonetic friendly dialogue for Instagram Reels 
        product/service reviews using the following inputs: business name:{business_name}, 
        location:,{location_name} and top selling food item:{food_item_name}, dialogue must be lip-sync friendly 
        and easy to animate, use simple clear Hindi words, prefer open vowels (a, aa, e, o, oo), use 
        visible consonants (m, p, b, t, k), avoid complex or fast word clusters, tone should be a female 
        reviewer speaking naturally and expressively, dialogue should sound casual smooth and relatable, 
        final output must fit in 3–4 seconds, add natural pauses using “…” for smoother lip-sync, 
        always include the business name, location, and top selling food item in the dialogue, 
        output only one dialogue line. Refer output example : “…मालाड का… अक्कड़ बक्कड़ बॉम्बे बू… 
        पहाड़ी सैंडविच लिया… और बस… मज़ा आ गया!”
        Output: Only the final prompt in Hindi font. No explanations, formatting, or extra text.

"""

        dialogue = prompt_generation(system_prompt,input_prompt)

        video_static_prompt = f"""A hyper-realistic scene of an Indian male news reporter holding a microphone,
        slightly stepping forward from left as he interviews a modern Indian girl slightly stepping forward 
        from right and stand in front of store in image 1. The reporter looks at the girl with a smile 
        while she looks directly at the camera with a cheerful smile, saying:{dialogue}"""


    
        video_result = image_to_video_for_five_sec(image_url,video_static_prompt)
        video_name = os.path.basename(video_result)

        return jsonify({
            "status":"success",
            "prompt":dialogue,
            "image": f"/output/image_uploads/{image_name}",
            'video':f"/output/final_video/{video_name}"
        }), 200
    
    

    
       #  # ==========miniature_showroom==========
    elif template == 'miniature_showroom':
        image_file = request.files.get('logo_image')
        business_name = request.form.get('business_name')
        product_name = request.form.get('product_name')
        input_prompt = f"{business_name}|{product_name}"

        # ---------- VALIDATION ----------
        if not image_file:
            return jsonify({"error": "Logo image is required"}), 400
        if not business_name:
            return jsonify({"error": "Business name is required"}), 400
        if not product_name:
            return jsonify({"error": "Product name is required"}), 400

        # ---------- SAVE IMAGE ----------
        UPLOAD_DIR = "image_uploads"
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        ext = os.path.splitext(image_file.filename)[1] or ".png"
        filename = f"logo_{uuid.uuid4().hex[:10]}{ext}"
        upload_path = os.path.join(UPLOAD_DIR, filename)
        image_file.save(upload_path)

        image_url = image_file_to_data_url(upload_path)

        # ---------- IMAGE PROMPT ----------
        system_image_prompt = f"""Please fill in the placeholders in the prompt given below according to 
        Business Name: {business_name} Product/Service Name: {product_name}.  
        Keeping context as it is.
        Image generation prompt:
        A hyper-realistic miniature showroom model placed on a human hand. 
        The showroom has modern transparent glass walls, inside are tiny realistic human figures interacting 
        with products. On top of the showroom, a glowing 3D [BRAND LOGO] is mounted, and on the front side, 
        the word '[BRAND NAME] is written in clean, bold font. The interior of the showroom is arranged like
        a premium store with [SPECIFIC ITEMS/PRODUCTS you want to show]. The lighting is cinematic and clean, 
        with soft warm tones, ultra-detailed textures, and sharp focused Professional product photography style,
        realistic shadows, elegant and premium atmosphere.
        Output: Only the final prompt. No explanations, formatting, or extra text.

"""

        final_image_prompt = prompt_generation(system_image_prompt, input_prompt)

        edited_image_path = image_to_image_model(
            image_uri=image_url,
            input_prompt=final_image_prompt
        )

        image_name = os.path.basename(edited_image_path)

        # ---------- VIDEO PROMPT (HARD CODED) ----------
        system_video_prompt = f"""The hand holding the mini store model makes subtle,
          realistic micro-movements - a gentle sway, a slight shift, and minor finger adjustments - 
          giving the impression of natural, unscripted human handling. 
          The camera remains focused on the model .
          Inside the store, the tiny people continue their realistic, subtle movements: 
          interacting with the product, making the scene feel alive and ultra-realistic.



"""


        video_result = image_to_video_generation_pixverse_for_five_sec(
            image_uri=edited_image_path,
            prompt=system_video_prompt
        )

        video_name = os.path.basename(video_result)

        return jsonify({
            "status": "success",
            "image": f"/output/images/{image_name}",
            "video": f"/output/final_video/{video_name}"
        }), 200
    



    #  # ==========Product reveal video==========
    elif template == 'product_reveal_video':
        image_file = request.files.get('logo_image')
        proudct_name = request.form.get('proudct_name')
        product_name1 =request.form.get('product_name1')
        product_name2 =request.form.get('product_name2')
        product_name3 =request.form.get('product_name3')
        product_name4 =request.form.get('product_name4')


        if not image_file:
            return jsonify({'error':'Logo file required'})


       # ---------- SAVE IMAGE ----------
        UPLOAD_DIR = "image_uploads"
        os.makedirs(UPLOAD_DIR, exist_ok=True)



        # ✅ Keep image name for response
        image_name = os.path.basename(upload_path)

        image_data_uri = image_file_to_data_url(upload_path)


        image_prompt = f"""Create a high-resolution, cinematic digital photograph of a large, 
        cardboard shipping box placed on a premium wooden floor in a minimal, modern room.
        The box should be positioned in the center, captured from a front angle with the camera 
        placed at a far distance.
        Print the uploaded logo image as it is clearly and boldly on the front side of the box in a branded style do not add extra text. 
        Ensure soft realistic lighting, subtle shadows, and a clean, elegant background that looks like
        a tech showroom or luxury product space.
        Do not focus on the shape or style of the box — keep it simple and realistic.9:16, Do not add extra text"""

        video_prompt = f"""A stylish box with a bold logo sits at the center of a clean, modern room.
        The camera quickly zooms toward the box, creating excitement. As the camera gets closer, 
        the box opens smoothly with a soft glow shining from inside. 
        From the open box, different types of {proudct_name} products begin to float upward — 
        such as a {product_name1}, {product_name2}, {product_name3}, and {product_name4} — 
        each rising with gentle motion under warm, soft lighting. 
        The products hover gracefully in the air, then spread out around the box or arrange 
        themselves neatly on a sleek display stand. A rotating stand may rise from the box to 
        showcase the premium designs. Finally, the camera pulls back slowly to reveal the full setup: 
        the open box at the center with all the unique dairy products beautifully arranged around it in 
        the modern room.

"""
        edited_image_path = image_to_image_model(
        image_data_uri,
        image_prompt
    )
        
            # 🔥 CRITICAL FIX 🔥
        edited_image_uri = image_file_to_data_url(edited_image_path)

    # ---------- IMAGE → VIDEO ----------
        video_result = image_to_video(
        edited_image_uri,
        video_prompt
    )

        video_name = os.path.basename(video_result)




        return jsonify({
            'status':'success',
            "image": f"/output/images/{image_name}",
            "video": f"/output/final_video/{video_name}"
        }),200
    
    

        #  # ==========Transform your product to robot==========
    elif template == 'tranform_your_product_to_robot':
        image_file = request.files.get('image')
        

        if not image_file:
            return jsonify({'error':'image file required'})


       # ---------- SAVE IMAGE ----------
        UPLOAD_DIR = "image_uploads"
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        ext = os.path.splitext(image_file.filename)[1] or ".png"
        filename = f"logo_{uuid.uuid4().hex[:10]}{ext}"
        upload_path = os.path.join(UPLOAD_DIR, filename)
        image_file.save(upload_path)


        # ✅ Keep image name for response
        image_name = os.path.basename(upload_path)

        image_data_uri = image_file_to_data_url(upload_path)

        video_prompt = f"""Transform into a robot"""

        video_result = image_to_video_generation_pixverse_for_five_sec(image_data_uri,video_prompt)
        video_name = os.path.basename(video_result)

        return jsonify({
            'status':'success',
            'image': f'/output/images/{image_name}',
            'video':f'/output/final_video/{video_name}'
                                       
    })

        
    #  # ==========Product rotate 360 degree==========
    elif template == 'Product rotate 360 degree':
        image_file = request.files.get('image')
        audio_file = request.files.get('audio')

        if not image_file:
            return jsonify({'error':'Image file is required'})
        
        if not audio_file:
            return jsonify({'error':'Audio file is required'})
        
        UPLOAD_DIR ="image_uploads"
        os.makedirs(UPLOAD_DIR,exist_ok=True)


        # Save audio to disk
        os.makedirs("audio_uploads", exist_ok=True)
        audio_ext = os.path.splitext(audio_file.filename)[1] or ".m4a"
        audio_filename = f"audio_{uuid.uuid4().hex[:10]}{audio_ext}"
        audio_path = os.path.join("audio_uploads", audio_filename)
        audio_file.save(audio_path)



        
        ext = os.path.splitext(image_file.filename)[1] or ".png"
        filename = f"logo_{uuid.uuid4().hex[:10]}{ext}"
        upload_path = os.path.join(UPLOAD_DIR, filename)
        image_file.save(upload_path)

        image_name = os.path.basename(upload_path)
        image_data_uri = image_file_to_data_url(upload_path)

        video_prompt = "Rotate the image a full 360° from left to right while keeping the image’s content, colors, and proportions unchanged."
        video_result = image_to_video_generation_pixverse(image_data_uri,video_prompt)
        final_video = add_audio(video_result,audio_path)
        video_name = os.path.basename(final_video)

        return jsonify({
            'status':'success',
            'image': f'/output/images/{image_name}',
            'video':f'/output/final_video/{video_name}'
            })


    #  # ==========bill board on street==========
    elif template == 'bill board on street':
     
        business_name = request.form.get('business_name')
        tagline = request.form.get('tagline')
        phone_no = request.form.get('phone_number')
        audio_file = request.files.get('audio')

      
        # Save audio to disk
        os.makedirs("audio_uploads", exist_ok=True)
        audio_ext = os.path.splitext(audio_file.filename)[1] or ".m4a"
        audio_filename = f"audio_{uuid.uuid4().hex[:10]}{audio_ext}"
        audio_path = os.path.join("audio_uploads", audio_filename)
        audio_file.save(audio_path)


        # if not business_name or tagline or phone_no :
        #     return jsonify({'error':' business_name ,phone_no and tagline is required '})
        

        
 


        image_prompt = f"""A wide-angle photograph of a large, pole-mounted roadside billboard beside 
                        a busy Indian city street under bright daylight, displaying the business name 
                        {business_name} in prominent letters, followed by the tagline {tagline} 
                        and the phone number {phone_no} , next to a relevant graphic, with cars, 
                        buses, auto-rickshaws, and pedestrians on the road below."""
        

        video_prompt = f"""A 5–7 second wide-angle daytime video of a large pole-mounted roadside
                         billboard beside a busy Indian city street. The billboard displays {business_name}, 
                         {tagline}, and {phone_no} with a relevant graphic, remaining completely 
                         static and unchanged throughout the video. Below, cars, buses, auto-rickshaws,
                           and pedestrians move naturally. A slow, smooth camera pan keeps the billboard 
                           sharp and in focus, with realistic lighting and shadows. No text changes, flicker,
                             or transitions on the billboard."""
        

        edited_image_path = text_to_image(image_prompt)
        video_result = image_to_video_generation_pixverse(edited_image_path,video_prompt)
        final_video = add_audio(video_result,audio_path)
        video_name = os.path.basename(final_video)

        return jsonify({
            'status':'success',
            # 'image':f'output/images/{image_name}',
            'video':f'output/final_video/{video_name}'
        })
    


#  # ==========Earth zoom out effect==========
    elif template == 'Earth zoom out effect':
        image_file = request.files.get('image')


        UPLOAD_DIR ="image_uploads"
        os.makedirs(UPLOAD_DIR,exist_ok=True)


        ext = os.path.splitext(image_file.filename)[1] or ".png"
        filename = f"logo_{uuid.uuid4().hex[:10]}{ext}"
        upload_path = os.path.join(UPLOAD_DIR, filename)
        image_file.save(upload_path)

        image_name = os.path.basename(upload_path)
        # image_data_uri = image_file_to_data_url(upload_path)


        video_prompt = f"""A modern storefront surrounded by a empty city street stands 
        at the center of the frame under a clear blue sky.The camera is positioned low 
        and close, angled upward toward the storefront, emphasizing its presence and scale. 
        The storefront remains completely static as the camera suddenly begins a rapid, smooth 
        zoom-out. The view expands through the city street, pulling back above the surrounding 
        buildings and urban landscape. The zoom continues beyond the clouds."""


        video_result = image_to_video_for_five_sec(upload_path,video_prompt)
        final_video = build_hook_reverse_video_moviepy_only(
                generated_video_path=video_result,
                hook_video_path=r"C:\Playground_replicate_AI\EARTH ZOOM OUT  hook.mp4",
                audio_path=r"C:\Playground_replicate_AI\erath zoomout audio.mp3"
            )

        video_name = os.path.basename(final_video)

        return jsonify({
            'status':'success',
            'video': f'output/final_video/{video_name}'
        })





#  # ==========Kriti Sanon click the link below==========
    elif template == 'Kriti Sanon click the link below':
        # bussiness_name = request.form.get("business_name").strip()
        # product_name = request.form.get("product_name").strip()
        # input_prompt = f"{bussiness_name} | {product_name}"
        # system_prompt = f"""
        #                 Create a very short (7-second) promotional script in a female, emotional, modern, convincing, and friendly tone.

        #                 Use the following details:
        #                 Business Name: {bussiness_name}
        #                 Product/Service Name: {product_name}

        #                 The script must:
        #                 - Be written entirely in Hindi
        #                 - Sound warm, engaging, and natural
        #                 - Fit naturally into 7 seconds when spoken
        #                 - Highlight the product/service benefit quickly

        #                 Example (English example for reference only):
        #                 "Hey loves! {bussiness_name} just dropped the newest {product_name} and it is a total must-try! Tap the link below."

        #                 Output: Only the final script in Hindi. No explanations, no formatting, and no extra text.
        #                 """

        prompt = """
“Stop scrolling — Ghansoli के best salons यहीं हैं!”
...
मैंने अभी Ghansoli के top luxury salons explore किए हैं, 
और omg… you NEED to see this!!
...
अगर आपका vibe है relax, glow, repeat, 
तो Etheana Salon is that place — 
perfect hair spa के लिए .                                         
...
Silky, smooth, main-character hair चाहिए?

तो CASA BARBATO  Salon का keratin treatment 
मेरा current favorite है 
...
और जब बात हो fresh, trendy haircut की ....
Glamour Heaven Salon कभी disappoint नहीं करता — 
हर बार style बिल्कुल on point!
...
हम ला रहे हैं और भी
 beauty, glow-ups, और ...
premium experiences
तो follow करो अभी और कुछ भी miss मत करो!



"""

        video_file = request.files.get("video_file")


        os.makedirs("uploads", exist_ok=True)
        ext = os.path.splitext(video_file.filename)[1] or ".mp4"
        video_filename = f"video_{uuid.uuid4().hex[:10]}{ext}"
        video_path = os.path.join("uploads", video_filename)
        video_file.save(video_path)

        

        # prompt = prompt_generation(system_prompt,input_prompt)

        audio_file = text_to_speech(prompt)

        video_generation = generate_video(audio_file,video_path)

        return jsonify({
            "status":"success",
            "video_prompt":prompt,
            "output":video_generation
        }),200



  
        

    # If template not matched:
    return jsonify({"error": "Invalid template"}), 400



    


if __name__ == "__main__":
    app.run(debug=True)
