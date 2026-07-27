import React from 'react';

const RULGauge = ({ hours = 142 }) => {
  return (
    <div className="flex flex-col items-center justify-center p-4 bg-slate-900/40 border border-slate-800 rounded-lg">
      <span className="text-3xl font-mono font-bold text-cyan-400">{hours} hrs</span>
      <span className="text-xs text-slate-400 mt-1 uppercase tracking-wider font-semibold">Remaining Useful Life (RUL)</span>
    </div>
  );
};

export default RULGauge;
