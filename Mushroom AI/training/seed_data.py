import sys
import os

# Add parent directory to path to import json_handler
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from training.json_handler import JSONHandler

def seed_data():
    print("--- AI Knowledge Injector (JSON Mode) ---")
    print("Teach your AI specific responses.")
    print("Type 'quit' to exit.")
    
    handler = JSONHandler()

    while True:
        user_input = input("\nUser says: ")
        if user_input.lower() == 'quit':
            break
            
        ai_response = input("AI should reply: ")
        if ai_response.lower() == 'quit':
            break

        handler.add_memory(user_input, ai_response)
        print("Knowledge saved to memories.json!")

if __name__ == "__main__":
    seed_data()
