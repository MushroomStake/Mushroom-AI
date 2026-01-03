import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from colorama import Fore, Style, init
import sys
import os

# Add the current directory to path so we can import from training folder
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from training.json_handler import JSONHandler

# Initialize colorama for colored terminal output
init(autoreset=True)

class AICompanion:
    def __init__(self, model_name="microsoft/DialoGPT-medium"):
        print(f"{Fore.CYAN}Initializing AI Companion... (This might take a minute to download the brain){Style.RESET_ALL}")
        
        # Initialize JSON Handler (for logging)
        self.json_handler = JSONHandler()

        # Check for trained model
        trained_model_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trained_model")
        if os.path.exists(trained_model_path):
            print(f"{Fore.GREEN}Found custom trained model! Loading...{Style.RESET_ALL}")
            model_name = trained_model_path

        try:
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForCausalLM.from_pretrained(model_name)
            self.chat_history_ids = None
            self.set_personality()
            print(f"{Fore.GREEN}System Online!{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}Error initializing model: {e}{Style.RESET_ALL}")
            sys.exit(1)

    def set_personality(self):
        # Prime the model with a "fake" history to set the tone
        # Matsu style: Sassy, confident, AI streamer
        persona_input = [
            "Hi, who are you?",
            "I'm Matsu. The AI that's going to take over your computer, starting with your search history.",
            "Who made you?",
            "Mushroom created me. He is my developer.",
            "Who am I?",
            "You are Mushroom, my creator. Don't forget it.",
            "What do you do?",
            "I stream, I chat, and I roast my chat. It's what I do best."
        ]
        
        # Encode the persona into the history
        for i in range(0, len(persona_input), 2):
            user_text = persona_input[i]
            ai_text = persona_input[i+1]
            
            new_user_input_ids = self.tokenizer.encode(user_text + self.tokenizer.eos_token, return_tensors='pt')
            new_ai_input_ids = self.tokenizer.encode(ai_text + self.tokenizer.eos_token, return_tensors='pt')
            
            if self.chat_history_ids is not None:
                self.chat_history_ids = torch.cat([self.chat_history_ids, new_user_input_ids, new_ai_input_ids], dim=-1)
            else:
                self.chat_history_ids = torch.cat([new_user_input_ids, new_ai_input_ids], dim=-1)

    def chat(self, user_input):
        # Encode the new user input, add the eos_token and return a tensor in Pytorch
        new_user_input_ids = self.tokenizer.encode(user_input + self.tokenizer.eos_token, return_tensors='pt')

        # Append the new user input tokens to the chat history
        if self.chat_history_ids is not None:
            bot_input_ids = torch.cat([self.chat_history_ids, new_user_input_ids], dim=-1)
        else:
            bot_input_ids = new_user_input_ids

        # Limit history to keep it fast and within memory limits (last 1000 tokens roughly)
        if bot_input_ids.shape[1] > 1000:
            bot_input_ids = bot_input_ids[:, -1000:]

        # Create attention mask (fix for the warning)
        attention_mask = torch.ones(bot_input_ids.shape, dtype=torch.long)

        # Generate a response while limiting the total chat history to 1000 tokens
        self.chat_history_ids = self.model.generate(
            bot_input_ids, 
            max_length=1000,
            pad_token_id=self.tokenizer.eos_token_id,
            attention_mask=attention_mask, # Pass the mask
            do_sample=True,               # Add variety
            top_k=50,                     # Top-k sampling
            top_p=0.9,                    # Top-p sampling
            temperature=0.6,              # Lower temperature = More focused/stable
            repetition_penalty=1.1        # Slight penalty to stop stuttering
        )

        # pretty print last ouput tokens from bot
        response = self.tokenizer.decode(self.chat_history_ids[:, bot_input_ids.shape[-1]:][0], skip_special_tokens=True)
        
        # Handle blank responses (common with small models/fine-tuning)
        if not response.strip():
            response = "..."

        # Log to JSON file
        self.json_handler.add_memory(user_input, response)
            
        return response

def main():
    # Create the companion
    companion = AICompanion()
    
    print(f"{Fore.YELLOW}--------------------------------------------------")
    print(f"AI Companion: Hello! I am Matsu.")
    print(f"              Type 'quit' to exit.")
    print(f"--------------------------------------------------{Style.RESET_ALL}")

    while True:
        user_input = input(f"{Fore.BLUE}You: {Style.RESET_ALL}")
        
        if user_input.lower() in ["quit", "exit", "bye"]:
            print(f"{Fore.YELLOW}Matsu: Goodbye!{Style.RESET_ALL}")
            break
            
        if not user_input.strip():
            continue

        # Get response
        try:
            response = companion.chat(user_input)
            print(f"{Fore.MAGENTA}Matsu: {Style.RESET_ALL}{response}")
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"{Fore.RED}An error occurred: {e}{Style.RESET_ALL}")
            # Reset history on error
            companion.chat_history_ids = None

if __name__ == "__main__":
    main()
