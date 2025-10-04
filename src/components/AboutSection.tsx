import React from 'react';
import { motion } from 'framer-motion';
import { CheckCircle, Sparkles, Shield, Bot, BarChart3, Upload } from 'lucide-react';

const AboutSection: React.FC = () => {
  return (
    <section id="about" className="py-16 bg-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-10 items-center">
          {/* Text Content */}
          <motion.div
            initial={{ y: 30, opacity: 0 }}
            whileInView={{ y: 0, opacity: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
          >
            <span className="ntpc-badge mb-3">Project Overview</span>
            <h2 className="text-3xl md:text-4xl font-bold text-ntpc-dark mb-4">NTPC Assistant — Your AI copilot for power operations</h2>
            <p className="text-ntpc-gray leading-relaxed mb-6">
              The NTPC Assistant combines domain knowledge with AI to accelerate decisions across coal operations, thermal power, and sustainability. Ask questions in natural language, upload plant data, and receive actionable insights instantly.
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-6">
              <div className="p-4 rounded-lg bg-ntpc-blue/5 border border-ntpc-blue/10">
                <div className="flex items-center space-x-2 mb-2"><Bot className="w-5 h-5 text-ntpc-blue"/><h4 className="font-semibold text-ntpc-dark">Conversational Analytics</h4></div>
                <p className="text-sm text-ntpc-gray">Turn questions into SQL and visual insights automatically.</p>
              </div>
              <div className="p-4 rounded-lg bg-ntpc-orange/5 border border-ntpc-orange/10">
                <div className="flex items-center space-x-2 mb-2"><Upload className="w-5 h-5 text-ntpc-orange"/><h4 className="font-semibold text-ntpc-dark">Simple Data Uploads</h4></div>
                <p className="text-sm text-ntpc-gray">Drop in CSV/Excel to get plant-wise KPIs and trends.</p>
              </div>
              <div className="p-4 rounded-lg bg-green-50 border border-green-100">
                <div className="flex items-center space-x-2 mb-2"><Shield className="w-5 h-5 text-green-600"/><h4 className="font-semibold text-ntpc-dark">Secure by Design</h4></div>
                <p className="text-sm text-ntpc-gray">Your files are processed securely with access controls.</p>
              </div>
              <div className="p-4 rounded-lg bg-yellow-50 border border-yellow-100">
                <div className="flex items-center space-x-2 mb-2"><BarChart3 className="w-5 h-5 text-ntpc-orange"/><h4 className="font-semibold text-ntpc-dark">Operational KPIs</h4></div>
                <p className="text-sm text-ntpc-gray">Coal consumption, efficiency, outages, emissions dashboards.</p>
              </div>
            </div>
            <ul className="space-y-2">
              {["Ask natural language questions","Automated analysis & explanations","Shareable reports & visuals"].map((item) => (
                <li key={item} className="flex items-center space-x-2 text-ntpc-dark"><CheckCircle className="w-4 h-4 text-green-600"/><span className="text-sm md:text-base">{item}</span></li>
              ))}
            </ul>
          </motion.div>

          {/* Imagery */}
          <motion.div
            initial={{ y: 30, opacity: 0 }}
            whileInView={{ y: 0, opacity: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7, delay: 0.1 }}
            className="grid grid-cols-2 gap-4"
          >
            <div className="rounded-xl overflow-hidden shadow-md h-48 sm:h-60 bg-center bg-cover" style={{backgroundImage: `url('https://ntpc.co.in/sites/default/files/inline-images/Dulanga-CM.jpg')`}} />
            <div className="rounded-xl overflow-hidden shadow-md h-48 sm:h-60 bg-center bg-cover" style={{backgroundImage: `url('https://www.oecd.org/adobe/dynamicmedia/deliver/dm-aid--1eafd551-b2b7-4826-bedb-7254f76dc7b2/shutterstock-2261069627.jpg?quality=80&preferwebp=true')`}} />
            <div className="col-span-2 rounded-xl overflow-hidden shadow-lg h-48 sm:h-64 bg-center bg-cover" style={{backgroundImage: `url('https://encrypted-tbn1.gstatic.com/licensed-image?q=tbn:ANd9GcTB6uGMvSs_3EfkOzES3SMFhMCjiZ6T77rxHNayOqBR7CAXMOPCrjRjwz22DAocgcSFAAu2tGLbwnPQFCx7I9PZqV8E6GR7ea0j2MWj2PwiSog7Qvw')`}} />
          </motion.div>
        </div>
      </div>
    </section>
  );
};

export default AboutSection;


