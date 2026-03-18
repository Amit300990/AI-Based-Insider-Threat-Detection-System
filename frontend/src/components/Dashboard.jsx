import React from 'react';
import AlertFeed from './AlertFeed';
import { Activity, Shield, Database, Lock, Users } from 'lucide-react';

export default function Dashboard() {
  return (
    <div className="min-h-screen bg-slate-900 text-slate-50 p-6 font-sans">
      <header className="mb-8 border-b border-slate-800 pb-6">
        <div className="flex items-center space-x-3 mb-2">
          <Shield className="h-8 w-8 text-indigo-500" />
          <h1 className="text-3xl font-extrabold tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-indigo-400 to-cyan-400">
            Sentinel AI
          </h1>
        </div>
        <p className="text-slate-400 text-sm max-w-2xl">
          Real-time unsupervised threat detection using Isolation Forest and DBSCAN ensemble.
        </p>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {[
              { label: 'Auth Service', icon: Lock, color: 'text-blue-400', bg: 'bg-blue-900/20' },
              { label: 'Database', icon: Database, color: 'text-purple-400', bg: 'bg-purple-900/20' },
              { label: 'File Server', icon: Activity, color: 'text-emerald-400', bg: 'bg-emerald-900/20' },
              { label: 'Admin Panel', icon: Users, color: 'text-orange-400', bg: 'bg-orange-900/20' }
            ].map((sys) => (
              <div key={sys.label} className={`p-4 rounded-xl border border-slate-800 ${sys.bg}`}>
                <sys.icon className={`h-6 w-6 ${sys.color} mb-3`} />
                <h3 className="text-sm font-semibold text-slate-200">{sys.label}</h3>
                <div className="mt-2 flex items-center space-x-2">
                  <span className="relative flex h-2 w-2">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                    <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
                  </span>
                  <span className="text-xs text-slate-400">Monitoring</span>
                </div>
              </div>
            ))}
          </div>

          <div className="bg-slate-800 rounded-xl p-6 border border-slate-700">
            <h2 className="text-lg font-bold mb-4">Detection Signals Overview</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {[
                { name: 'Data Exfiltration', desc: 'Large arbitrary transfers (>500k bytes)' },
                { name: 'Access Spikes', desc: 'High frequency requests in short intervals' },
                { name: 'Off-hours Logins', desc: 'Activity outside 5AM-10PM window' },
                { name: 'Privilege Escalation', desc: 'Sudden jumps in user access tier' },
                { name: 'Auth Bursts', desc: 'Rapid sequential failed login attempts' }
              ].map(sig => (
                <div key={sig.name} className="flex flex-col p-3 bg-slate-900/50 rounded-lg border border-slate-700/50">
                  <span className="text-sm font-semibold text-indigo-300">{sig.name}</span>
                  <span className="text-xs text-slate-500 mt-1">{sig.desc}</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="lg:col-span-1">
          <AlertFeed />
        </div>
      </div>
    </div>
  );
}
