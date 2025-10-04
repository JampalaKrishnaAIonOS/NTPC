import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

const Dashboard: React.FC = () => {
  const [isLoading, setIsLoading] = useState(true);
  const [hasError, setHasError] = useState(false);
  const [isLaunching, setIsLaunching] = useState(false);
  const [launchMessage, setLaunchMessage] = useState('Initializing dashboard...');

  const checkStreamlitStatus = async () => {
    try {
      // Try to fetch from Streamlit directly
      const response = await fetch('http://localhost:8501', { 
        method: 'HEAD',
        mode: 'no-cors'
      });
      // If we get here without an error, Streamlit is running
      setIsLoading(false);
      setHasError(false);
      setIsLaunching(false);
      return true;
    } catch (error) {
      // Streamlit is not running
      return false;
    }
  };

  const launchStreamlitApp = async () => {
    setIsLaunching(true);
    setLaunchMessage('Launching Streamlit dashboard...');
    
    try {
      const response = await fetch('http://localhost:8000/launch-dashboard', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      const data = await response.json();
      
      if (data.success) {
        setLaunchMessage('Dashboard launched successfully! Loading...');
        // Wait a bit longer for Streamlit to fully start
        setTimeout(async () => {
          const isRunning = await checkStreamlitStatus();
          if (isRunning) {
            setIsLaunching(false);
            setIsLoading(false);
          } else {
            setHasError(true);
            setIsLaunching(false);
            setIsLoading(false);
          }
        }, 5000);
      } else {
        setHasError(true);
        setIsLaunching(false);
        setIsLoading(false);
      }
    } catch (error) {
      console.error('Failed to launch dashboard:', error);
      setHasError(true);
      setIsLaunching(false);
      setIsLoading(false);
    }
  };

  useEffect(() => {
    const initializeDashboard = async () => {
      setLaunchMessage('Checking dashboard status...');
      
      // First check if Streamlit is already running
      const isRunning = await checkStreamlitStatus();
      
      if (!isRunning) {
        // If not running, try to launch it
        setLaunchMessage('Streamlit not running, attempting to launch...');
        await launchStreamlitApp();
      }
    };

    initializeDashboard();
  }, []);

  const handleIframeLoad = () => {
    console.log('Iframe loaded successfully');
    setIsLoading(false);
    setHasError(false);
    setIsLaunching(false);
  };

  const handleIframeError = () => {
    console.log('Iframe failed to load');
    setIsLoading(false);
    setHasError(true);
    setIsLaunching(false);
  };

  const retryLaunch = () => {
    setIsLoading(true);
    setHasError(false);
    setIsLaunching(false);
    setLaunchMessage('Retrying dashboard launch...');
    
    // Try to launch again
    setTimeout(() => {
      launchStreamlitApp();
    }, 1000);
  };

  const openInNewTab = () => {
    window.open('http://localhost:8501', '_blank');
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="min-h-screen bg-gray-50"
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="bg-white rounded-lg shadow-lg overflow-hidden">
          <div className="bg-ntpc-orange px-6 py-4">
            <div className="flex justify-between items-center">
              <div>
                <h1 className="text-2xl font-bold text-white">April Coal Cost Analysis Dashboard</h1>
                <p className="text-orange-100 mt-1">Interactive coal cost analysis powered by Streamlit</p>
              </div>
              <div className="flex space-x-3">
                <button 
                  onClick={() => window.location.href = '#home'}
                  className="bg-white text-ntpc-orange px-4 py-2 rounded-lg font-medium hover:bg-orange-50 transition-colors"
                >
                  ← Home
                </button>
                <button 
                  onClick={openInNewTab}
                  className="bg-white text-ntpc-orange px-4 py-2 rounded-lg font-medium hover:bg-orange-50 transition-colors"
                >
                  Open in New Tab
                </button>
              </div>
            </div>
          </div>
          
          <div className="relative" style={{ height: '80vh' }}>
            {(isLoading || isLaunching) && (
              <div className="absolute inset-0 flex items-center justify-center bg-gray-100">
                <div className="text-center">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-ntpc-orange mx-auto"></div>
                  <p className="mt-4 text-gray-600">{launchMessage}</p>
                  {isLaunching && (
                    <p className="text-sm text-gray-500 mt-2">
                      This may take a few seconds...
                    </p>
                  )}
                </div>
              </div>
            )}

            {hasError && (
              <div className="absolute inset-0 flex items-center justify-center bg-red-50">
                <div className="text-center">
                  <div className="text-red-500 text-6xl mb-4">⚠️</div>
                  <h3 className="text-xl font-semibold text-red-800 mb-2">Dashboard Launch Failed</h3>
                  <p className="text-red-600 mb-4">
                    Unable to launch or connect to the Streamlit dashboard.
                  </p>
                  <div className="bg-red-100 border border-red-300 rounded-lg p-4 text-left max-w-md mb-4">
                    <p className="text-sm text-red-800 font-medium mb-2">Possible solutions:</p>
                    <ol className="text-sm text-red-700 list-decimal list-inside space-y-1">
                      <li>Make sure your backend server is running on port 8000</li>
                      <li>Check if try.py file exists in the project directory</li>
                      <li>Ensure dadri.xlsx file is available</li>
                      <li>Try clicking the retry button below</li>
                      <li>Or manually run: <code className="bg-red-200 px-1 rounded">streamlit run try.py --server.port 8501</code></li>
                    </ol>
                  </div>
                  <div className="flex space-x-3 justify-center">
                    <button 
                      onClick={retryLaunch}
                      className="bg-red-600 text-white px-6 py-2 rounded-lg hover:bg-red-700 transition-colors"
                    >
                      🔄 Retry Launch
                    </button>
                    <button 
                      onClick={openInNewTab}
                      className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 transition-colors"
                    >
                      🌐 Open Directly
                    </button>
                  </div>
                </div>
              </div>
            )}

            <iframe
              src="http://localhost:8501"
              title="Data Analysis Dashboard"
              className="w-full h-full border-0"
              onLoad={handleIframeLoad}
              onError={handleIframeError}
              style={{ display: (isLoading || isLaunching) ? 'none' : 'block' }}
              sandbox="allow-same-origin allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox"
              allow="fullscreen"
            />
          </div>
        </div>
      </div>
    </motion.div>
  );
};

export default Dashboard;