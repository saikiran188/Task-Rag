from processor import ConversationProcessor
import os
from dotenv import load_dotenv

load_dotenv()

def init():
    print("Initializing database...")
    processor = ConversationProcessor(persist_directory="./chroma_db")
    csv_path = "../conversations.csv"
    if os.path.exists(csv_path):
        processor.process_conversations(csv_path)
        print("Data processed and stored in ChromaDB.")
        persona = processor.extract_persona()
        print("Extracted Persona:", persona)
    else:
        print(f"Error: {csv_path} not found.")

if __name__ == "__main__":
    init()
