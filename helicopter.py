import replicate
from dotenv import load_dotenv
import os

load_dotenv()

os.environ["REPLICATE_API_TOKEN"] = os.getenv("REPLICATE_API_TOKEN")
output = replicate.run(
    "wan-video/wan-2.2-i2v-fast",
    input={
        "image": "https://media-zeta.s3.ap-south-1.amazonaws.com/files/20260317/e9bdf575c8262635b7c0cdae517f717d_harNO_1773742752347.png",
        "prompt": "A cinematic aerial wide shot of a busy city intersection in daylight. A large billboard stands beside a highway with moving traffic. A helicopter lowers a massive red fabric that fully covers the billboard, flowing naturally in the wind. The fabric is then pulled away in one continuous motion, instantly revealing a fully printed billboard underneath. No fade, no transition, and no partial visibility before the reveal. The image is already present and only becomes visible after the cloth is removed. The camera continues smoothly with natural motion after the reveal, with no pause, no slowdown, and no change to the billboard content. Light dust rises at the base. Ultra-realistic, cinematic lighting, smooth motion, 4K.",
        "go_fast": True,
        "last_image": "https://media-zeta.s3.ap-south-1.amazonaws.com/files/20260317/edf47178b0ae5f7ef4bef53687ad43fe_kLR3J_1773745325557.png",
        "num_frames": 121,
        "resolution": "720p",
        "sample_shift": 12,
        "frames_per_second": 16,
        "interpolate_output": False,
        "lora_scale_transformer": 1,
        "lora_scale_transformer_2": 1
    }
)

# To access the file URL:
print(output.url)
#=> "http://example.com"

# To write the file to disk:
with open("my-image.png", "wb") as file:
    file.write(output.read())