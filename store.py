import json
import os
from typing import Dict, Any, Optional

class SimpleStore:
    def __init__(self, storage_file: str = "user_store.json"):
        self.storage_file = storage_file
        self._load_store()

    def _load_store(self):
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'r') as f:
                    self.data = json.load(f)
            except json.JSONDecodeError:
                self.data = {}
        else:
            self.data = {}

    def _save_store(self):
        with open(self.storage_file, 'w') as f:
            json.dump(self.data, f, indent=2)

    def get_user_profile(self, user_id: str) -> Dict[str, Any]:
        return self.data.get(user_id, {
            "preferences": {},
            "topics_of_interest": [],
            "system_instructions": ""
        })

    def update_user_profile(self, user_id: str, updates: Dict[str, Any]):
        profile = self.get_user_profile(user_id)
        
        # Deep merge for preferences
        if "preferences" in updates:
            profile["preferences"].update(updates["preferences"])
        
        if "topics_of_interest" in updates:
            # Add unique new topics
            current_topics = set(profile["topics_of_interest"])
            new_topics = set(updates["topics_of_interest"])
            profile["topics_of_interest"] = list(current_topics.union(new_topics))
            
        if "system_instructions" in updates:
            # update system instructions if provided
             profile["system_instructions"] = updates["system_instructions"]

        self.data[user_id] = profile
        self._save_store()

# Singleton instance for simplicity in this demo
store = SimpleStore()
