import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000';

export const uploadDataset = async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await axios.post(`${API_BASE}/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
    });
    return res.data;
};

export const configureSession = async (config) => {
    const res = await axios.post(`${API_BASE}/configure`, config);
    return res.data;
};

export const analyzeDataset = async (sessionId) => {
    const res = await axios.get(`${API_BASE}/analyze`, {
        params: { sid: sessionId }
    });
    return res.data;
};

export const saveSimulation = async (sessionId, thresholds) => {
    const res = await axios.post(`${API_BASE}/simulate`, {
        session_id: sessionId,
        thresholds
    });
    return res.data;
};

export const getExportUrl = (type, sessionId) => {
    return `${API_BASE}/export/${type}?sid=${sessionId}`;
};
