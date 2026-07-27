import api from './api';

export const fetchDevicePredictions = async (deviceId) => {
  const response = await api.get(`/predictions/${deviceId}`);
  return response.data;
};

export const triggerRULPrediction = async (deviceId) => {
  const response = await api.post(`/predictions/predict/${deviceId}`);
  return response.data;
};
