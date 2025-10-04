import React from 'react';
import { motion } from 'framer-motion';
import { 
  BarChart3, 
  TrendingUp, 
  Activity, 
  Zap, 
  Database, 
  FileText,
  AlertTriangle,
  CheckCircle,
  Clock,
  Target
} from 'lucide-react';

const DashboardGrid: React.FC = () => {
  const stats = [
    {
      title: 'Total Power Generation',
      value: '65.2 GW',
      change: '+2.3%',
      trend: 'up',
      icon: Zap,
      color: 'text-ntpc-orange'
    },
    {
      title: 'Coal Consumption',
      value: '45.8 MT',
      change: '-1.2%',
      trend: 'down',
      icon: Activity,
      color: 'text-ntpc-blue'
    },
    {
      title: 'Plant Efficiency',
      value: '87.3%',
      change: '+0.8%',
      trend: 'up',
      icon: Target,
      color: 'text-green-600'
    },
    {
      title: 'Active Plants',
      value: '72',
      change: '+1',
      trend: 'up',
      icon: CheckCircle,
      color: 'text-energy-gold'
    }
  ];

  const recentActivities = [
    { id: 1, plant: 'Dadri Thermal', status: 'operational', time: '2 min ago' },
    { id: 2, plant: 'Singrauli STPP', status: 'maintenance', time: '15 min ago' },
    { id: 3, plant: 'Korba STPP', status: 'operational', time: '1 hour ago' },
    { id: 4, plant: 'Ramagundam STPP', status: 'operational', time: '2 hours ago' },
  ];

  return (
    <section id="stats" className="py-16 bg-white/50 backdrop-blur-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Section Header */}
        <motion.div
          initial={{ y: 50, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ duration: 0.8 }}
          className="text-center mb-12"
        >
          <h2 className="text-3xl md:text-4xl font-bold text-ntpc-dark mb-4">Real-time Power Operations</h2>
          <p className="text-xl text-ntpc-gray max-w-3xl mx-auto">
            Monitor and analyze power generation, coal consumption, and plant performance across all NTPC facilities
          </p>
        </motion.div>

        {/* Stats Grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-6 mb-12">
          {/* Bold company stats */}
          <div className="ntpc-card p-6 col-span-2 md:col-span-1 text-center bg-gradient-to-br from-ntpc-blue to-ntpc-dark text-white">
            <p className="text-sm uppercase tracking-wide opacity-80">Installed Capacity</p>
            <p className="text-4xl md:text-5xl font-extrabold mt-2">45,000+ MW</p>
          </div>
          <div className="ntpc-card p-6 text-center">
            <p className="text-sm uppercase tracking-wide text-ntpc-gray">Thermal Plants</p>
            <p className="text-3xl md:text-4xl font-extrabold text-ntpc-dark mt-2">70+</p>
          </div>
          <div className="ntpc-card p-6 text-center">
            <p className="text-sm uppercase tracking-wide text-ntpc-gray">Renewables Pipeline</p>
            <p className="text-3xl md:text-4xl font-extrabold text-ntpc-dark mt-2">6+ GW</p>
          </div>
          <div className="ntpc-card p-6 text-center">
            <p className="text-sm uppercase tracking-wide text-ntpc-gray">Employees</p>
            <p className="text-3xl md:text-4xl font-extrabold text-ntpc-dark mt-2">20,000+</p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
          {stats.map((stat, index) => (
            <motion.div
              key={stat.title}
              initial={{ y: 50, opacity: 0 }}
              animate={{ y: 0, opacity: 1 }}
              transition={{ duration: 0.8, delay: index * 0.1 }}
              className="ntpc-card p-6 hover:shadow-xl transition-all duration-300"
            >
              <div className="flex items-center justify-between mb-4">
                <div className={`p-3 rounded-xl bg-gradient-to-br from-ntpc-orange/10 to-ntpc-blue/10`}>
                  <stat.icon className={`w-6 h-6 ${stat.color}`} />
                </div>
                <div className={`flex items-center space-x-1 ${
                  stat.trend === 'up' ? 'text-green-600' : 'text-red-600'
                }`}>
                  <TrendingUp className={`w-4 h-4 ${stat.trend === 'down' ? 'rotate-180' : ''}`} />
                  <span className="text-sm font-medium">{stat.change}</span>
                </div>
              </div>
              <h3 className="text-2xl font-bold text-ntpc-dark mb-1">{stat.value}</h3>
              <p className="text-ntpc-gray text-sm">{stat.title}</p>
            </motion.div>
          ))}
        </div>

        {/* Main Dashboard Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Power Generation Chart */}
          <motion.div
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.8, delay: 0.2 }}
            className="lg:col-span-2 ntpc-card p-6"
          >
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-semibold text-ntpc-dark">Power Generation Trend</h3>
              <div className="flex items-center space-x-2 text-sm text-ntpc-gray">
                <Clock className="w-4 h-4" />
                <span>Last 24 hours</span>
              </div>
            </div>
            <div className="h-64 bg-gradient-to-br from-ntpc-orange/5 to-ntpc-blue/5 rounded-xl flex items-center justify-center">
              <div className="text-center">
                <BarChart3 className="w-16 h-16 text-ntpc-orange mx-auto mb-4" />
                <p className="text-ntpc-gray">Interactive chart will be rendered here</p>
                <p className="text-sm text-ntpc-gray mt-2">Upload data to see real-time analytics</p>
              </div>
            </div>
          </motion.div>

          {/* Plant Status */}
          <motion.div
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.8, delay: 0.3 }}
            className="ntpc-card p-6"
          >
            <h3 className="text-xl font-semibold text-ntpc-dark mb-6">Plant Status</h3>
            <div className="space-y-4">
              {recentActivities.map((activity, index) => (
                <motion.div
                  key={activity.id}
                  initial={{ x: -50, opacity: 0 }}
                  animate={{ x: 0, opacity: 1 }}
                  transition={{ duration: 0.5, delay: 0.4 + index * 0.1 }}
                  className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
                >
                  <div className="flex items-center space-x-3">
                    <div className={`w-3 h-3 rounded-full ${
                      activity.status === 'operational' ? 'bg-green-500' : 'bg-yellow-500'
                    }`} />
                    <div>
                      <p className="font-medium text-ntpc-dark">{activity.plant}</p>
                      <p className="text-sm text-ntpc-gray capitalize">{activity.status}</p>
                    </div>
                  </div>
                  <span className="text-xs text-ntpc-gray">{activity.time}</span>
                </motion.div>
              ))}
            </div>
          </motion.div>

          {/* AI Insights */}
          <motion.div
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.8, delay: 0.4 }}
            className="lg:col-span-2 ntpc-card p-6"
          >
            <h3 className="text-xl font-semibold text-ntpc-dark mb-6">AI-Powered Insights</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="p-4 bg-gradient-to-br from-ntpc-orange/10 to-ntpc-blue/10 rounded-xl">
                <div className="flex items-center space-x-3 mb-3">
                  <AlertTriangle className="w-5 h-5 text-ntpc-orange" />
                  <h4 className="font-semibold text-ntpc-dark">Optimization Alert</h4>
                </div>
                <p className="text-sm text-ntpc-gray">
                  Dadri Plant shows 15% efficiency improvement potential with current coal quality.
                </p>
              </div>
              <div className="p-4 bg-gradient-to-br from-green-50 to-blue-50 rounded-xl">
                <div className="flex items-center space-x-3 mb-3">
                  <CheckCircle className="w-5 h-5 text-green-600" />
                  <h4 className="font-semibold text-ntpc-dark">Performance Boost</h4>
                </div>
                <p className="text-sm text-ntpc-gray">
                  Korba STPP achieved 92% efficiency this week, exceeding targets.
                </p>
              </div>
            </div>
          </motion.div>

          {/* Quick Actions */}
          <motion.div
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.8, delay: 0.5 }}
            className="ntpc-card p-6"
          >
            <h3 className="text-xl font-semibold text-ntpc-dark mb-6">Quick Actions</h3>
            <div className="space-y-3">
              <button className="w-full p-3 text-left bg-gradient-to-r from-ntpc-orange to-ntpc-blue text-white rounded-lg hover:shadow-lg transition-all duration-300 flex items-center space-x-3">
                <Database className="w-5 h-5" />
                <span>Upload Data File</span>
              </button>
              <button className="w-full p-3 text-left border border-ntpc-orange text-ntpc-orange rounded-lg hover:bg-ntpc-orange hover:text-white transition-all duration-300 flex items-center space-x-3">
                <FileText className="w-5 h-5" />
                <span>Generate Report</span>
              </button>
              <button className="w-full p-3 text-left border border-ntpc-blue text-ntpc-blue rounded-lg hover:bg-ntpc-blue hover:text-white transition-all duration-300 flex items-center space-x-3">
                <BarChart3 className="w-5 h-5" />
                <span>View Analytics</span>
              </button>
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  );
};

export default DashboardGrid;
