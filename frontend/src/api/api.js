import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Topics
export const getTopics = (status = null) => {
  const params = status ? { status } : {};
  return api.get('/topics', { params });
};

export const getTopic = (id) => api.get(`/topics/${id}`);
export const createTopic = (data) => api.post('/topics', data);
export const updateTopic = (id, data) => api.put(`/topics/${id}`, data);
export const deleteTopic = (id) => api.delete(`/topics/${id}`);

// AI Generation
export const generateContent = (topicId, providers = null) => 
  api.post('/generate', { topic_id: topicId, providers });

export const batchGenerate = (topicIds, providers = null) => 
  api.post('/generate/batch', { topic_ids: topicIds, providers });

// AI Responses
export const getResponses = (topicId) => api.get(`/responses/${topicId}`);
export const rateResponse = (responseId, rating) => 
  api.put('/responses/rate', { response_id: responseId, rating });

// Selected Articles
export const getArticles = (status = null) => {
  const params = status ? { status } : {};
  return api.get('/articles', { params });
};

export const getArticle = (id) => api.get(`/articles/${id}`);
export const createArticle = (data) => api.post('/articles', data);
export const updateArticle = (id, data) => api.put(`/articles/${id}`, data);

// Publishing
export const publishArticle = (articleId, platform) => 
  api.post(`/publish/${articleId}/${platform}`);

export const batchPublish = (articleIds, platforms) => 
  api.post('/publish/batch', { article_ids: articleIds, platforms });

// Publications
export const getPublications = (platform = null, status = null) => {
  const params = {};
  if (platform) params.platform = platform;
  if (status) params.status = status;
  return api.get('/publications', { params });
};

// Dashboard
export const getDashboardStats = () => api.get('/stats');

export default api;
