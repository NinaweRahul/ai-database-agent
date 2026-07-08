import os
import time
from dotenv import load_dotenv
from google import genai
# Import ToolCodeExecution explicitly along with the other types
from google.genai.types import Tool, ToolCodeExecution, GenerateContentConfig, UploadFileConfig

# 1. Load settings
load_dotenv()

# 2. Initialize the Google GenAI Client
client = genai.Client()

if __name__ == "__main__":
    print("=== Launching Lesson 5 Code Interpreter Agent ===")
    
    csv_file_path = "./data/all-states-history_trimmed.csv"
    
    print(f"\nUploading local dataset ({csv_file_path}) to Gemini File Storage...")
    uploaded_file = client.files.upload(
    file=csv_file_path,
    config=UploadFileConfig(mime_type="text/csv"))
    print(f"-> File successfully uploaded! Remote URI Name: {uploaded_file.name}")
    
    QUESTION = (
        "Using the attached all-states-history.csv file, find out how many "
        "hospitalized people we had in Alaska on 2021-03-05. "
        "Look into the hospitalizedIncrease column."
    )
    
    print(f"\nUser Query: {QUESTION}")
    print("Processing query using Code Execution sandbox tools...")
    
    # 5. Connect the proper tool configuration using ToolCodeExecution()
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[uploaded_file, QUESTION],
        config=GenerateContentConfig(
            tools=[Tool(code_execution=ToolCodeExecution())],
            temperature=0.0
        )
    )
    
    # 6. Stream and inspect the execution steps and final answer
    print("\n=== Agent Analytical Process Logs ===")
    for part in response.candidates[0].content.parts:
        if part.executable_code:
            print("\n>>> AI Model wrote and executed the following Python code:")
            print("-" * 60)
            print(part.executable_code.code.strip())
            print("-" * 60)
            
        elif part.code_execution_result:
            print(f">>> Sandbox Output Result:\n{part.code_execution_result.output.strip()}\n")
            
        elif part.text:
            print(part.text)
            
    print("=" * 40)