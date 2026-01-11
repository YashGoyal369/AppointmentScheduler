import os
import re
import json
from datetime import datetime
from typing import Optional

import cv2
import numpy as np
import pytesseract
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
import google.generativeai as genai

# --- Configuration ---
# Load environment variables from the .env file
load_dotenv()
# Configure the Google AI client with the API key
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# --- FastAPI App Initialization ---
app = FastAPI(
    title="AI Appointment Scheduler",
    description="An API to parse and schedule appointments from text or images.",
    version="1.0.0",
)

# --- Helper Functions ---
def is_unusual_time(date_str: str, time_str: str) -> bool:
    """
    Checks if a given time is outside standard business hours.
    (9:00 AM - 10:00 PM)
    """
    try:
        appointment_dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")

        # Check if the time is outside 9 AM to 10 PM (22:00)
        if not (9 <= appointment_dt.hour < 22):
            return True

        return False
    except (ValueError, TypeError):
        # If date/time format is invalid or None, treat it as not unusual
        return False


def parse_appointment_with_ai(text: str) -> dict:
    """
    Uses Google's Gemini model to extract and normalize appointment details.
    """
    today = datetime.now().strftime("%A, %B %d, %Y")

    prompt = f"""
    You are an expert appointment scheduling assistant. Your task is to extract appointment details from the user's text, normalize them, and provide a JSON output.

    # CONTEXT
    - The current date is: {today}.
    - The target timezone is: "Asia/Kolkata".
    - Ignore any gibberish or non-relevant text from OCR. Focus only on the user's request.

    # INSTRUCTIONS
    1. Analyze the following user text to identify the department/reason, date phrase, and time phrase.
    2. Normalize the extracted date into "YYYY-MM-DD" and time into "HH:mm" format.
    3. If the department, date, or time is missing or ambiguous, you MUST return a clarification request. Do not guess.
    4. Your final output MUST be a single, valid JSON object, with no other text or markdown formatting.

    # USER TEXT
    "{text}"

    # REQUIRED JSON OUTPUT FORMAT
    If successful:
    {{
      "status": "ok",
      "appointment": {{
        "department": "<normalized department name or 'General' if not specified>",
        "date": "<YYYY-MM-DD>",
        "time": "<HH:mm>"
      }}
    }}

    If ambiguous:
    {{
      "status": "needs_clarification",
      "message": "<A clear question to the user asking for more information>"
    }}
    """

    try:
        model = genai.GenerativeModel("models/gemini-pro-latest")
        response = model.generate_content(prompt)

        # Clean the response to ensure it's just the JSON
        json_string = re.sub(
            r"```json\n|```", "", response.text, flags=re.MULTILINE
        ).strip()

        return json.loads(json_string)

    except Exception as e:
        print(f"Error calling AI model: {e}")
        raise HTTPException(
            status_code=500, detail="Failed to get a valid response from the AI model."
        )


# --- API Endpoints ---
@app.get("/health", tags=["Health Check"])
def health_check():
    """A simple health check endpoint to confirm the API is running."""
    return {"status": "ok", "message": "API is running successfully"}


@app.post("/v1/schedule", tags=["Scheduling"])
async def create_schedule_request(
    text: Optional[str] = Form(None), image: Optional[UploadFile] = File(None)
):
    """
    Parses natural language or document-based appointment requests.
    """
    if not text and not image:
        raise HTTPException(
            status_code=400, detail="Please provide either 'text' or an 'image' file."
        )

    extracted_text = ""
    if image:
        try:
            image_bytes = await image.read()
            np_arr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

            # --- Image Preprocessing Pipeline ---
            # 1. Resize image to simulate higher DPI
            new_width = int(img.shape[1] * 2)
            new_height = int(img.shape[0] * 2)
            resized_image = cv2.resize(
                img, (new_width, new_height), interpolation=cv2.INTER_CUBIC
            )
            # 2. Convert to grayscale
            gray_image = cv2.cvtColor(resized_image, cv2.COLOR_BGR2GRAY)
            # 3. Apply adaptive thresholding
            binary_image = cv2.adaptiveThreshold(
                gray_image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
            )

            # 4. Perform OCR on the processed image
            extracted_text = pytesseract.image_to_string(binary_image)
        except Exception as e:
            raise HTTPException(
                status_code=500, detail=f"Error processing image: {str(e)}"
            )
        finally:
            await image.close()
    else:
        extracted_text = text

    if not extracted_text.strip():
        raise HTTPException(
            status_code=400, detail="Could not extract any text from the input."
        )
    
    # --- AI Processing Step ---
    ai_result = parse_appointment_with_ai(extracted_text)

    if ai_result.get("status") == "ok":
        appointment_details = ai_result.get("appointment", {})
        appointment_date = appointment_details.get("date")
        appointment_time = appointment_details.get("time")

        # --- Business Logic Guardrail ---
        if is_unusual_time(appointment_date, appointment_time):
            return {
                "status": "needs_clarification",
                "message": f"The requested time ({appointment_date} at {appointment_time}) is outside of regular business hours (9 AM - 10 PM). Please confirm if this is for a serious case, or request a different time.",
            }

        final_response = {
            "appointment": {**appointment_details, "tz": "Asia/Kolkata"},
            "status": "ok",
        }
        return final_response
    else:
        return ai_result