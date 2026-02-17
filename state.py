from typing import TypedDict, Annotated, List, Dict, Any
from langgraph.graph.message import add_messages

class UserProfile(TypedDict):
    """
    Represents the persistent user profile and preferences.
    """
    preferences: Dict[str, Any]  # e.g., {"language": "python", "expertise": "beginner"}
    topics_of_interest: List[str]
    system_instructions: str  # Dynamically updated instructions based on feedback

class AgentState(TypedDict):
    """
    Represents the state of the conversation graph.
    """
    messages: Annotated[List[Any], add_messages]
    user_id: str
    user_profile: UserProfile
    feedback_queue: List[Dict[str, Any]] # Collected feedback items to be processed
