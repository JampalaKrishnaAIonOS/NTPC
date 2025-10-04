import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import Header from './components/Header';
import HeroSection from './components/HeroSection';
import AboutSection from './components/AboutSection';
import Dashboard from './components/Dashboard';
import OptinaChat from './pages/OptinaChat';
import BackgroundElements from './components/BackgroundElements';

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
        {currentView === 'dashboard' && <Dashboard />}
        {currentView === 'optina' && <OptinaChat />}
        {currentView === 'home' && (
          <>
            <HeroSection />
            <AboutSection />
          </>
        )}
      </main>

    </div>
  );
}

export default App;
