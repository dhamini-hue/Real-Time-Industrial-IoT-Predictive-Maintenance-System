import React from 'react';
import StatusBadge from '../common/StatusBadge';

const DeviceHealthCard = ({ deviceCode, name, status, healthScore }) => {
  return (
    <div className="glass-card p-4 flex items-center justify-between">
      <div>
        <p className="text-xs font-mono text-cyan-400">{deviceCode}</p>
        <p className="text-sm font-semibold text-slate-100 mt-0.5">{name}</p>
        <p className="text-xs text-slate-400 mt-1">Health Score: <span className="text-emerald-400 font-mono">{healthScore}%</span></p>
      </div>
      <StatusBadge status={status} />
    </div>
  );
};

export default DeviceHealthCard;
