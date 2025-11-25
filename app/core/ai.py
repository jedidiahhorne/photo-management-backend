"""AI utilities for generating photo descriptions using GPT."""
import base64
from io import BytesIO

import openai
from PIL import Image

from app.core.config import settings


def generate_photo_description(file_content: bytes, filename: str = "") -> str:
    """
    Generate a one-paragraph description of a photo using GPT-5.0 (or GPT-4o as fallback).

    Args:
        file_content: Photo file content as bytes
        filename: Optional filename for context

    Returns:
        Generated description string
    """
    if not settings.OPENAI_API_KEY:
        return "AI description generation is not configured. Please set OPENAI_API_KEY."

    try:
        client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)

        # Convert image to base64 for API
        image = Image.open(BytesIO(file_content))
        # Resize if too large (OpenAI has size limits)
        max_size = 1024
        if image.width > max_size or image.height > max_size:
            image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        
        buffered = BytesIO()
        # Convert to RGB if necessary (for formats like PNG with transparency)
        if image.mode in ("RGBA", "LA", "P"):
            rgb_image = Image.new("RGB", image.size, (255, 255, 255))
            if image.mode == "P":
                image = image.convert("RGBA")
            rgb_image.paste(image, mask=image.split()[-1] if image.mode == "RGBA" else None)
            image = rgb_image
        
        image.save(buffered, format="JPEG", quality=85)
        img_base64 = base64.b64encode(buffered.getvalue()).decode("utf-8")

        # Try GPT-5 first, fallback to GPT-4o if not available
        model = settings.OPENAI_MODEL
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Write a one-paragraph description of this photo. Focus on what you see, the setting, mood, and any notable details.",
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{img_base64}",
                                },
                            },
                        ],
                    }
                ],
                max_tokens=settings.OPENAI_MAX_TOKENS,
            )
        except Exception:
            # Fallback to GPT-4o if GPT-5 is not available
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Write a one-paragraph description of this photo. Focus on what you see, the setting, mood, and any notable details.",
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{img_base64}",
                                },
                            },
                        ],
                    }
                ],
                max_tokens=settings.OPENAI_MAX_TOKENS,
            )

        description = response.choices[0].message.content
        return description.strip() if description else "Unable to generate description."

    except Exception as e:
        return f"Error generating description: {str(e)}"

