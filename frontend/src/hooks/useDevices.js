import { useState, useEffect } from 'react';

export const useDevices = () => {
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setLoading(true);
    setTimeout(() => {
      setDevices([]);
      setLoading(false);
    }, 500);
  }, []);

  return { devices, loading };
};
