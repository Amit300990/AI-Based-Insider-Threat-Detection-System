import React, { useEffect, useState } from 'react';
import { ShieldAlert } from 'lucide-react';

export default function AlertFeed() {
  const [logs, setLogs] = useState([]);

  useEffect(() => {
    const ws = new WebSocket('ws://localhost:8000/ws/alerts');
    
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setLogs((prev) => [data, ...prev].slice(0, 50)); // keep last 50
    };

    return () => ws.close();
  }, []);

  return (
    <div className="bg-slate-800 rounded-xl p-4 shadow-lg border border-slate-700 max-h-[600px] overflow-y-auto">
      <h2 className="text-xl font-bold mb-4 flex items-center text-slate-100">
        <ShieldAlert className="mr-2 text-rose-500" />
        Live Alert Feed
      </h2>
      <div className="space-y-3">
        {logs.length === 0 ? (
          <p className="text-slate-400">Waiting for logs...</p>
        ) : (
          logs.map((log, i) => (
            <div 
              key={i} 
              className={`p-3 rounded-lg border ${
                log.is_anomaly 
                  ? 'bg-rose-950/30 border-rose-500/50' 
                  : 'bg-slate-700/30 border-slate-600'
              } transition-all duration-300 animate-in fade-in slide-in-from-top-2`}
            >
              <div className="flex justify-between items-start">
                <div>
                  <span className="text-xs text-slate-400">
                    {new Date(log.timestamp).toLocaleTimeString()}
                  </span>
                  <p className="font-semibold text-sm mt-1">{log.subsystem}</p>
                  <p className="text-xs text-slate-300">User: {log.user_id} | Action: {log.action}</p>
                  {log.is_anomaly && log.detected_signals && log.detected_signals.length > 0 && (
                    <div className="mt-2 flex flex-wrap gap-1">
                      {log.detected_signals.map(sig => (
                        <span key={sig} className="px-2 py-0.5 text-[10px] uppercase font-bold bg-rose-500/20 text-rose-400 rounded-full border border-rose-500/30">
                          {sig.replace('-', ' ')}
                        </span>
                      ))}
                    </div>
                  )}
                  {log.is_anomaly && log.ai_summary && (
                    <div className="mt-3 p-2 bg-indigo-950/40 border border-indigo-500/30 rounded-md text-sm text-indigo-200">
                      <div className="flex items-center text-[10px] font-bold text-indigo-400 mb-1 uppercase tracking-wider">
                        <span>✨ AI Architect Insight</span>
                      </div>
                      <p className="leading-relaxed text-[11px]">{log.ai_summary}</p>
                    </div>
                  )}
                </div>
                <div className="text-right">
                  <div className={`text-xl font-bold ${log.is_anomaly ? 'text-rose-500' : 'text-emerald-400'}`}>
                    {(log.risk_score * 100).toFixed(0)}%
                  </div>
                  <div className="text-[10px] text-slate-400 uppercase tracking-widest mt-1">
                    Risk Score
                  </div>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
