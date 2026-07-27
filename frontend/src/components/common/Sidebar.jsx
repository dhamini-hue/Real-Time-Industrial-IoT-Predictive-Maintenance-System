import React from 'react';
import { Activity, Cpu, Wrench, BarChart3, Settings, ShieldAlert } from 'lucide-react';

const Sidebar = () => {
  const navItems = [
    { label: 'Dashboard', icon: Activity, active: true },
    { label: 'Equipment & Devices', icon: Cpu, active: false },
    { label: 'Predictive Analytics', icon: BarChart3, active: false },
    { label: 'Maintenance Logs', icon: Wrench, active: false },
    { label: 'Alerts & Anomalies', icon: ShieldAlert, active: false },
    { label: 'System Settings', icon: Settings, active: false },
  ];

  return (
    <aside className="w-64 bg-slate-900 border-r border-slate-800 flex flex-col justify-between">
      <div>
        <div className="h-16 flex items-center px-6 border-b border-slate-800 gap-3">
          <div className="p-2 bg-cyan-500/10 border border-cyan-500/20 rounded-lg text-cyan-400">
            <Activity className="w-5 h-5" />
          </div>
          <div>
            <h1 className="font-bold text-slate-100 text-sm tracking-wide">IIoT PREDICT</h1>
            <p className="text-[10px] text-cyan-400 font-mono">MAINTENANCE v1.0</p>
          </div>
        </div>

        <nav className="p-4 space-y-1">
          {navItems.map((item, idx) => {
            const Icon = item.icon;
            return (
              <button
                key={idx}
                className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition ${
                  item.active
                    ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/20'
                    : 'text-slate-400 hover:bg-slate-800 hover:text-slate-200'
                }`}
              >
                <Icon className="w-4 h-4" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>
      </div>

      <div className="p-4 border-t border-slate-800">
        <div className="bg-slate-800/40 p-3 rounded-lg border border-slate-800">
          <div className="flex items-center justify-between mb-1">
            <span className="text-xs text-slate-400 font-medium">System Status</span>
            <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
          </div>
          <p className="text-xs font-mono text-slate-300">Model Inference: ONLINE</p>
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;
