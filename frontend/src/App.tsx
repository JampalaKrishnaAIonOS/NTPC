import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import Header from './components/Header';
import HeroSection from './components/HeroSection';
import AboutSection from './components/AboutSection';
import BackgroundElements from './components/BackgroundElements';
import CoalCostDashboard from './pages/dashbaord';
import OptinaChat from './pages/OptinaChat';

function App() {
  const [currentView, setCurrentView] = useState('home');

  // Handle navigation based on hash changes
  React.useEffect(() => {
    const handleHashChange = () => {
      const hash = window.location.hash;
      if (hash === '#dashboard') {
        setCurrentView('dashboard');
      } else if (hash === '#optina') {
        setCurrentView('optina');
      } else if (hash === '#home' || hash === '' || hash === '#') {
        setCurrentView('home');
      } else {
        setCurrentView('home'); // Default to home for any other hash
      }
    };

    // Set initial view based on current hash
    handleHashChange();

    // Listen for hash changes
    window.addEventListener('hashchange', handleHashChange);

    return () => {
      window.removeEventListener('hashchange', handleHashChange);
    };
  }, []);

  return (
    <div className="min-h-screen bg-ntpc-light coal-texture relative overflow-hidden">
      <BackgroundElements />

      <Header />

      <main className="relative z-10">
        <AnimatePresence mode="wait">
          {currentView === 'dashboard' && (
            <motion.div
              key="dashboard"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -20 }}
              transition={{ duration: 0.3 }}
            >
              <CoalCostDashboard />
            </motion.div>
          )}
          {currentView === 'optina' && (
            <motion.div
              key="optina"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -20 }}
              transition={{ duration: 0.3 }}
            >
              <OptinaChat />
            </motion.div>
          )}
          {currentView === 'home' && (
            <motion.div
              key="home"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.3 }}
            >
              <HeroSection />
              <AboutSection />
            </motion.div>
          )}
        </AnimatePresence>
      </main>

    </div>
  );
}

export default App;
