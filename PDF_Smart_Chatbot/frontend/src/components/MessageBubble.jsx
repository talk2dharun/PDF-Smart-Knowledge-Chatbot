import React from 'react';
import { Bot, User } from 'lucide-react';
// Styles are imported in ChatArea or can be imported here if using modules, 
// but we used global classes in ChatArea.css for simplicity.
// Ensure ChatArea is parent or importing the CSS.

const MessageBubble = ({ message }) => {
    const isUser = message.role === 'user';

    return (
        <div className={`message-row ${isUser ? 'user-row' : 'bot-row'}`}>
            {!isUser && (
                <div className="avatar bot-avatar">
                    <Bot size={20} />
                </div>
            )}

            <div className={`message-bubble glass-panel ${isUser ? 'user-bubble' : 'bot-bubble'}`}>
                <div className="message-content" style={{ whiteSpace: 'pre-wrap' }}>
                    {message.text}
                </div>

                {message.sources && message.sources.length > 0 && (
                    <div className="message-sources">
                        <small>Sources:</small>
                        <ul>
                            {message.sources.map((src, idx) => (
                                <li key={idx}>{src}</li>
                            ))}
                        </ul>
                    </div>
                )}

                <span className="message-timestamp">
                    {message.timestamp || new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </span>
            </div>

            {isUser && (
                <div className="avatar user-avatar">
                    <User size={20} />
                </div>
            )}
        </div>
    );
};

export default MessageBubble;
