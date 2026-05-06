# Conversation RAG & Persona Extraction System

This system processes chronological conversation data, detects topic shifts, creates periodic summaries, and extracts a detailed user persona. It includes a modern React chatbot interface for querying the data.

## Features

### 1. Topic Checkpoints
- **Detection:** Uses an LLM to monitor the flow of conversation. When the context deviates significantly from the current topic summary, a checkpoint is created.
- **Summarization:** Each topic segment is summarized independently to maintain context clarity.
- **Storage:** Summaries are stored in ChromaDB for efficient retrieval.

### 2. 100-Message Checkpoints
- Independently of topics, every 100 messages are summarized to provide a chronological high-level overview of the chat history.

### 3. RAG Retrieval
- **Hybrid Retrieval:** The system retrieves both high-level topic summaries and raw message chunks to provide comprehensive answers.
- **LLM Synthesis:** Combines retrieved context to answer complex questions about the user's history.

### 4. Persona Extraction
- Extracts **Habits**, **Personal Facts**, **Personality Traits**, and **Communication Style** from the conversation signals.
- Structured as JSON for easy integration.

## Setup Instructions

### Backend
1. Go to `backend/` directory.
2. Create a `.env` file with your `GEMINI_API_KEY`.
3. Install dependencies: `pip install -r requirements.txt`.
4. Initialize the database: `python init_db.py`. (This processes `conversations.csv`).
5. Run the server: `python main.py`.

### Frontend
1. Go to `frontend/` directory.
2. Install dependencies: `npm install`.
3. Run the app: `npm run dev`.

## How it Works

### Topic Detection Logic
We use a sliding window approach. Every 10 messages, we ask the LLM if the most recent messages represent a topic shift compared to the summary of the previous messages in the current segment. This ensures that we don't treat the whole day as one topic if the user switched from talking about "work" to "hobbies".

### Retrieval Strategy
When a query is made, we perform a vector search against the "topic_summary" metadata and the "raw_chunk" metadata. This allows the model to see the "big picture" (via summaries) and the "specific details" (via raw chunks) simultaneously.

### Persona Building
The persona is built by feeding the aggregated history (or significant segments) into a specialized persona-extraction prompt that looks for specific signals like time of messaging (habits), mentions of names/events (facts), and usage of emojis/slang (style).
