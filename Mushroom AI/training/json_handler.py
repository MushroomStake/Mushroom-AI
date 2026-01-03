import json
import os

class JSONHandler:
    def __init__(self):
        self.file_path = os.path.join(os.path.dirname(__file__), 'memories.json')
        # Create file if it doesn't exist
        if not os.path.exists(self.file_path):
            with open(self.file_path, 'w') as f:
                json.dump([], f)

    def load_data(self):
        with open(self.file_path, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []

    def add_memory(self, user_input, ai_response):
        data = self.load_data()
        # Check for duplicates
        for entry in data:
            if entry['user'] == user_input and entry['ai'] == ai_response:
                return # Already exists
        
        # Add new memory
        data.append({"user": user_input, "ai": ai_response})
        
        with open(self.file_path, 'w') as f:
            json.dump(data, f, indent=4)
        # print("Memory saved to JSON file.")
