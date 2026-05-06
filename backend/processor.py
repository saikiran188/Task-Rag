import pandas as pd
import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_groq import ChatGroq
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
import json
import time
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()

class ConversationProcessor:
    def __init__(self, persist_directory="./chroma_db"):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        self.llm = ChatGroq(model_name="llama-3.3-70b-versatile", groq_api_key=self.groq_api_key)
        self.embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001", google_api_key=self.api_key)
        self.vectorstore = Chroma(persist_directory=persist_directory, embedding_function=self.embeddings)
        self.all_messages = []
        self.current_topic_messages = []
        self.topic_checkpoints = []
        self.message_count_checkpoints = []

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def detect_topic_change(self, current_summary, new_messages):
        """
        Uses LLM to detect if the new messages change the topic from the current summary.
        """
        if not current_summary:
            return False
            
        time.sleep(0.1) # Groq is fast
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Compare the current topic summary with the new messages. Has the conversation moved to a significantly different topic? Respond with 'YES' or 'NO' and a brief reason."),
            ("human", "Current Topic Summary: {summary}\n\nNew Messages: {messages}")
        ])
        
        response = self.llm.invoke(prompt.format_messages(summary=current_summary, messages=new_messages))
        content = response.content
        if isinstance(content, list):
            content = " ".join([c.get("text", "") if isinstance(c, dict) else str(c) for c in content])
        return "YES" in content.upper()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def generate_summary(self, messages):
        """
        Generates a summary for a list of messages.
        """
        time.sleep(0.1) # Groq is fast
        text = "\n".join(messages)
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Summarize the following conversation segment briefly and accurately."),
            ("human", text)
        ])
        response = self.llm.invoke(prompt.format_messages())
        content = response.content
        if isinstance(content, list):
            content = " ".join([c.get("text", "") if isinstance(c, dict) else str(c) for c in content])
        return content

    def process_conversations(self, csv_path):
        df = pd.read_csv(csv_path)
        # Assuming one column 'conversation' contains the day's messages
        for index, row in df.iterrows():
            day_text = str(row['conversation'])
            # Assuming messages are separated by newlines or a specific format
            messages = day_text.split('\n') 
            
            for msg in messages:
                if not msg.strip(): continue
                
                self.all_messages.append(msg)
                self.current_topic_messages.append(msg)
                
                # Check for topic change every 5-10 messages to keep it efficient
                if len(self.current_topic_messages) >= 10:
                    current_summary = self.generate_summary(self.current_topic_messages[:-5])
                    if self.detect_topic_change(current_summary, self.current_topic_messages[-5:]):
                        # Topic changed!
                        topic_segment = self.current_topic_messages[:-5]
                        summary = self.generate_summary(topic_segment)
                        checkpoint = {
                            "type": "topic",
                            "messages": topic_segment,
                            "summary": summary,
                            "indices": (len(self.all_messages) - len(self.current_topic_messages), len(self.all_messages) - 5)
                        }
                        self.topic_checkpoints.append(checkpoint)
                        # Store in vector DB
                        self.vectorstore.add_texts([summary], metadatas=[{"type": "topic_summary", "start": checkpoint['indices'][0], "end": checkpoint['indices'][1]}])
                        
                        # Reset current topic
                        self.current_topic_messages = self.current_topic_messages[-5:]

                # 100 message checkpoints
                if len(self.all_messages) % 100 == 0:
                    segment = self.all_messages[-100:]
                    summary = self.generate_summary(segment)
                    checkpoint = {
                        "type": "count_100",
                        "summary": summary,
                        "indices": (len(self.all_messages) - 100, len(self.all_messages))
                    }
                    self.message_count_checkpoints.append(checkpoint)
                    self.vectorstore.add_texts([summary], metadatas=[{"type": "count_100_summary", "start": checkpoint['indices'][0], "end": checkpoint['indices'][1]}])

        # Final topic summary
        if self.current_topic_messages:
            summary = self.generate_summary(self.current_topic_messages)
            checkpoint = {
                "type": "topic",
                "messages": self.current_topic_messages,
                "summary": summary,
                "indices": (len(self.all_messages) - len(self.current_topic_messages), len(self.all_messages))
            }
            self.topic_checkpoints.append(checkpoint)
            self.vectorstore.add_texts([summary], metadatas=[{"type": "topic_summary", "start": checkpoint['indices'][0], "end": checkpoint['indices'][1]}])

        # Store raw chunks for retrieval
        chunk_size = 20
        for i in range(0, len(self.all_messages), chunk_size):
            chunk = self.all_messages[i:i+chunk_size]
            chunk_text = "\n".join(chunk)
            self.vectorstore.add_texts([chunk_text], metadatas=[{"type": "raw_chunk", "start": i, "end": min(i+chunk_size, len(self.all_messages))}])

    def extract_persona(self):
        """
        Part 2: Extract User Persona
        """
        all_text = "\n".join(self.all_messages[:500]) # Sample for speed/limits if needed
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Extract the user persona from the following conversation history. Structure the output as JSON with fields: habits, personal_facts, personality_traits, communication_style."),
            ("human", all_text)
        ])
        response = self.llm.invoke(prompt.format_messages())
        content = response.content
        if isinstance(content, list):
            content = " ".join([c.get("text", "") if isinstance(c, dict) else str(c) for c in content])
            
        try:
            # Try to extract JSON from response
            persona_json = content
            if "```json" in persona_json:
                persona_json = persona_json.split("```json")[1].split("```")[0]
            persona_data = json.loads(persona_json)
            # Save to file
            with open("persona.json", "w") as f:
                json.dump(persona_data, f)
            return persona_data
        except:
            return {"error": "Failed to parse persona JSON", "raw": content}

if __name__ == "__main__":
    # Example usage
    # processor = ConversationProcessor()
    # processor.process_conversations("conversations.csv")
    # print(processor.extract_persona())
    pass
