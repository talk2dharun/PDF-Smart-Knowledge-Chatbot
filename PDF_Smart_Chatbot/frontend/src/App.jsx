import React, { useState, useEffect } from 'react';
import axios from 'axios';
import Sidebar from './components/Sidebar';
import ChatArea from './components/ChatArea';

// UUID generator
const generateUUID = () => {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function (c) {
    var r = Math.random() * 16 | 0, v = c == 'x' ? r : (r & 0x3 | 0x8);
    return v.toString(16);
  });
};

const API_URL = 'http://localhost:8000';

function App() {
  const [sessionId, setSessionId] = useState('');
  const [files, setFiles] = useState([]);
  const [messages, setMessages] = useState([]);
  const [isUploading, setIsUploading] = useState(false);
  const [isThinking, setIsThinking] = useState(false);

  useEffect(() => {
    let storedSession = localStorage.getItem('chat_session_id');
    if (!storedSession) {
      storedSession = generateUUID();
      localStorage.setItem('chat_session_id', storedSession);
    }
    setSessionId(storedSession);

    // Initial greeting
    setMessages([{
      role: 'bot',
      text: "Hello! Upload a PDF document to the sidebar to get started. I can answer questions based specifically on your files.",
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }]);
  }, []);

  const handleUpload = async (file) => {
    setIsUploading(true);
    const formData = new FormData();
    formData.append('file', file);
    formData.append('session_id', sessionId);

    try {
      const response = await axios.post(`${API_URL}/upload-pdf`, formData);
      setFiles(prev => [...prev, { name: file.name }]);

      setMessages(prev => [...prev, {
        role: 'bot',
        text: `✅ Processed ${file.name}. ${response.data.message}`,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }]);
    } catch (error) {
      console.error("Upload Error:", error);
      let errorMsg = "Upload failed.";

      if (error.response) {
        if (error.response.status === 429) {
          errorMsg = "API Rate Limit Exceeded (429). Please wait a moment and try again.";
        } else if (error.response.data && error.response.data.detail) {
          errorMsg = error.response.data.detail;
        }
      } else if (error.message) {
        errorMsg = error.message;
      }

      setMessages(prev => [...prev, {
        role: 'bot',
        text: `❌ Error uploading ${file.name}: ${errorMsg}`,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }]);
    } finally {
      setIsUploading(false);
    }
  };

  const handleRemoveFile = (filename) => {
    // Only removing from UI for now as backend doesn't support single file removal from vector store easily
    setFiles(prev => prev.filter(f => f.name !== filename));
  };

  const handleReset = async () => {
    if (!window.confirm("Are you sure you want to clear the chat and all documents?")) return;

    try {
      await axios.post(`${API_URL}/reset-session`, { session_id: sessionId });
      setFiles([]);
      setMessages([{
        role: 'bot',
        text: "Session reset. All documents cleared.",
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }]);
    } catch (error) {
      console.error(error);
    }
  };

  const handleSend = async (text) => {
    const userMessage = {
      role: 'user',
      text: text,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    setMessages(prev => [...prev, userMessage]);
    setIsThinking(true);

    try {
      const response = await axios.post(`${API_URL}/chat`, {
        message: text,
        session_id: sessionId
      });

      const botMessage = {
        role: 'bot',
        text: response.data.response,
        sources: response.data.sources,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      setMessages(prev => [...prev, {
        role: 'bot',
        text: "Sorry, I encountered an error. Please try again or check if the backend is running.",
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }]);
    } finally {
      setIsThinking(false);
    }
  };

  return (
    <div className="app-container" style={{ display: 'flex', width: '100%', height: '100vh', overflow: 'hidden' }}>
      <Sidebar
        files={files}
        isUploading={isUploading}
        onUpload={handleUpload}
        onRemove={handleRemoveFile}
        onReset={handleReset}
      />
      <ChatArea
        messages={messages}
        isThinking={isThinking}
        onSend={handleSend}
      />
    </div>
  );
}

export default App;
