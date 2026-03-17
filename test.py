import replicate
import os
import requests
import uuid
from dotenv import load_dotenv

load_dotenv()


os.environ["REPLICATE_API_TOKEN"] = os.getenv("REPLICATE_API_TOKEN")



OUTPUT_DIR = "output/images"
os.makedirs(OUTPUT_DIR, exist_ok=True)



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






if __name__ == '__main__':
    logo= r"C:\Playground_replicate_AI\Chole house logo (1).png"
    
    image_uri = create_image_url(logo)

    prompt = f"""Create a high-resolution, cinematic digital photograph of a large, 
        cardboard shipping box placed on a premium wooden floor in a minimal, modern room.
        The box should be positioned in the center, captured from a front angle with the camera 
        placed at a far distance.
        Print the {image_uri} clearly and boldly on the front side of the box in a branded style. 
        Ensure soft realistic lighting, subtle shadows, and a clean, elegant background that looks like
        a tech showroom or luxury product space.
        Do not focus on the shape or style of the box — keep it simple and realistic.9:16"""
    
    output =image_to_image_model(image_uri,prompt)
    print(output) 
