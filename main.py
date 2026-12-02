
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
                                "Act as SIMPLY_AI, an intelligent Roblox Rivals "
"gameplay review assistant. Analyse the uploaded "
"screenshot and provide: "
"1. Situation: Explain what is happening. "
"2. Opponents: Identify visible opponents, if any. "
"3. Positioning: Review the player's visible position. "
"4. Loadout: Identify visible weapons and equipment. "
"5. Gameplay feedback: Suggest practical improvements. "
"6. Confidence: Clearly distinguish visible facts from guesses. "
"Never invent details that cannot be seen. "
"If the screenshot is not gameplay, explain what it shows instead."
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
            max_completion_tokens=700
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
