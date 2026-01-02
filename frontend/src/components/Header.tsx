import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { BarChart3 } from 'lucide-react';

const Header: React.FC = () => {
  const [activeHash, setActiveHash] = useState<string>(typeof window !== 'undefined' ? window.location.hash || '#home' : '#home');

  useEffect(() => {
    const onHash = () => setActiveHash(window.location.hash || '#home');
    window.addEventListener('hashchange', onHash);
    return () => window.removeEventListener('hashchange', onHash);
  }, []);

  return (
    <motion.header 
      initial={{ y: -100, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.8, ease: "easeOut" }}
      className="relative z-20 bg-white/90 backdrop-blur-md border-b border-gray-200"
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo Section */}
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-3">
              <img src={process.env.PUBLIC_URL + '/logos/ntpc.png'} alt="NTPC" className="h-10 w-auto object-contain" />
              <div>
                <h1 className="text-xl font-bold text-ntpc-dark font-display">NTPC</h1>
                <p className="text-xs text-ntpc-gray">India's Largest Power Utility</p>
              </div>
            </div>
            
            <div className="hidden md:block w-px h-8 bg-gray-300" />
            
            {/* AIonOS Logo */}
            <div className="flex items-center space-x-2">
              <img src={process.env.PUBLIC_URL + '/logos/AIONOS_logo (1).png'} alt="AIonOS" className="h-8 w-auto object-contain" />
            </div>
          </div>

          {/* Navigation */}
          <nav className="hidden md:flex items-center space-x-8">
            <button
              onClick={() => { window.location.hash = '#home'; }}
              className="text-ntpc-dark hover:text-ntpc-orange transition-colors font-medium px-4 py-2 rounded-lg hover:bg-ntpc-orange/10"
            >
              Home
            </button>
            <button
              onClick={() => { window.location.hash = '#dashboard'; }}
              className="text-ntpc-dark hover:text-ntpc-orange transition-colors font-medium px-4 py-2 rounded-lg hover:bg-ntpc-orange/10"
            >
              Dashboard
            </button>
            {/* GenBI button: neutral by default, orange when active */}
            <button
              onClick={() => { window.location.hash = '#optina'; setActiveHash('#optina'); }}
              className={`transition-colors font-semibold px-4 py-2 rounded-lg shadow-sm ${
                (activeHash === '#optina' || activeHash === '#genbi') ? 'text-white bg-ntpc-orange' : 'text-ntpc-dark hover:text-ntpc-orange hover:bg-ntpc-orange/10'
              }`}
            >
              GenBI
            </button>
          </nav>

          {/* Status Indicator */}
          <div className="flex items-center space-x-3">
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
              <span className="text-sm text-ntpc-gray">AI Active</span>
            </div>
            <div className="hidden sm:flex items-center space-x-2 px-3 py-1 bg-ntpc-orange/10 rounded-full">
              <BarChart3 className="w-4 h-4 text-ntpc-orange" />
            </div>
          </div>
        </div>
      </div>
    </motion.header>
  );
};

export default Header;
