import React, { useRef, useEffect, useState } from 'react';
import { Send, Bot, Sparkles } from 'lucide-react';
import MessageBubble from './MessageBubble';
import './ChatArea.css';

const ChatArea = ({ messages, isThinking, onSend }) => {
    const [input, setInput] = useState('');
    const messagesEndRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages, isThinking]);

    const handleSend = (e) => {
        e.preventDefault();
        if (input.trim() && !isThinking) {
            onSend(input);
            setInput('');
        }
    };

    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend(e);
        }
    };

    return (
        <div className="chat-area">
            <div className="messages-container">
                {messages.length === 0 ? (
                    <div className="empty-chat-state">
                        <div className="empty-icon-container glass-panel">
                            <Sparkles size={48} className="empty-icon" />
                        </div>
                        <h2>Welcome to KnowledgeBase</h2>
                        <p>Upload your PDFs and start a conversation. I'm ready to answer your questions.</p>
                    </div>
                ) : (
                    messages.map((msg, idx) => (
                        <MessageBubble key={idx} message={msg} />
                    ))
                )}

                {isThinking && (
                    <div className="message-row bot-row">
                        <div className="avatar bot-avatar">
                            <Bot size={20} />
                        </div>
                        <div className="message-bubble bot-bubble glass-panel">
                            <div className="typing-indicator">
                                <span className="dot"></span>
                                <span className="dot"></span>
                                <span className="dot"></span>
                            </div>
                        </div>
                    </div>
                )}
                <div ref={messagesEndRef} />
            </div>

            <div className="input-area-wrapper">
                <div className="input-area glass-panel">
                    <form onSubmit={handleSend} className="input-form">
                        <input
                            type="text"
                            placeholder="Ask a question about your documents..."
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            onKeyDown={handleKeyDown}
                            disabled={isThinking}
                            autoFocus
                        />
                        <button type="submit" disabled={!input.trim() || isThinking} className="send-btn">
                            <Send size={20} />
                        </button>
                    </form>
                </div>
            </div>
        </div>
    );
};

export default ChatArea;
