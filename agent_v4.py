import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
# Import the actual operational database functions we built in tools.py
import tools

# 1. Load environment variables
load_dotenv()

# 2. Define the tools using Gemini's native Type system structure
# This matches the 'tools_sql' list from your lecture slide!
tools_blueprint = [
    types.FunctionDeclaration(
        name="get_hospitalized_increase_for_state_on_date",
        description="Retrieves the daily increase in hospitalizations for a specific state on a specific date.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "state_abbr": types.Schema(
                    type=types.Type.STRING,
                    description="The abbreviation of the state (e.g., 'NY', 'CA', 'AK')."
                ),
                "specific_date": types.Schema(
                    type=types.Type.STRING,
                    description="The specific date for the query in 'YYYY-MM-DD' format."
                )
            },
            required=["state_abbr", "specific_date"]
        )
    ),
    types.FunctionDeclaration(
        name="get_positive_cases_for_state_on_date",
        description="Retrieves the daily increase in positive cases for a specific state on a specific date.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "state_abbr": types.Schema(
                    type=types.Type.STRING,
                    description="The abbreviation of the state (e.g., 'NY', 'CA', 'AK')."
                ),
                "specific_date": types.Schema(
                    type=types.Type.STRING,
                    description="The specific date for the query in 'YYYY-MM-DD' format."
                )
            },
            required=["state_abbr", "specific_date"]
        )
    )
]

# Package it into Gemini's expected tool format configuration
gemini_tools = [types.Tool(function_declarations=tools_blueprint)]

# 3. Initialize the modern Google GenAI Client
# It automatically picks up the GEMINI_API_KEY from your .env file
client = genai.Client()

# 4. Set up the conversational prompt message history
messages = [
    types.Content(
        role="user",
        parts=[types.Part.from_text(
            text="What was the hospitalized increase in Alaska on 2021-03-05?"
        )]
    )
]

if __name__ == "__main__":
    print("=== Launching Native Function Calling Agent ===")
    
    # --- Round 1: Send the question and tools to Gemini ---
    print("\nSending initial question to Gemini...")
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=gemini_tools,
            temperature=0.0
        )
    )
    
    # Append Gemini's first response (which contains the tool call request) to the conversation history
    messages.append(response.candidates[0].content)
    
    # Check if Gemini decided it wants to call a function
    if response.function_calls:
        print("\n[Gemini Signal]: Function call detected!")
        
        # Map out our available Python operational functions from tools.py
        available_functions = {
            "get_hospitalized_increase_for_state_on_date": tools.get_hospitalized_increase_for_state_on_date,
            "get_positive_cases_for_state_on_date": tools.get_positive_cases_for_state_on_date
        }
        
        # Process each tool execution requested by the model
        for function_call in response.function_calls:
            name = function_call.name
            args = function_call.args  # This is already a clean Python dictionary!
            
            print(f"-> Model wants to execute: {name}")
            print(f"-> Extracted Arguments: {args}")
            
            # Dynamically look up and call our local function from tools.py using unpacking (**)
            target_function = available_functions[name]
            local_db_response = target_function(**args)
            
            print(f"-> Local Database Output: {local_db_response}")
            
            # --- Round 2: Package the tool execution result into Gemini's format ---
            tool_response_part = types.Part.from_function_response(
                name=name,
                response={"result": local_db_response}
            )
            
            # Append the data back into the conversation history with the 'tool' role
            messages.append(
                types.Content(
                    role="tool",
                    parts=[tool_response_part]
                )
            )
            
        # --- Round 3: Send the conversation history back to Gemini for the final summary ---
        print("\nSending database results back to Gemini for final response formulation...")
        final_response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages
        )
        
        print("\n=== Final Native Agent Response ===")
        print(final_response.text)
        
    else:
        # If no function calling was required, just print the direct conversational output
        print("\n=== Final Native Agent Response ===")
        print(response.text)