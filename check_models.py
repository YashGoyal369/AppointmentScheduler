import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables from .env file
load_dotenv()

# Get API key from environment
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key or api_key == "your_api_key_here":
    print("❌ No valid Google API key found!")
    print("Please:")
    print("1. Get your API key from: https://makersuite.google.com/app/apikey")
    print("2. Update the GOOGLE_API_KEY in your .env file")
    print("3. Run this script again")
    exit(1)

# Configure the SDK with your API key
genai.configure(api_key=api_key)

print("--- Finding available models for your API key ---")

try:
    # List all available models
    models_found = False
    for m in genai.list_models():
        # Check if the model supports the 'generateContent' method
        if 'generateContent' in m.supported_generation_methods:
            print(f"✅ {m.name}")
            models_found = True
    
    if not models_found:
        print("❌ No models found with generateContent support")
    else:
        print(f"\n🎉 Found {sum(1 for m in genai.list_models() if 'generateContent' in m.supported_generation_methods)} available models!")
        
except Exception as e:
    print(f"❌ Error accessing Google AI API: {e}")
    print("Please check your API key and internet connection")

print("-------------------------------------------------")
