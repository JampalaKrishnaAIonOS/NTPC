import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  MessageCircle, 
  X, 
  Send, 
  Loader2,
  Bot,
  User
} from 'lucide-react';
import { useChatbot } from '../hooks/useChatbot';
import ReactMarkdown from 'react-markdown';
import Plot from 'react-plotly.js';

// Simple table renderer for results arrays
const ResultsTable: React.FC<{ rows: any[] }> = ({ rows }) => {
  if (!rows || rows.length === 0) return null;
  const columns = Object.keys(rows[0] || {});
  return (
    <div className="mt-2 overflow-x-auto">
      <table className="min-w-full border border-gray-200 text-sm">
        <thead className="bg-gray-200/50">
          <tr>
            {columns.map((col) => (
              <th key={col} className="px-2 py-1 text-left border-b border-gray-200 whitespace-nowrap">{col}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.slice(0, 100).map((row, idx) => (
            <tr key={idx} className={idx % 2 === 0 ? 'bg-white' : 'bg-gray-50'}>
              {columns.map((col) => (
                <td key={col} className="px-2 py-1 border-b border-gray-100 whitespace-nowrap max-w-xs truncate" title={String(row[col])}>{String(row[col])}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {rows.length > 100 && (
        <div className="text-xs text-gray-500 mt-1">Showing first 100 rows</div>
      )}
    </div>
  );
};

interface FloatingChatbotProps {
  isOpen: boolean;
  onToggle: () => void;
}

const FloatingChatbot: React.FC<FloatingChatbotProps> = ({ isOpen, onToggle }) => {
  const { messages, isLoading, handleSendMessage, hasPreloadedData } = useChatbot();
  const [inputValue, setInputValue] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const [fullscreenFig, setFullscreenFig] = useState<any | null>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const onSend = async () => {
    if (!inputValue.trim()) return;
    await handleSendMessage(inputValue);
    setInputValue('');
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      onSend();
    }
  };

  const quickAskCapacity = async () => {
    await handleSendMessage("What is NTPC's current installed capacity and plant-wise breakdown?");
  };

  return (
    <>
      {/* Floating UI removed as per new Optina layout requirements */}
      <motion.button
        initial={{ scale: 0 }}
        animate={{ scale: 1 }}
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.95 }}
        onClick={onToggle}
        className={`fixed bottom-6 right-6 z-40 w-16 h-16 rounded-full shadow-lg transition-all duration-300 ${
          isOpen 
            ? 'bg-red-500 hover:bg-red-600' 
            : 'bg-gradient-to-r from-ntpc-orange to-ntpc-blue hover:shadow-xl'
        }`}
      >
        <AnimatePresence mode="wait">
          {isOpen ? (
            <motion.div
              key="close"
              initial={{ rotate: -90, opacity: 0 }}
              animate={{ rotate: 0, opacity: 1 }}
              exit={{ rotate: 90, opacity: 0 }}
              transition={{ duration: 0.2 }}
            >
              <X className="w-8 h-8 text-white mx-auto" />
            </motion.div>
          ) : (
            <motion.div
              key="chat"
              initial={{ rotate: 90, opacity: 0 }}
              animate={{ rotate: 0, opacity: 1 }}
              exit={{ rotate: -90, opacity: 0 }}
              transition={{ duration: 0.2 }}
            >
              <MessageCircle className="w-8 h-8 text-white mx-auto" />
            </motion.div>
          )}
        </AnimatePresence>
      </motion.button>

      {/* Chat Panel */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ x: '100%', opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: '100%', opacity: 0 }}
            transition={{ type: 'spring', damping: 25, stiffness: 200 }}
            className="fixed right-0 top-0 h-full w-full lg:w-1/2 bg-white shadow-2xl z-50 flex flex-col"
          >
            {/* Header */}
            <div className="bg-gradient-to-r from-ntpc-orange to-ntpc-blue p-4 text-white">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <div className="w-10 h-10 bg-white/20 rounded-full flex items-center justify-center">
                    <Bot className="w-6 h-6" />
                  </div>
                  <div>
                    <h3 className="font-semibold text-lg">NTPC Assistant</h3>
                    <p className="text-sm opacity-90">How can I help you today?</p>
                  </div>
                </div>
                <button
                  onClick={onToggle}
                  className="p-2 hover:bg-white/20 rounded-full transition-colors"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4 chat-scrollbar">
              {messages.map((message) => (
                <motion.div
                  key={message.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  <div className={`flex items-start space-x-2 max-w-xs lg:max-w-md ${
                    message.type === 'user' ? 'flex-row-reverse space-x-reverse' : ''
                  }`}>
                    <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                      message.type === 'user' 
                        ? 'bg-ntpc-orange' 
                        : 'bg-gradient-to-r from-ntpc-orange to-ntpc-blue'
                    }`}>
                      {message.type === 'user' ? (
                        <User className="w-4 h-4 text-white" />
                      ) : (
                        <Bot className="w-4 h-4 text-white" />
                      )}
                    </div>
                    <div className={`px-4 py-2 rounded-2xl ${
                      message.type === 'user'
                        ? 'bg-ntpc-orange text-white'
                        : 'bg-gray-100 text-ntpc-dark'
                    }`}>
                      {message.type === 'bot' ? (
                        <div className="prose prose-sm max-w-none">
                          <ReactMarkdown>{message.content}</ReactMarkdown>
                        </div>
                      ) : (
                        <p className="text-sm">{message.content}</p>
                      )}
                      {message.type === 'bot' && (message as any).data?.sql_query && (
                        <div className="mt-2 p-2 bg-white rounded border border-gray-200">
                          <div className="text-xs font-semibold text-gray-600 mb-1">SQL</div>
                          <pre className="text-xs whitespace-pre-wrap text-gray-800">{(message as any).data.sql_query}</pre>
                        </div>
                      )}
                      {message.type === 'bot' && (message as any).data?.results && (
                        <div className="mt-2">
                          <div className="text-xs font-semibold text-gray-600 mb-1">Query Results</div>
                          <ResultsTable rows={(message as any).data.results} />
                        </div>
                      )}
                      {message.type === 'bot' && (message as any).data?.visualization && (
                        <div className="mt-3">
                          <div className="text-xs font-semibold text-gray-600 mb-1">Visualization</div>
                          {(() => {
                            try {
                              const raw = JSON.parse((message as any).data.visualization);
                              // Apply colorful palette and gentle styling overrides without mutating original
                              const palette = ['#1f77b4','#ff7f0e','#2ca02c','#d62728','#9467bd','#8c564b','#e377c2','#7f7f7f','#bcbd22','#17becf'];
                              const enhancedData = (raw.data || []).map((trace: any, idx: number) => ({
                                marker: { size: 6, color: (trace.marker && trace.marker.color) || palette[idx % palette.length] },
                                line: { width: 2, color: (trace.line && trace.line.color) || palette[idx % palette.length] },
                                mode: trace.mode || 'lines+markers',
                                ...trace,
                              }));
                              const enhancedLayout = {
                                ...raw.layout,
                                autosize: true,
                                height: 360,
                                hovermode: raw.layout?.hovermode || 'x unified',
                                legend: { orientation: 'h', y: -0.2 },
                                margin: { t: 40, r: 20, b: 60, l: 60, ...(raw.layout?.margin || {}) },
                                xaxis: { ...raw.layout?.xaxis, rangeslider: raw.layout?.xaxis?.rangeslider ?? { visible: true } },
                              };
                              const onClick = () => setFullscreenFig({ data: enhancedData, layout: { ...enhancedLayout, height: undefined }, config: { displaylogo: false } });
                              return (
                                <div className="max-h-[400px] overflow-auto rounded border border-gray-200 cursor-zoom-in" onClick={onClick} title="Click to view full screen">
                                  <Plot
                                    data={enhancedData}
                                    layout={enhancedLayout}
                                    config={{ displaylogo: false, responsive: true }}
                                    style={{ width: '100%' }}
                                    useResizeHandler
                                  />
                                </div>
                              );
                            } catch (e) {
                              return <div className="text-xs text-red-500">Failed to render chart</div>;
                            }
                          })()}
                        </div>
                      )}
                      <p className={`text-xs mt-1 ${
                        message.type === 'user' ? 'text-orange-100' : 'text-gray-500'
                      }`}>
                        {new Date(message.timestamp).toLocaleTimeString()}
                      </p>
                    </div>
                  </div>
                </motion.div>
              ))}
              
              {isLoading && (
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="flex justify-start"
                >
                  <div className="flex items-center space-x-2 text-ntpc-gray">
                    <Loader2 className="w-4 h-4 animate-spin" />
                    <span className="text-sm">Processing...</span>
                  </div>
                </motion.div>
              )}
              
              <div ref={messagesEndRef} />
            </div>

            {/* File Upload Area - REMOVED - Using preloaded data only */}
            {hasPreloadedData && (
              <div className="p-3 border-t border-gray-200 bg-green-50 text-xs text-green-700">
                ✅ Preloaded NTPC data available. You can ask questions about coal consumption, vendors, and plant operations.
              </div>
            )}
            {!hasPreloadedData && (
              <div className="p-3 border-t border-gray-200 bg-yellow-50 text-xs text-yellow-700">
                ⚠️ No preloaded data found. Please ensure data files are available in the system.
              </div>
            )}

            {/* Input Area */}
            <div className="p-4 border-t border-gray-200">
              {/* Quick Actions */}
              <div className="grid grid-cols-2 gap-2 mb-3">
                <button onClick={quickAskCapacity} className="px-3 py-2 rounded-lg border border-white/30 text-white/90 hover:bg-white/10 transition-colors">
                  Ask about capacity
                </button>
                <button onClick={() => handleSendMessage("Show me coal consumption trends")} className="px-3 py-2 rounded-lg border border-white/30 text-white/90 hover:bg-white/10 transition-colors">
                  Coal trends
                </button>
              </div>
              <div className="flex items-center space-x-2">
                <input
                  type="text"
                  value={inputValue}
                  onChange={(e) => setInputValue(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Ask the NTPC Assistant..."
                  className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-ntpc-orange focus:border-transparent"
                />
                <button
                  onClick={onSend}
                  disabled={!inputValue.trim()}
                  className="p-2 bg-gradient-to-r from-ntpc-orange to-ntpc-blue text-white rounded-lg hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-300"
                >
                  <Send className="w-5 h-5" />
                </button>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Fullscreen modal for visualization */}
      <AnimatePresence>
        {fullscreenFig && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-[60] bg-black/80 flex items-center justify-center"
            onClick={() => setFullscreenFig(null)}
          >
            <div className="w-[95vw] h-[90vh] bg-white rounded shadow-lg p-2 cursor-zoom-out" onClick={() => setFullscreenFig(null)}>
              <Plot
                data={fullscreenFig.data}
                layout={{ ...fullscreenFig.layout, autosize: true, height: undefined }}
                config={{ displaylogo: false, responsive: true, staticPlot: false }}
                style={{ width: '100%', height: '100%' }}
                useResizeHandler
              />
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
};

export default FloatingChatbot;
