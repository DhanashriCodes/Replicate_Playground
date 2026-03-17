
from flask import Flask, request, jsonify, render_template, send_from_directory
import requests
import os
import replicate
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# REPLICATE API TOKEN
os.environ["REPLICATE_API_TOKEN"] = os.getenv("REPLICATE_API_TOKEN")

# Ensure output directory exists
OUTPUT_DIR = "output/images"
os.makedirs(OUTPUT_DIR, exist_ok=True)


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



def image_to_video_generation_pixverse(image_path,prompt):

    image_url = create_image_url(image_path)



    output = replicate.run(
        "pixverse/pixverse-v5",
        input={
            "image": image_url,
            "effect": "None",
            "prompt": prompt,
            "quality": "360p",
            "duration": 8,
            "aspect_ratio": "16:9",
            "negative_prompt": ""
        }
    )

    # output is a direct URL string
    print("Video URL:", output)

    # Download the video
    video_data = requests.get(output).content

    filename = "video_output.mp4"
    with open(filename, "wb") as file:
        file.write(video_data)

    return filename

    


if __name__=="__main__":

    image_path = r"C:\Playground_replicate_AI\img1.png"
    prompt = "dancing girl"    
    

    result = image_to_video_generation_pixverse(image_path,prompt)
    print(result)