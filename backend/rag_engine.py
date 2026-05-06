import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_groq import ChatGroq
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

class RAGEngine:
    def __init__(self, persist_directory="./chroma_db"):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        self.llm = ChatGroq(model_name="llama-3.3-70b-versatile", groq_api_key=self.groq_api_key)
        self.embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001", google_api_key=self.api_key)
        self.vectorstore = Chroma(persist_directory=persist_directory, embedding_function=self.embeddings)

    def query(self, user_query):
        # 1. Retrieve relevant topic summaries
        summaries = self.vectorstore.similarity_search(user_query, k=3, filter={"type": "topic_summary"})
        summary_context = "\n".join([d.page_content for d in summaries])

        # 2. Retrieve relevant raw message chunks
        chunks = self.vectorstore.similarity_search(user_query, k=5, filter={"type": "raw_chunk"})
        chunk_context = "\n".join([d.page_content for d in chunks])

        # 3. Combine both to generate answer
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an AI assistant analyzing a user's conversation history. Use the provided topic summaries and message chunks to answer the user's question accurately. If the information is not present, say you don't know."),
            ("human", "Context (Summaries):\n{summaries}\n\nContext (Raw Chunks):\n{chunks}\n\nQuestion: {query}")
        ])
        
        response = self.llm.invoke(prompt.format_messages(summaries=summary_context, chunks=chunk_context, query=user_query))
        content = response.content
        if isinstance(content, list):
            content = " ".join([c.get("text", "") if isinstance(c, dict) else str(c) for c in content])
        return content
