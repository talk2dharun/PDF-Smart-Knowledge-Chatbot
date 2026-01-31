import React from 'react';
import { UploadCloud, FileText, Trash2, RefreshCw, Zap } from 'lucide-react';
import './Sidebar.css';

const Sidebar = ({ files, isUploading, onUpload, onRemove, onReset }) => {
  const handleFile = (e) => {
    if (e.target.files.length > 0) {
      onUpload(e.target.files[0]);
      e.target.value = null; // Reset input
    }
  };

  return (
    <aside className="sidebar glass-sidebar">
      <div className="sidebar-header">
        <div className="logo-container">
          <div className="logo-icon">
            <Zap size={20} fill="currentColor" />
          </div>
          <h1>KnowledgeBase</h1>
        </div>
        <button onClick={onReset} className="reset-btn" title="Reset Session">
          <RefreshCw size={18} />
        </button>
      </div>

      <div className="upload-section">
        <label className={`upload-box ${isUploading ? 'uploading' : ''}`}>
          <input 
            type="file" 
            accept=".pdf" 
            onChange={handleFile} 
            disabled={isUploading}
            hidden 
          />
          <div className="upload-content">
            <UploadCloud size={32} className="upload-icon" />
            <span className="upload-label">{isUploading ? 'Processing...' : 'Upload PDF'}</span>
            <small className="upload-hint">Supported: PDF (Max 20MB)</small>
          </div>
          {isUploading && <div className="upload-progress-bar"></div>}
        </label>
      </div>

      <div className="files-section">
        <h3 className="section-title">Documents ({files.length})</h3>
        <div className="files-list">
          {files.length === 0 && (
            <div className="empty-state">
              <small>No documents uploaded yet.</small>
            </div>
          )}
          {files.map((file, index) => (
            <div key={index} className="file-item glass-panel">
              <div className="file-info">
                <FileText size={16} className="file-icon" />
                <span className="filename" title={file.name}>{file.name}</span>
              </div>
              <button 
                className="remove-btn"
                onClick={() => onRemove(file.name)}
                title="Remove File"
              >
                <Trash2 size={14} />
              </button>
            </div>
          ))}
        </div>
      </div>
      
      <div className="sidebar-footer">
        <small>© 2026 AI Systems</small>
      </div>
    </aside>
  );
};

export default Sidebar;
