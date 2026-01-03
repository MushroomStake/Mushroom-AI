import os
import sys
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, Trainer, TrainingArguments, DataCollatorForLanguageModeling
from datasets import Dataset
import pandas as pd

# Add parent directory to path to import json_handler
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from training.json_handler import JSONHandler

def train_model():
    print("Loading memories from JSON file...")
    handler = JSONHandler()
    data = handler.load_data()
    
    if not data:
        print("No training data found in memories.json! Run the injection scripts first.")
        return

    print(f"Found {len(data)} conversation pairs.")

    # Prepare data for DialoGPT
    # We need to concatenate user input and response with the EOS token
    model_name = "microsoft/DialoGPT-medium"
    
    # Check for trained model to continue training
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "trained_model")
    if os.path.exists(output_dir):
        print("Loading previous Matsu brain to continue training...")
        model_name = output_dir
    
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    tokenizer.pad_token = tokenizer.eos_token

    dataset_data = []
    for entry in data:
        # Format: User Input <EOS> AI Response <EOS>
        conversation = entry['user'] + tokenizer.eos_token + entry['ai'] + tokenizer.eos_token
        dataset_data.append({"text": conversation})

    # Create Dataset
    dataset = Dataset.from_pandas(pd.DataFrame(dataset_data))

    def tokenize_function(examples):
        return tokenizer(examples["text"], padding="max_length", truncation=True, max_length=128)

    print("Tokenizing data...")
    tokenized_datasets = dataset.map(tokenize_function, batched=True)

    # Load Model
    print("Loading model...")
    model = AutoModelForCausalLM.from_pretrained(model_name)

    # Training Arguments
    training_args = TrainingArguments(
        output_dir="./results",
        overwrite_output_dir=True,
        num_train_epochs=5,           # Increased epochs to ensure it actually learns
        per_device_train_batch_size=2, # Reduced batch size for stability
        gradient_accumulation_steps=2, # Accumulate gradients to simulate larger batch
        learning_rate=1e-5,           # Lower learning rate to prevent "brain damage"
        save_steps=10_000,
        save_total_limit=2,
        logging_dir='./logs',
        dataloader_num_workers=0,     # Fix for Windows threading error
    )

    # Trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_datasets,
        data_collator=DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False),
    )

    # Train
    print("Starting training... (This may take a while depending on your GPU/CPU)")
    trainer.train()

    # Save the model
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "trained_model")
    print(f"Saving trained model to {output_dir}...")
    model.save_pretrained(output_dir)
    tokenizer.save_pretrained(output_dir)
    print("Training complete! The AI has learned from your conversations.")

if __name__ == "__main__":
    train_model()
