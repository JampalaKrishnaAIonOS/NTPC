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
            <h2 className="text-3xl md:text-4xl font-bold text-ntpc-dark mb-4">NTPC Assistant — AI Copilot for Coal Optimization & Power Operations</h2>
            <p className="text-ntpc-gray leading-relaxed mb-6">
              The NTPC Assistant combines coal operations data, cost analytics, and AI to accelerate
              decision-making across coal procurement, logistics, thermal power operations, and
              sustainability. Ask questions in natural language, upload plant data, and instantly
              receive actionable insights.
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-6">
              <div className="p-4 rounded-lg bg-ntpc-blue/5 border border-ntpc-blue/10">
                <div className="flex items-center space-x-2 mb-2"><Bot className="w-5 h-5 text-ntpc-blue"/><h4 className="font-semibold text-ntpc-dark">Conversational Analytics</h4></div>
                <p className="text-sm text-gray-600">Ask questions in natural language and get SQL-backed dashboards instantly.</p>
              </div>
              <div className="p-4 rounded-lg bg-ntpc-orange/5 border border-ntpc-orange/10">
                <div className="flex items-center space-x-2 mb-2"><Upload className="w-5 h-5 text-ntpc-orange"/><h4 className="font-semibold text-ntpc-dark">Simple Data Uploads</h4></div>
                <p className="text-sm text-gray-600">Upload Excel/CSV files to generate plant-wise KPIs, trends, and benchmarks.</p>
              </div>
              <div className="p-4 rounded-lg bg-green-50 border border-green-100">
                <div className="flex items-center space-x-2 mb-2"><Shield className="w-5 h-5 text-green-600"/><h4 className="font-semibold text-ntpc-dark">Secure by Design</h4></div>
                <p className="text-sm text-gray-600">Role-based access, audit trails, and secure data processing.</p>
              </div>
              <div className="p-4 rounded-lg bg-yellow-50 border border-yellow-100">
                <div className="flex items-center space-x-2 mb-2"><BarChart3 className="w-5 h-5 text-ntpc-orange"/><h4 className="font-semibold text-ntpc-dark">Operational KPIs</h4></div>
                <p className="text-sm text-gray-600">Coal consumption, landed cost, outages, efficiency, and emissions.</p>
              </div>
            </div>
            <ul className="space-y-2">
              {["Ask natural language questions","Automated analysis & explanations","Shareable reports & visuals"].map((item) => (
                <li key={item} className="flex items-center space-x-2 text-ntpc-dark"><CheckCircle className="w-4 h-4 text-green-600"/><span className="text-sm md:text-base">{item}</span></li>
              ))}
            </ul>
          </motion.div>

          {/* Right Side – Dashboard Preview Panels */}
          <motion.div
            initial={{ opacity: 0, x: 40 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="grid grid-cols-1 sm:grid-cols-2 gap-4"
          >
            {/* KPI Card */}
            <motion.div
              whileHover={{ y: -4 }}
              className="rounded-xl bg-gradient-to-br from-blue-50 to-blue-100 p-5 shadow-sm"
            >
              <p className="text-sm text-gray-500">Avg Landed Cost / MT</p>
              <p className="text-2xl font-bold text-blue-900">₹ 2,480</p>
              <p className="text-xs text-green-600 mt-1">↓ 6.2% vs benchmark</p>
            </motion.div>

            {/* KPI Card */}
            <motion.div
              whileHover={{ y: -4 }}
              className="rounded-xl bg-gradient-to-br from-green-50 to-green-100 p-5 shadow-sm"
            >
              <p className="text-sm text-gray-500">Total Coal Volume</p>
              <p className="text-2xl font-bold text-green-900">1.24 M MT</p>
              <p className="text-xs text-gray-600 mt-1">April 2025</p>
            </motion.div>

            {/* Wide Insight Panel */}
            <motion.div
              whileHover={{ y: -4 }}
              className="sm:col-span-2 rounded-xl bg-gradient-to-br from-slate-50 to-slate-100 p-6 shadow-sm"
            >
              <p className="text-sm text-gray-500 mb-1">AI Insight</p>
              <p className="text-base font-semibold text-gray-800">
                ₹18.6 Cr potential savings identified through avoidable cost analysis
              </p>
              <p className="text-sm text-gray-600 mt-2">
                Major contributors: Demurrage, Rake Idle Time, Freight Variance
              </p>
            </motion.div>
          </motion.div>
        </div>
      </div>
    </section>
  );
};

export default AboutSection;


