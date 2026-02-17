from typing import Any, Dict, List
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from state import AgentState
from store import store
import json
import os

# Initialize LLM
llm = ChatGoogleGenerativeAI(model="gemini-flash-latest", temperature=0)

def load_profile(state: AgentState):
    """
    Node to load the user profile from the store.
    """
    user_id = state["user_id"]
    profile = store.get_user_profile(user_id)
    return {"user_profile": profile}

def chatbot(state: AgentState):
    """
    Core chatbot node that generates responses based on profile.
    """
    messages = state["messages"]
    profile = state["user_profile"]
    
    # Construct system instructions from profile
    system_instructions = "You are a helpful domain-specific assistant for an educational SaaS platform."
    
    if profile.get("preferences"):
        system_instructions += f"\n\nUser Preferences: {json.dumps(profile['preferences'])}"
    
    if profile.get("topics_of_interest"):
        system_instructions += f"\n\nUser Interests: {', '.join(profile['topics_of_interest'])}"
        
    if profile.get("system_instructions"):
        system_instructions += f"\n\nLearned Instructions: {profile['system_instructions']}"

    # Add system message to the beginning of the context (for this turn only)
    # In a real app, you might manage history truncation here.
    messages_with_system = [SystemMessage(content=system_instructions)] + messages
    
    response = llm.invoke(messages_with_system)
    return {"messages": [response]}

def feedback_analyzer(state: AgentState):
    """
    Analyzes the last interaction for implicit or explicit feedback.
    """
    messages = state["messages"]
    last_user_message = messages[-2] if len(messages) >= 2 else None
    last_bot_message = messages[-1]
    
    if not last_user_message or not isinstance(last_user_message, HumanMessage):
        return {"feedback_queue": []}

    # We use the LLM to analyze the interaction for feedback signals
    analyzer_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert at analyzing conversation for feedback and learning opportunities. "
                   "Identify if the user is providing explicit feedback (positive/negative), "
                   "correcting the assistant, or expressing a preference.\n"
                   "Return JSON with keys: 'type' (preference, correction, feedback, none), "
                   "'content' (the extracted learning), and 'confidence' (0.0-1.0)."),
        ("human", "User: {user_input}\nAssistant: {assistant_output}\n\nDid the user provide feedback or correction?")
    ])
    
    # Create formatted messages directly to avoid pipe mocking issues
    formatted_messages = analyzer_prompt.format_messages(
        user_input=last_user_message.content,
        assistant_output=last_bot_message.content
    )
    
    result = llm.invoke(formatted_messages)

    # Handle Gemini's potential list-based content
    content = result.content
    if isinstance(content, list):
        # Join all text parts
        content = "".join([part.get("text", "") for part in content if part.get("type") == "text"])
    
    try:
        # Simple parsing for demo purposes. In production, use structured output parsing.
        # Check if the result looks like JSON
        content = content.strip()
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```json")[1].split("```")[0]
            
        feedback_data = json.loads(content)
        
        # Threshold for acting on feedback
        if feedback_data.get("confidence", 0) > 0.7 and feedback_data.get("type") != "none":
            return {"feedback_queue": [feedback_data]}
            
    except Exception as e:
        print(f"Error parsing feedback analysis: {e}")
        
    return {"feedback_queue": []}

def profile_updater(state: AgentState):
    """
    Updates the persistent profile based on the feedback queue.
    """
    feedback_queue = state.get("feedback_queue", [])
    user_id = state["user_id"]
    profile = state["user_profile"]
    
    updates = {}
    
    for item in feedback_queue:
        if item["type"] == "preference":
            # Example: "I prefer python" -> preferences: {"language": "python"}
            # For this demo, we'll just store the raw content or infer key/value if possible.
            # A real implementation would have a schema mapping.
            if "preferences" not in updates:
                updates["preferences"] = {}
            
            # Simplified: just storing the description for now to show the loop works
            # In a real app we'd parse "I use python" to {"language": "python"}
            updates["preferences"][f"learned_{len(profile['preferences'])}"] = item["content"]
            
        elif item["type"] == "correction":
            # Add to learned instructions
            current_instr = profile.get("system_instructions", "")
            new_instr = f"\n- {item['content']}"
            updates["system_instructions"] = current_instr + new_instr
            
    if updates:
        store.update_user_profile(user_id, updates)
        # Reload profile to reflect changes in state
        return {"user_profile": store.get_user_profile(user_id), "feedback_queue": []}
        
    return {"feedback_queue": []}
