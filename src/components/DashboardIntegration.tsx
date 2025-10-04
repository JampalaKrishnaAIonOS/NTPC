import React, { useState } from 'react';
import DashboardEmbed from './DashboardEmbed';
import './DashboardIntegration.css';

const DashboardIntegration: React.FC = () => {
  const [showDashboard, setShowDashboard] = useState(false);

  const handleDashboardClick = () => {
    setShowDashboard(true);
  };

  const handleCloseDashboard = () => {
    setShowDashboard(false);
  };

  return (
    <div className="dashboard-integration">
      {!showDashboard ? (
        <div className="dashboard-trigger">
          <button 
            onClick={handleDashboardClick}
            className="dashboard-btn"
          >
            📊 Open April Coal Cost Analysis
          </button>
          <p className="dashboard-description">
            Click to launch the interactive April 2025 coal cost analysis dashboard
          </p>
        </div>
      ) : (
        <DashboardEmbed onClose={handleCloseDashboard} />
      )}
    </div>
  );
};

export default DashboardIntegration;
