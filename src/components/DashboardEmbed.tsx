import React, { useState, useEffect } from 'react';
import './DashboardEmbed.css';

interface DashboardEmbedProps {
  onClose?: () => void;
}

const DashboardEmbed: React.FC<DashboardEmbedProps> = ({ onClose }) => {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [dashboardUrl, setDashboardUrl] = useState<string | null>(null);
  const [isLaunched, setIsLaunched] = useState(false);

  const launchDashboard = async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetch('http://localhost:8000/launch-dashboard', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      const data = await response.json();
      
      if (data.success) {
        setDashboardUrl(data.embedded_url || data.url);
        setIsLaunched(true);
      } else {
        setError(data.error || 'Failed to launch dashboard');
      }
    } catch (err) {
      setError('Failed to connect to server. Make sure the backend is running.');
    } finally {
      setIsLoading(false);
    }
  };

  // Auto-launch dashboard when component mounts
  useEffect(() => {
    launchDashboard();
  }, []);

  if (error) {
    return (
      <div className="dashboard-embed">
        <div className="dashboard-header">
          <h2>📊 April Coal Cost Analysis</h2>
          {onClose && (
            <button onClick={onClose} className="close-btn">×</button>
          )}
        </div>
        <div className="error-message">
          <h3>❌ Error Loading Dashboard</h3>
          <p>{error}</p>
          <button onClick={launchDashboard} className="retry-btn">
            🔄 Try Again
          </button>
        </div>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="dashboard-embed">
        <div className="dashboard-header">
          <h2>📊 April Coal Cost Analysis</h2>
          {onClose && (
            <button onClick={onClose} className="close-btn">×</button>
          )}
        </div>
        <div className="loading-container">
          <div className="loading-spinner"></div>
          <p>🚀 Launching April Coal Cost Analysis...</p>
          <p className="loading-subtitle">This may take a few seconds</p>
        </div>
      </div>
    );
  }

  if (dashboardUrl) {
    return (
      <div className="dashboard-embed">
        <div className="dashboard-header">
          <h2>📊 April Coal Cost Analysis</h2>
          {onClose && (
            <button onClick={onClose} className="close-btn">×</button>
          )}
        </div>
        <div className="dashboard-content">
          <div className="success-message">
            ✅ Dashboard loaded successfully!
          </div>
          <iframe
            src={dashboardUrl}
            width="100%"
            height="800px"
            frameBorder="0"
            title="April Coal Cost Analysis Dashboard"
            className="dashboard-iframe"
          />
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard-embed">
      <div className="dashboard-header">
        <h2>📊 April Coal Cost Analysis</h2>
        {onClose && (
          <button onClick={onClose} className="close-btn">×</button>
        )}
      </div>
      <div className="dashboard-content">
        <button onClick={launchDashboard} className="launch-btn">
          🚀 Launch Dashboard
        </button>
      </div>
    </div>
  );
};

export default DashboardEmbed;
