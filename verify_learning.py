import os
from dotenv import load_dotenv

load_dotenv()

from app import app
from store import store
from langchain_core.messages import HumanMessage
import time
import json

# Ensure Google API key is set
if not os.environ.get("GOOGLE_API_KEY"):
    print("Please set GOOGLE_API_KEY in .env file to run this demo.")
    # For CI/CD or demo purposes without key, we might need a mock, 
    # but the instructions imply a working example with LLM.
    # We will exit gracefully if not set.
    exit(1)

USER_ID = "demo_user_123"

def run_chat(user_input):
    print(f"\nUser: {user_input}")
    inputs = {
        "messages": [HumanMessage(content=user_input)],
        "user_id": USER_ID
    }
    
    # Run the graph
    result = app.invoke(inputs)
    
    # Extract response
    bot_response = result["messages"][-1].content
    print(f"Assistant: {bot_response}")
    return result

def main():
    # 0. consistent state
    if os.path.exists("user_store.json"):
        os.remove("user_store.json")
    store.__init__() # Reload store 

    print("--- Session 1: Initial Interaction ---")
    run_chat("How do I write a hello world program?")
    
    print("\n--- Sending Feedback ---")
    # Simulate a user correction/preference on the NEXT turn
    # In a real chat, this would be the user's next message.
    # "I prefer Python, by the way."
    run_chat("I prefer Python, by the way. And keep it brief.")
    
    # The graph structure puts 'feedback_analyzer' after 'chatbot'.
    # So the assistant will reply to "I prefer Python", AND simultaneously (or sequentially)
    # the analyzer will pick up "Preference: Python, Brief".
    # The 'profile_updater' will then run.
    
    print("\n--- Checking Learned Profile ---")
    profile = store.get_user_profile(USER_ID)
    print(f"Stored Profile: {json.dumps(profile, indent=2)}")
    
    print("\n--- Session 2: Verifying Learning ---")
    # Now validte that the next generic question respects the preference
    run_chat("How do I read a file?")
    
    # Verification check
    profile = store.get_user_profile(USER_ID)
    if "python" in str(profile).lower():
        print("\n[SUCCESS] Profile contains 'python'")
    else:
        print("\n[FAILURE] Profile does not contain 'python'")

if __name__ == "__main__":
    main()
