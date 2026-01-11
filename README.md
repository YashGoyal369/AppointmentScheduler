# AI-Powered Appointment Scheduler

This backend service uses Optical Character Recognition (OCR) and a Large Language Model (Google's Gemini) to parse appointment requests from text or images and convert them into structured JSON data.

---

## ✨ Features

* **Dual Input:** Accepts both plain `text` and `image` (e.g., screenshots, photos of notes) appointment requests.
* **Advanced OCR:** Utilizes an image preprocessing pipeline (resizing, grayscaling, adaptive thresholding) with Tesseract for improved accuracy on noisy images.
* **AI-Powered NLP:** Leverages the Google Gemini API to perform robust entity extraction (department, date, time) and normalization.
* **Intelligent Guardrails:** Includes custom business logic to handle ambiguous requests and enforce scheduling rules (e.g., checking for requests outside of business hours).
* **Structured JSON Output:** Converts unstructured requests into a clean, predictable JSON format.

---

## 🏛️ Architecture

The service follows a multi-step pipeline for each request:

1.  **Input Reception:** A FastAPI endpoint receives a `multipart/form-data` request containing either text or an image.
2.  **Text Extraction:** If an image is provided, it's processed through an OpenCV pipeline for cleanup and then analyzed by Tesseract for OCR. If text is provided, it's used directly.
3.  **AI Analysis:** The extracted text is sent to the Google Gemini Pro model with a detailed prompt, asking it to extract entities and normalize them into a structured format.
4.  **Guardrail Validation:** The structured output from the AI is checked against custom business rules (e.g., are the hours unusual?).
5.  **Final Response:** The final, validated JSON object is returned to the client.

### Tech Stack

* **Backend:** **Python 3.9+** with **FastAPI**
* **OCR Engine:** **Tesseract**
* **Image Processing:** **OpenCV** & **Pillow**
* **AI / LLM:** **Google Gemini API** (`google-generativeai`)
* **Server:** **Uvicorn**

---

## 🚀 Getting Started

Follow these instructions to set up and run the project locally.

### Prerequisites

* **Python 3.9+** and `pip`.
* **Tesseract-OCR Engine**: You must install the Tesseract engine on your system. Follow the official installation guide: [Tesseract Installation](https://github.com/tesseract-ocr/tessdoc/blob/main/Installation.md)

### Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repository-url>
    cd <your-repository-name>
    ```

2.  **Create and activate a Python virtual environment:**
    ```bash
    # Create the environment
    python3 -m venv venv

    # Activate it (on macOS/Linux)
    source venv/bin/activate

    # Or on Windows
    # venv\Scripts\activate
    ```

3.  **Install the required dependencies:**
    A `requirements.txt` file is provided for convenience.
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up your API Key:**
    * Get your free Google Gemini API key from [Google AI Studio](https://aistudio.google.com/).
    * Create a file named `.env` in the project root.
    * Add your API key to the `.env` file like this:
        ```
        GOOGLE_API_KEY="your-google-api-key-goes-here"
        ```

### Running the Server

Once the setup is complete, run the application using Uvicorn:

```bash
uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000`. You can access the interactive documentation at `http://12-7.0.0.1:8000/docs`.

---

## 📲 API Usage

### Endpoint: `POST /v1/schedule`

This endpoint processes the appointment request. It accepts a `multipart/form-data` payload.

**Parameters:**

* `text` (string, optional): The appointment request as plain text.
* `image` (file, optional): An image file containing the request.

> **Note:** For best results with images, **crop the screenshot** to include only the relevant text, removing UI buttons and menus.

### Sample Requests (cURL)

The commands below are single-line to ensure they can be copied and pasted directly into your terminal.

#### For macOS / Linux Terminals

**1. Text-based Request:**
```bash
curl -X POST -H "Content-Type: multipart/form-data" -F "text=Can we book a dental appointment for next Tuesday at 4pm?" http://127.0.0.1:8000/v1/schedule
```

**2. Image-based Request:**
```bash
curl -X POST -H "Content-Type: multipart/form-data" -F "image=@/path/to/your/cropped_screenshot.png" [http://127.0.0.1:8000/v1/schedule](http://127.0.0.1:8000/v1/schedule)
```

#### For Windows Command Prompt (cmd.exe)

**1. Text-based Request:**
```cmd
curl -X POST -H "Content-Type: multipart/form-data" -F "text=Can we book a dental appointment for next Tuesday at 4pm?" [http://127.0.0.1:8000/v1/schedule](http://127.0.0.1:8000/v1/schedule)
```

**2. Image-based Request:**
```cmd
curl -X POST -H "Content-Type: multipart/form-data" -F "image=@C:\path\to\your\cropped_screenshot.png" [http://127.0.0.1:8000/v1/schedule](http://127.0.0.1:8000/v1/schedule)
```

### Sample Responses

**Successful Response:**

```json
{
  "appointment": {
    "department": "Dental",
    "date": "2025-10-14",
    "time": "16:00",
    "tz": "Asia/Kolkata"
  },
  "status": "ok"
}
```

**Guardrail Clarification (Unusual Time):**

```json
{
  "status": "needs_clarification",
  "message": "The requested time (2025-10-05 at 07:00) is outside of regular business hours (9 AM - 10 PM). Please confirm if this is for a serious case, or request a different time."
}
```

**AI Clarification (Ambiguous Request):**

```json
{
  "status": "needs_clarification",
  "message": "I can schedule an appointment for you, but I need a specific date and time. Could you please provide them?"
}
```
