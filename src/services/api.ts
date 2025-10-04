import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.status} ${response.config.url}`);
    return response;
  },
  (error) => {
    console.error('API Response Error:', error);
    if (error.response?.status === 413) {
      throw new Error('File too large. Please upload a smaller file.');
    }
    throw error;
  }
);

export interface UploadResponse {
  success: boolean;
  message: string;
  sheets?: string[];
  data?: any;
}

export interface QueryResponse {
  success: boolean;
  query_type?: 'conversational' | 'data_query';
  response?: string;
  sql_query?: string;
  results?: any[];
  explanation?: string;
  visualization?: string;
  error?: string;
}

export interface ChatMessage {
  id: string;
  type: 'user' | 'bot';
  content: string;
  timestamp: Date;
  data?: any;
}

// Upload file endpoint
export const uploadFile = async (file: File): Promise<UploadResponse> => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await api.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};

// Query data endpoint
export const queryData = async (question: string, fileId?: string): Promise<QueryResponse> => {
  const form = new FormData();
  form.append('question', question);
  if (fileId) form.append('file_id', fileId);
  const response = await api.post('/query', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};

// Chat endpoint
export const sendChatMessage = async (message: string, fileId?: string): Promise<ChatMessage> => {
  const form = new FormData();
  form.append('message', message);
  if (fileId) form.append('file_id', fileId);
  const response = await api.post('/chat', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};

// Get available files
export const getAvailableFiles = async (): Promise<string[]> => {
  const response = await api.get('/files');
  return response.data;
};

// Get available datasets
export const getAvailableDatasets = async (): Promise<any> => {
  const response = await api.get('/datasets');
  return response.data;
};

// Health check
export const healthCheck = async (): Promise<boolean> => {
  try {
    const response = await api.get('/health');
    return response.status === 200;
  } catch {
    return false;
  }
};

export default api;
