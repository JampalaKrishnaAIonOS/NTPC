import React from 'react';
import { motion } from 'framer-motion';

const HeroSection: React.FC = () => {
  // Use mandatory images for hero rotation
  const images = [
    '/hero/hero-1.jpg',
    'https://encrypted-tbn3.gstatic.com/licensed-image?q=tbn:ANd9GcTjO1x6Cu2ZM3LDww6quD9VVdEq1lZQzJ2rXckmlyiTUOOyZo3TvNnQvAhFaK8SxB165XgwvaU6gCKa1IUcw-4tMgTMnq4wWzE1ssmk6vKzQyMYjNw',
  ];
  const [index, setIndex] = React.useState(0);
  React.useEffect(() => {
    const id = setInterval(() => setIndex((i) => (i + 1) % images.length), 6000);
    return () => clearInterval(id);
  }, []);

  return (
    <section className="relative h-[70vh] md:h-[85vh] w-full overflow-hidden">
      <div 
        className="absolute inset-0 bg-center bg-cover"
        style={{ backgroundImage: `url(${images[index]})` }}
      />
      <div className="absolute inset-0 hero-overlay" />

      <div className="relative z-10 h-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex items-end pb-12">
        <motion.div
          initial={{ y: 40, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ duration: 0.8 }}
          className="text-white"
        >
          <h1 className="text-4xl md:text-6xl font-extrabold tracking-tight mb-4 font-display">
            Empowering India’s Future with Sustainable Energy
          </h1>
          <p className="text-lg md:text-2xl max-w-3xl opacity-90">
            NTPC leads with coal and thermal excellence while driving sustainability and innovation.
          </p>
        </motion.div>
      </div>
      {/* Info cards with mandatory images */}
      <div className="bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="ntpc-card overflow-hidden">
            <div className="h-40 bg-cover bg-center" style={{backgroundImage: `url('https://encrypted-tbn1.gstatic.com/licensed-image?q=tbn:ANd9GcRtmJ4FAcsvcPwoSj6tlRRYXGf4QtDz1g5HIkDp6SHRnaqS0ke47B1WHj8SmJZPf2fE76G41261QkjcS7uE3ML-SyLl9G9N0mZcVNNLo-XyBQNBgwI')`}} />
            <div className="p-6">
              <h3 className="text-xl font-semibold mb-2">Coal Operations</h3>
              <p className="text-ntpc-gray">End-to-end visibility across coal sourcing, transport, and consumption.</p>
            </div>
          </div>
          <div className="ntpc-card overflow-hidden">
            <div className="h-40 bg-cover bg-center" style={{backgroundImage: `url('https://encrypted-tbn1.gstatic.com/licensed-image?q=tbn:ANd9GcTB6uGMvSs_3EfkOzES3SMFhMCjiZ6T77rxHNayOqBR7CAXMOPCrjRjwz22DAocgcSFAAu2tGLbwnPQFCx7I9PZqV8E6GR7ea0j2MWj2PwiSog7Qvw')`}} />
            <div className="p-6">
              <h3 className="text-xl font-semibold mb-2">Thermal Power</h3>
              <p className="text-ntpc-gray">KPIs and insights for plant performance and reliability.</p>
            </div>
          </div>
          <div className="ntpc-card overflow-hidden">
            <div className="h-40 bg-cover bg-center" style={{backgroundImage: `url('https://encrypted-tbn3.gstatic.com/licensed-image?q=tbn:ANd9GcTjO1x6Cu2ZM3LDww6quD9VVdEq1lZQzJ2rXckmlyiTUOOyZo3TvNnQvAhFaK8SxB165XgwvaU6gCKa1IUcw-4tMgTMnq4wWzE1ssmk6vKzQyMYjNw')`}} />
            <div className="p-6">
              <h3 className="text-xl font-semibold mb-2">Sustainability & Innovation</h3>
              <p className="text-ntpc-gray">Renewables, emissions reduction, and cutting-edge digitization.</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};

export default HeroSection;
