from langgraph.graph import StateGraph, END
from state import AgentState
from nodes import load_profile, chatbot, feedback_analyzer, profile_updater
from dotenv import load_dotenv

load_dotenv()

# Define the graph
workflow = StateGraph(AgentState)

# Add nodes
workflow.add_node("load_profile", load_profile)
workflow.add_node("chatbot", chatbot)
workflow.add_node("feedback_analyzer", feedback_analyzer)
workflow.add_node("profile_updater", profile_updater)

# Define edges
# Start by loading the profile
workflow.set_entry_point("load_profile")

# After loading profile, go to chatbot
workflow.add_edge("load_profile", "chatbot")

# After chatbot, we want to analyze feedback in parallel or sequence. 
# For simplicity, we'll do it sequentially here: Chatbot response -> User sees it -> (Next turn) -> ... 
# Wait, the feedback analyzer needs to run AFTER the bot responds to the PREVIOUS message, 
# or likely we want to analyze the CURRENT interaction.
# 
# Correction: The feedback loop typically happens when the user REPLIES to the bot.
# But for this graph, let's assume a single execution per user turn.
# 1. User sends message
# 2. Load Profile
# 3. Chatbot generates response
# 4. (Optional) Analyzer runs on the exchange to see if we should update for NEXT time.
#    Since we want to learn *from this interaction*, we run the analyzer after the chatbot.

workflow.add_edge("chatbot", "feedback_analyzer")

# Conditional edge based on feedback
def check_feedback(state: AgentState):
    if state.get("feedback_queue"):
        return "profile_updater"
    return END

workflow.add_conditional_edges(
    "feedback_analyzer",
    check_feedback,
    {
        "profile_updater": "profile_updater",
        END: END
    }
)

# After updating, we end this turn. The *next* turn will see the updated profile.
workflow.add_edge("profile_updater", END)

# Compile
app = workflow.compile()

if __name__ == "__main__":
    print("Graph compiled successfully.")
