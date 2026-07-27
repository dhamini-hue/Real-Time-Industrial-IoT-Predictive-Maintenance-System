import api from './api';

export const fetchDeviceTelemetry = async (deviceId) => {
  const response = await api.get(`/telemetry/${deviceId}`);
  return response.data;
};

export const postTelemetryReading = async (telemetryData) => {
  const response = await api.post('/telemetry/', telemetryData);
  return response.data;
};
