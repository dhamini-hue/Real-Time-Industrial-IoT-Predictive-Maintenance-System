import React from 'react';

const Card = ({ title, children, className = '' }) => {
  return (
    <div className={`glass-card p-5 ${className}`}>
      {title && <h3 className="text-sm font-semibold text-slate-200 mb-4">{title}</h3>}
      {children}
    </div>
  );
};

export default Card;
