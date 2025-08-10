import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: `${API_BASE_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Document API
export const documentAPI = {
  upload: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },

  list: (params = {}) => {
    return api.get('/documents/', { params });
  },

  get: (id) => {
    return api.get(`/documents/${id}`);
  },

  getStatus: (id) => {
    return api.get(`/documents/${id}/status`);
  },

  delete: (id) => {
    return api.delete(`/documents/${id}`);
  },

  search: (query, limit = 10) => {
    return api.post('/documents/search', null, {
      params: { query, limit }
    });
  },
};

// Chat API
export const chatAPI = {
  sendMessage: (message, sessionId = null) => {
    return api.post('/chat/', {
      message,
      session_id: sessionId,
    });
  },

  getSessions: (params = {}) => {
    return api.get('/chat/sessions', { params });
  },

  getSession: (sessionId) => {
    return api.get(`/chat/sessions/${sessionId}`);
  },

  deleteSession: (sessionId) => {
    return api.delete(`/chat/sessions/${sessionId}`);
  },
};

export default api;
