import React from 'react';

const AnomalyList = () => {
  return (
    <div className="space-y-2">
      <div className="p-3 bg-rose-500/10 border border-rose-500/20 rounded-lg flex items-center justify-between">
        <div>
          <p className="text-xs font-semibold text-rose-400">High Vibration Anomaly Detected</p>
          <p className="text-[11px] text-slate-400 font-mono">DEV-COMP-003 • 4.8 mm/s RMS (Threshold: 3.5)</p>
        </div>
        <span className="text-[10px] font-mono text-slate-400">2 mins ago</span>
      </div>
    </div>
  );
};

export default AnomalyList;
