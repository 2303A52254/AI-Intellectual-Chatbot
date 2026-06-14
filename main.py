from fastapi import FastAPI
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI()

# Get API key
API_KEY = os.getenv("OPENROUTER_API_KEY")

# Memory storage (ChatGPT-like)
chat_memory = {}

@app.get("/chat")
def chat(user_id: str, message: str):
    try:
        # Create memory for new user
        if user_id not in chat_memory:
            chat_memory[user_id] = []

        # Add user message
        chat_memory[user_id].append({
            "role": "user",
            "content": message
        })

        # Call OpenRouter API
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                # ✅ FIXED MODEL (NO MORE ERROR)
                "model": "openai/gpt-3.5-turbo",
                "messages": chat_memory[user_id]
            }
        )

        data = response.json()

        # Safe response handling
        if "choices" in data:
            reply = data["choices"][0]["message"]["content"]
        elif "error" in data:
            reply = f"API Error: {data['error']}"
        else:
            reply = str(data)

        # Save assistant reply
        chat_memory[user_id].append({
            "role": "assistant",
            "content": reply
        })

        return {"response": reply}

    except Exception as e:
        return {"response": f"Error: {str(e)}"}