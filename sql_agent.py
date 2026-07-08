import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
# Import the SQL connection wrapper and the specialized SQL agent creator
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent

# 1. Load your environment variables
load_dotenv()

# 2. Initialize the Google Gemini LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.0
)

# 3. Connect LangChain to your newly created local SQLite database file
database_file_path = "./db/test.db"
db = SQLDatabase.from_uri(f"sqlite:///{database_file_path}")

# 4. Construct the SQL Agent
# We pass the model, the database connection, and turn verbose=True on
agent_executor = create_sql_agent(
    llm=llm,
    db=db,
    verbose=True,
    agent_type="tool-calling" # Tells the agent to treat SQL execution actions as specific tool parameters
)

# 5. Define the exact business query from your lecture screen
QUESTION = (
    "How many patients were hospitalized during July 2020 "
    "in Texas, and nationwide as the total of all states? "
    "Use the hospitalizedIncrease column"
)

# 6. Run the agent
if __name__ == "__main__":
    print("=== Launching LangChain SQL Agent ===")
    response = agent_executor.invoke({"input": QUESTION})
    output_data = response["output"]

    def extract_clean_text(output_data):
        if isinstance(output_data, str):
            return output_data.strip()

        if isinstance(output_data, list):
            pieces = []
            for item in output_data:
                if isinstance(item, str):
                    pieces.append(item)
                elif isinstance(item, dict):
                    # Only keep actual text blocks, ignore thinking/tool_use/etc.
                    if item.get("type") == "text":
                        pieces.append(item.get("text", ""))
            return "".join(pieces).strip()

        return str(output_data).strip()

    final_clean_response = extract_clean_text(output_data)
    print("\n=== Final SQL Agent Response ===")
    print(final_clean_response or "[No text content returned by agent]")