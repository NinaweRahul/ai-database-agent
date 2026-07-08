import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import tools  # The operational database functions from Lesson 4

# 1. Load configuration environment variables
load_dotenv()

# 2. Re-import your Gemini tool blueprints from Lesson 4
from agent_v4 import gemini_tools

# 3. Initialize the Google GenAI Client
client = genai.Client()

if __name__ == "__main__":
    print("=== Launching Lesson 5 Stateful Assistant ===")

    # 4. Instead of creating an Assistant and a Thread separately, 
    # Gemini creates a managed chat session that keeps history automatically.
    chat = client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            tools=gemini_tools,
            temperature=0.0
        )
    )

    # 5. Define our stateful conversation flow
    user_query = "What was the hospitalized increase in Alaska on 2021-03-05?"
    print(f"\nUser: {user_query}")

    # 6. Send the message. Gemini's SDK natively detects function calls,
    # pauses execution, looks for a matching local python function, 
    # runs it, and automatically submits the tool result back!
    print("Assistant is processing and executing local tools...")
    response = chat.send_message(user_query)

    print("\n=== Final Assistant Response ===")
    print(response.text)

    # 7. Verify the history is being actively maintained statefully
    print("\n--- Verifying Chat History State ---")
    for message in chat.get_history():
        print(f"Role [{message.role}]: Contains {len(message.parts)} data part(s)")