import React from 'react';

const StatusBadge = ({ status }) => {
  const styles = {
    NORMAL: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
    WARNING: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
    CRITICAL: 'bg-rose-500/10 text-rose-400 border-rose-500/20',
    OFFLINE: 'bg-slate-500/10 text-slate-400 border-slate-500/20',
    MAINTENANCE: 'bg-cyan-500/10 text-cyan-400 border-cyan-500/20',
  };

  const activeStyle = styles[status] || styles.NORMAL;

  return (
    <span className={`px-2.5 py-1 text-xs font-semibold rounded-full border ${activeStyle}`}>
      {status}
    </span>
  );
};

export default StatusBadge;
