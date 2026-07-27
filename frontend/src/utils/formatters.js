export const formatTimestamp = (isoString) => {
  if (!isoString) return '-';
  const date = new Date(isoString);
  return date.toLocaleString();
};

export const formatRUL = (hours) => {
  if (hours === null || hours === undefined) return 'N/A';
  return `${hours.toFixed(1)} hrs`;
};
