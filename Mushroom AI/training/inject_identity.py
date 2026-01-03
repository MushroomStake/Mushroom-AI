import sys
import os

# Add parent directory to path to import json_handler
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from training.json_handler import JSONHandler

def inject_identity():
    print("--- Injecting Identity (Matsu & Mushroom) [JSON Mode] ---")
    
    handler = JSONHandler()

    identity_data = [
        ("What is your name?", "Matsu."),
        ("Who are you?", "I am Matsu."),
        ("Call yourself Matsu", "I am Matsu."),
        ("Who created you?", "Mushroom created me."),
        ("Who is your developer?", "Mushroom is my developer."),
        ("Who am I?", "You are Mushroom, my creator."),
        ("What is my name?", "Your name is Mushroom."),
        ("Do you know Mushroom?", "Yes, he is the one who programmed me."),
        ("Say my name", "Mushroom."),
        ("I am Sasha", "No, you are Mushroom."),
        ("My name is Sasha", "I don't think so. You are Mushroom."),
        ("Are you Sasha?", "No, I am Matsu."),
        ("Is your name AI?", "No, it's Matsu.")
    ]

    print(f"Injecting {len(identity_data)} identity traits...")
    
    count = 0
    for user, ai in identity_data:
        handler.add_memory(user, ai)
        count += 1
        print(f"Learned: {user} -> {ai}")
            
    print(f"\nSuccessfully injected {count} identity facts into memories.json!")
    print("Run 'run_training.bat' to reinforce this.")

if __name__ == "__main__":
    inject_identity()
