import React, { useState } from 'react';
import { X, Lock, Key, Server } from 'lucide-react';

export default function SettingsModal({ onClose }) {
  const [provider, setProvider] = useState('mock');
  const [apiKey, setApiKey] = useState('');
  const [loading, setLoading] = useState(false);
  const [saved, setSaved] = useState(false);

  const handleSave = async () => {
    setLoading(true);
    try {
      await fetch('http://localhost:8000/api/settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ provider, api_key: apiKey })
      });
      setSaved(true);
      setTimeout(() => onClose(), 1500);
    } catch (err) {
      console.error(err);
    }
    setLoading(false);
  };

  return (
    <div className="fixed inset-0 bg-slate-900/80 backdrop-blur-sm z-50 flex items-center justify-center p-4 animate-in fade-in">
      <div className="bg-slate-800 border border-slate-700 rounded-2xl w-full max-w-md shadow-2xl overflow-hidden">
        <div className="flex justify-between items-center p-5 border-b border-slate-700/50 bg-slate-800/50">
          <h2 className="text-xl font-bold text-slate-100 flex items-center">
            <Server className="mr-2 h-5 w-5 text-indigo-400" />
            AI Architect Settings
          </h2>
          <button onClick={onClose} className="text-slate-400 hover:text-white transition">
            <X className="h-5 w-5" />
          </button>
        </div>
        
        <div className="p-6 space-y-5">
          <div className="space-y-2">
            <label className="text-sm font-semibold text-slate-300">LLM Provider</label>
            <select 
              value={provider}
              onChange={(e) => setProvider(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 text-slate-200 focus:ring-2 focus:ring-indigo-500 outline-none transition"
            >
              <option value="mock">Fallback Template (No API Key)</option>
              <option value="openai">OpenAI (GPT-4o)</option>
              <option value="anthropic">Anthropic (Claude 3)</option>
              <option value="gemini">Google Gemini (1.5 / 2.5)</option>
            </select>
          </div>

          {provider !== 'mock' && (
            <div className="space-y-2 animate-in slide-in-from-top-2">
              <label className="text-sm font-semibold text-slate-300 flex items-center">
                <Key className="mr-1 h-4 w-4 text-emerald-400" /> API Key
              </label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-500" />
                <input 
                  type="password"
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                  placeholder={`Paste your ${provider} API key here...`}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg py-3 pl-10 pr-3 text-slate-200 focus:ring-2 focus:ring-indigo-500 outline-none transition font-mono text-sm"
                />
              </div>
              <p className="text-[10px] text-slate-500 uppercase tracking-widest mt-2 px-1">Keys are stored securely in local memory only.</p>
            </div>
          )}

          <div className="pt-4">
            <button 
              onClick={handleSave} 
              disabled={loading || saved}
              className={`w-full py-3 rounded-lg font-bold shadow-lg transition-all ${
                saved 
                  ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/50' 
                  : 'bg-indigo-600 hover:bg-indigo-500 text-white'
              }`}
            >
              {saved ? 'Saved Successfully ✓' : loading ? 'Saving...' : 'Apply Live Configuration'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
