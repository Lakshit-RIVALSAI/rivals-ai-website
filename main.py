
import os
import io
import base64

from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from groq import AsyncGroq
from PIL import Image

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError("GROQ_API_KEY is missing from .env")

client = AsyncGroq(api_key=api_key)

app = FastAPI(title="SIMPLY_AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "SIMPLY_AI backend is running!"}


@app.post("/analyse")
async def analyse_screenshot(file: UploadFile = File(...)):

    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Please upload an image."
        )

    image_data = await file.read()

    if not image_data:
        raise HTTPException(
            status_code=400,
            detail="The uploaded image is empty."
        )

    if len(image_data) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Image is too large. Maximum 10 MB."
        )

    try:
        image = Image.open(io.BytesIO(image_data))
        image.verify()

        encoded_image = base64.b64encode(
            image_data
        ).decode("utf-8")

        image_url = (
            f"data:{file.content_type};base64,{encoded_image}"
        )

        response = await client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                           
"text": (
    "Act as SIMPLY_AI, a reliable Roblox Rivals gameplay "
    "review assistant. Analyse the screenshot using only "
    "visible evidence. Follow these rules carefully: "
    "1. Situation: Describe the visible game environment. "
    "2. Opponents: Distinguish real players from training "
    "dummies. If uncertain, say so. "
    "3. Positioning: Describe visible player position "
    "without assuming unseen movement. "
    "4. Loadout: Name weapons only when clearly identifiable. "
    "Otherwise describe their appearance. "
    "5. Gameplay feedback: Give useful suggestions only "
    "when supported by visible evidence. "
    "6. Accuracy: Never claim to know aim accuracy, recoil "
    "control, movement or performance from one still image. "
    "7. Confidence: Label observations as High, Medium or "
    "Low confidence and explain uncertainty. "
    "Never invent details. If this is not gameplay, explain "
    "what the image actually shows."
)

                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": image_url
                            }
                        }
                    ]
                }
            ],
            max_completion_tokens=900
        )

        analysis = response.choices[0].message.content

        if not analysis:
            raise RuntimeError("The AI returned an empty response.")

        return {"analysis": analysis}

    except HTTPException:
        raise

    except Exception as error:
        print("SIMPLY_AI ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="AI analysis failed. Check the backend terminal."
        ) from error
