import os
import requests
from flask import Flask, render_template, request
from dotenv import load_dotenv
import base64
import time

load_dotenv()

app = Flask(__name__)

HF_API_KEY = os.getenv("HF_API_KEY")

API_URL = "https://router.huggingface.co/hf-inference/models/black-forest-labs/FLUX.1-schnell"

headers = {
    "Authorization": f"Bearer {HF_API_KEY}"
}


# 🔹 Split story into scenes
def split_story(story):
    sentences = story.split(".")
    scenes = [s.strip() for s in sentences if s.strip()]
    return scenes[:5]


# 🔹 Enhance prompt
def enhance_prompt(scene, style):
    return f"{scene}, {style} style, highly detailed, cinematic lighting, 4k"


# 🔹 Generate image
def generate_image(prompt):
    for _ in range(3):
        response = requests.post(API_URL, headers=headers, json={"inputs": prompt})

        print("Status Code:", response.status_code)

        if response.status_code == 200:
            image_bytes = response.content
            return base64.b64encode(image_bytes).decode("utf-8")

        elif response.status_code == 503:
            print("⏳ Model loading... retrying")
            time.sleep(5)

        else:
            print("❌ Error:", response.text)
            return None

    return None


@app.route("/", methods=["GET", "POST"])
def index():
    images = []
    scenes = []
    story = ""  # ✅ IMPORTANT FIX

    if request.method == "POST":
        story = request.form.get("story", "")
        style = request.form.get("style", "realistic")

        scenes = split_story(story)

        valid_scenes = []

        for scene in scenes:
            prompt = enhance_prompt(scene, style)
            img = generate_image(prompt)

            if img:
                images.append(img)
                valid_scenes.append(scene)

        scenes = valid_scenes

    return render_template(
        "index.html",
        images=images,
        scenes=scenes,
        story=story  # ✅ SEND STORY BACK
    )


if __name__ == "__main__":
    app.run(debug=True)