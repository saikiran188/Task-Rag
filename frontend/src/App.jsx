import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { Send, User, Bot, Sparkles, Activity, MessageSquare, Brain } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import ReactMarkdown from 'react-markdown';

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000';

function App() {
  const [messages, setMessages] = useState([
    { text: "Hello! I'm your Conversation Analyst. Ask me anything about the user's history or persona.", sender: 'bot' }
  ]);
  const [input, setInput] = useState('');
  const [persona, setPersona] = useState(null);
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    fetchPersona();
  }, []);

  const fetchPersona = async () => {
    try {
      const res = await axios.get(`${API_BASE}/persona`);
      setPersona(res.data);
    } catch (err) {
      console.error("Error fetching persona:", err);
    }
  };

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMsg = { text: input, sender: 'user' };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const res = await axios.post(`${API_BASE}/query`, { query: input });
      setMessages(prev => [...prev, { text: res.data.answer, sender: 'bot' }]);
    } catch (err) {
      setMessages(prev => [...prev, { text: "Sorry, I encountered an error. Is the backend running?", sender: 'bot' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-container">
      <motion.aside 
        initial={{ x: -20, opacity: 0 }}
        animate={{ x: 0, opacity: 1 }}
        className="sidebar glass"
      >
        <div className="flex items-center gap-2 mb-8">
          <Brain className="text-primary" />
          <h1 className="m-0">Persona Insights</h1>
        </div>

        <div className="persona-section">
          {persona ? (
            <>
              <div className="persona-card">
                <div className="persona-label">Habits</div>
                <div>
                  {Array.isArray(persona.habits) 
                    ? persona.habits.join(', ') 
                    : typeof persona.habits === 'object' 
                      ? Object.values(persona.habits).join(', ') 
                      : persona.habits || 'Processing...'}
                </div>
              </div>
              <div className="persona-card">
                <div className="persona-label">Personal Facts</div>
                <div>
                  {Array.isArray(persona.personal_facts) 
                    ? persona.personal_facts.join(', ') 
                    : typeof persona.personal_facts === 'object' 
                      ? Object.values(persona.personal_facts).join(', ') 
                      : persona.personal_facts || 'Processing...'}
                </div>
              </div>
              <div className="persona-card">
                <div className="persona-label">Personality</div>
                <div>
                  {Array.isArray(persona.personality_traits) 
                    ? persona.personality_traits.join(', ') 
                    : typeof persona.personality_traits === 'object' 
                      ? Object.values(persona.personality_traits).join(', ') 
                      : persona.personality_traits || 'Processing...'}
                </div>
              </div>
              <div className="persona-card">
                <div className="persona-label">Comms Style</div>
                <div>
                  {typeof persona.communication_style === 'object' 
                    ? Object.values(persona.communication_style).join(', ') 
                    : persona.communication_style || 'Processing...'}
                </div>
              </div>
            </>
          ) : (
            <div className="text-muted italic">Analyzing conversation data...</div>
          )}
        </div>

        <div className="mt-auto p-4 bg-primary/10 rounded-xl border border-primary/20">
          <div className="flex items-center gap-2 text-primary font-medium text-sm">
            <Activity size={16} />
            <span>RAG System Active</span>
          </div>
        </div>
      </motion.aside>

      <motion.main 
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        className="main-chat glass"
      >
        <header className="flex justify-between items-center mb-4 border-b border-white/5 pb-4">
          <div className="flex items-center gap-2">
            <MessageSquare className="text-secondary" />
            <span className="font-semibold">Conversation Chatbot</span>
          </div>
          <div className="flex items-center gap-2 text-xs text-muted">
            <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></span>
            Online
          </div>
        </header>

        <div className="messages-area">
          <AnimatePresence>
            {messages.map((msg, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, scale: 0.95, y: 10 }}
                animate={{ opacity: 1, scale: 1, y: 0 }}
                className={`message ${msg.sender}`}
              >
                <div className="flex items-start gap-3">
                  {msg.sender === 'bot' ? <Sparkles size={18} className="mt-1 shrink-0" /> : <User size={18} className="mt-1 shrink-0" />}
                  <div className="markdown-content">
                    {msg.sender === 'bot' ? (
                      <ReactMarkdown>{msg.text}</ReactMarkdown>
                    ) : (
                      <div>{msg.text}</div>
                    )}
                  </div>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
          {loading && (
            <motion.div 
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="message bot italic text-muted"
            >
              Typing...
            </motion.div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form onSubmit={handleSend} className="input-area">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about the user, their habits, or specific events..."
          />
          <button type="submit">
            <Send size={18} />
            <span>Send</span>
          </button>
        </form>
      </motion.main>
    </div>
  );
}

export default App;
