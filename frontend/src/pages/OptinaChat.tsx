import React, { useEffect, useRef, useState } from 'react';
import { useChatbot } from '../hooks/useChatbot';
import { Send, Bot, User, Loader2 } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import Plot from 'react-plotly.js';
import { motion } from 'framer-motion';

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

const OptinaChat: React.FC = () => {
  const { messages, isLoading, handleSendMessage } = useChatbot();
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

  return (
    <div className="w-full min-h-[calc(100vh-64px)] bg-white">
      <div className="grid grid-cols-10 gap-0">
        {/* Left: 70% conversations/results */}
        <div className="col-span-7 border-r border-gray-200 h-[calc(100vh-64px)] overflow-y-auto">
          <div className="p-6">
            <div className="flex items-center space-x-3 mb-4">
              <div className="w-10 h-10 bg-ntpc-orange/10 rounded-full flex items-center justify-center">
                <Bot className="w-6 h-6 text-ntpc-orange" />
              </div>
              <div>
                <h3 className="font-semibold text-lg text-ntpc-dark">Optina Assistant</h3>
                <p className="text-sm text-ntpc-gray">Type on the right. Results show here.</p>
              </div>
            </div>

            <div className="space-y-4">
              {messages.map((msg) => (
                <div key={msg.id} className="flex items-start space-x-3">
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center ${msg.type === 'user' ? 'bg-ntpc-blue/10' : 'bg-ntpc-orange/10'}`}>
                    {msg.type === 'user' ? (
                      <User className="w-5 h-5 text-ntpc-blue" />
                    ) : (
                      <Bot className="w-5 h-5 text-ntpc-orange" />
                    )}
                  </div>
                  <div className="flex-1">
                    <div className={`rounded-lg px-4 py-3 shadow-sm ${msg.type === 'user' ? 'bg-white' : 'bg-white'}`}>
                      <div className="prose max-w-none text-sm text-ntpc-dark">
                        <ReactMarkdown>{String(msg.content)}</ReactMarkdown>
                      </div>
                      {msg.data?.sql_query && (
                        <div className="mt-3">
                          <details className="border rounded bg-gray-50">
                            <summary className="cursor-pointer px-3 py-2 text-xs font-medium text-ntpc-dark hover:bg-gray-100">
                              View SQL Query
                            </summary>
                            <pre className="p-3 text-xs overflow-x-auto bg-white border-t text-ntpc-dark font-mono">
                              {msg.data.sql_query}
                            </pre>
                          </details>
                        </div>
                      )}
                      {msg.data?.visualization && (
                        <motion.div className="mt-3" initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.35 }}>
                          <div className="text-xs text-ntpc-gray mb-1">Visualization</div>
                          {(() => {
                            try {
                              const raw = typeof msg.data.visualization === 'string'
                                ? JSON.parse(msg.data.visualization)
                                : msg.data.visualization;
                              const palette = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf'];
                              let enhancedData = (raw.data || []).map((trace: any, idx: number) => ({
                                marker: { size: 6, color: (trace.marker && trace.marker.color) || palette[idx % palette.length] },
                                line: { width: 2, color: (trace.line && trace.line.color) || palette[idx % palette.length] },
                                mode: trace.mode || 'lines+markers',
                                ...trace,
                              }));
                              let enhancedLayout = {
                                ...raw.layout,
                                autosize: true,
                                height: 360,
                                hovermode: raw.layout?.hovermode || 'x unified',
                                legend: { orientation: 'h', y: -0.2 },
                                margin: { t: 40, r: 20, b: 60, l: 60, ...(raw.layout?.margin || {}) },
                                xaxis: { ...raw.layout?.xaxis, rangeslider: raw.layout?.xaxis?.rangeslider ?? { visible: true } },
                              };

                              // Frontend safety net: if backend didn't choose a pie but data shape looks like share, render a pie.
                              try {
                                const results = Array.isArray((msg as any).data?.results) ? (msg as any).data?.results : [];
                                if (enhancedData.every((t: any) => t.type !== 'pie') && results.length > 0) {
                                  const sample = results[0];
                                  const keys = Object.keys(sample || {});
                                  const numericKeys = keys.filter(k => typeof sample[k] === 'number');
                                  const categoricalKeys = keys.filter(k => typeof sample[k] !== 'number');
                                  if (numericKeys.length >= 1 && categoricalKeys.length >= 1) {
                                    const catKey = categoricalKeys[0];
                                    const numKey = numericKeys[0];
                                    const agg: Record<string, number> = {};
                                    for (const row of results as any[]) {
                                      const label = String(row[catKey]);
                                      const value = Number(row[numKey]) || 0;
                                      agg[label] = (agg[label] || 0) + value;
                                    }
                                    const labels = Object.keys(agg);
                                    const values = labels.map(l => agg[l]);
                                    if (labels.length > 0) {
                                      enhancedData = [{ type: 'pie', labels, values, hole: 0.3 }];
                                      enhancedLayout = { ...enhancedLayout, xaxis: undefined, yaxis: undefined } as any;
                                    }
                                  }
                                }
                              } catch { }
                              const openFullscreen = () => setFullscreenFig({ data: enhancedData, layout: { ...enhancedLayout, height: undefined }, config: { displaylogo: false } });
                              const downloadPng = () => {
                                const gd: any = document.getElementById(`plot-${msg.id}`);
                                if (gd) (window as any).Plotly?.downloadImage(gd, { format: 'png', filename: 'optina_chart' });
                              };
                              const downloadPdf = () => {
                                const gd: any = document.getElementById(`plot-${msg.id}`);
                                if (gd) (window as any).Plotly?.downloadImage(gd, { format: 'pdf', filename: 'optina_chart' });
                              };
                              return (
                                <div className="border rounded">
                                  <div className="flex items-center justify-between px-2 py-1 border-b bg-gray-50">
                                    <span className="text-xs text-ntpc-gray">Auto-selected chart</span>
                                    <div className="space-x-2 flex items-center">
                                      <span className="text-[10px] text-ntpc-gray mr-2">{(enhancedData[0]?.type || 'chart').toString().toUpperCase()}</span>
                                      <button onClick={downloadPng} className="text-xs px-2 py-1 rounded bg-white border hover:bg-gray-100">PNG</button>
                                      <button onClick={downloadPdf} className="text-xs px-2 py-1 rounded bg-white border hover:bg-gray-100">PDF</button>
                                      <button onClick={openFullscreen} className="text-xs px-2 py-1 rounded bg-white border hover:bg-gray-100">Fullscreen</button>
                                    </div>
                                  </div>
                                  <div className="cursor-zoom-in" onClick={openFullscreen} title="Click to view full screen">
                                    <Plot
                                      divId={`plot-${msg.id}`}
                                      data={enhancedData}
                                      layout={enhancedLayout}
                                      config={{ displaylogo: false, responsive: true, staticPlot: false }}
                                      style={{ width: '100%', height: '360px' }}
                                      useResizeHandler
                                    />
                                  </div>
                                </div>
                              );
                            } catch (e) {
                              return <div className="text-xs text-red-500">Failed to render chart</div>;
                            }
                          })()}
                        </motion.div>
                      )}
                      {msg.data?.results && (
                        <div className="mt-3">
                          <div className="text-xs text-ntpc-gray mb-1">Results</div>
                          <ResultsTable rows={msg.data.results} />
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ))}
              <div ref={messagesEndRef} />
            </div>

            {isLoading && (
              <div className="flex items-center space-x-2 text-ntpc-gray text-sm mt-4">
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Thinking…</span>
              </div>
            )}
          </div>
        </div>

        {/* Right: 30% input */}
        <div className="col-span-3 h-[calc(100vh-64px)] flex flex-col">
          <div className="p-4 border-b border-gray-200">
            <h4 className="font-semibold text-ntpc-dark">Your Message</h4>
            <p className="text-xs text-ntpc-gray">Press Enter to send</p>
          </div>
          <div className="flex-1 p-4">
            <textarea
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={handleKeyPress}
              placeholder="Type your message here..."
              className="w-full h-full resize-none border border-gray-300 rounded-lg p-3 focus:outline-none focus:ring-2 focus:ring-ntpc-orange"
            />
          </div>
          <div className="p-4 border-t border-gray-200">
            <button
              onClick={onSend}
              disabled={!inputValue.trim()}
              className="w-full flex items-center justify-center space-x-2 bg-gradient-to-r from-ntpc-orange to-ntpc-blue text-white rounded-lg px-4 py-2 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <Send className="w-5 h-5" />
              <span>Send</span>
            </button>
          </div>
        </div>
      </div>

      {fullscreenFig && (
        <div className="fixed inset-0 z-[60] bg-black/80 flex items-center justify-center" onClick={() => setFullscreenFig(null)}>
          <div className="w-[95vw] h-[90vh] bg-white rounded shadow-lg p-2 cursor-zoom-out">
            <Plot
              data={fullscreenFig.data}
              layout={{ ...fullscreenFig.layout, autosize: true, height: undefined }}
              config={{ displaylogo: false, responsive: true, staticPlot: false }}
              style={{ width: '100%', height: '100%' }}
              useResizeHandler
            />
          </div>
        </div>
      )}
    </div>
  );
};

export default OptinaChat;


