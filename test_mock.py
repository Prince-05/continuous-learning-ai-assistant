import json
import os
from unittest.mock import MagicMock, patch

# Set dummy key before importing nodes to avoid instantiation error
os.environ["GOOGLE_API_KEY"] = "dummy-key"

from state import AgentState
from nodes import feedback_analyzer, profile_updater
from store import SimpleStore

from langchain_core.messages import HumanMessage, AIMessage

def test_feedback_analysis_mock():
    """
    Test that feedback analyzer correctly parses mock LLM output.
    """
    # Mock the LLM chain
    with patch("nodes.llm") as mock_llm:
        mock_response = MagicMock()
        mock_response.content = '```json\n{"type": "preference", "content": "wants python", "confidence": 0.9}\n```'
        mock_llm.invoke.return_value = mock_response

        # Create a dummy state with real message objects
        msg_human = HumanMessage(content="I prefer python code.")
        msg_bot = AIMessage(content="Here is some code.")
        
        state = {
            "messages": [msg_human, msg_bot],
            "user_id": "test_user",
            "user_profile": {}
        }
        
        # Run node
        result = feedback_analyzer(state)
        
        # Verify
        assert len(result["feedback_queue"]) == 1
        item = result["feedback_queue"][0]
        assert item["type"] == "preference"
        assert item["content"] == "wants python"
        print("Feedback Analyzer Test Passed!")

def test_profile_update_mock():
    """
    Test that profile updater correctly updates the store.
    """
    # Setup store with temporary file
    test_store_file = "test_store.json"
    if hasattr(SimpleStore, "_save_store"):
        pass # assume it works
        
    with patch("nodes.store") as mock_store:
        mock_store.get_user_profile.return_value = {"preferences": {}}
        
        state = {
            "user_id": "test_user",
            "user_profile": {"preferences": {}},
            "feedback_queue": [{"type": "preference", "content": "wants python"}]
        }
        
        result = profile_updater(state)
        
        # Validate that store.update_user_profile was called
        mock_store.update_user_profile.assert_called()
        args = mock_store.update_user_profile.call_args
        assert args[0][0] == "test_user"
        assert "preferences" in args[0][1]
        print("Profile Updater Test Passed!")

if __name__ == "__main__":
    test_feedback_analysis_mock()
    test_profile_update_mock()
