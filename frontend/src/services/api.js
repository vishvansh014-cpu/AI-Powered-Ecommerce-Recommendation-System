import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:5000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15000,
});

export const fetchSampleIds = async () => {
  const response = await apiClient.get('/api/sample-ids');
  return response.data;
};

export const fetchUserHistory = async (userId) => {
  const response = await apiClient.get(`/api/user/${encodeURIComponent(userId)}/history`);
  return response.data;
};

export const analyzeSentiment = async (reviewText) => {
  const response = await apiClient.post('/api/sentiment', {
    review: reviewText,
  });
  return response.data;
};

export const getContentRecommendations = async (productId, topN = 6) => {
  const response = await apiClient.get(
    `/api/recommend/content/${encodeURIComponent(productId)}`,
    { params: { top_n: topN } }
  );
  return response.data;
};

export const getCollaborativeRecommendations = async (userId, topN = 6) => {
  const response = await apiClient.get(
    `/api/recommend/collaborative/${encodeURIComponent(userId)}`,
    { params: { top_n: topN } }
  );
  return response.data;
};

export const getHybridRecommendations = async ({
  userId,
  productId,
  interestQuery,
  topN = 6,
  cfWeight = 0.5,
}) => {
  const response = await apiClient.post('/api/recommend/hybrid', {
    user_id: userId || null,
    product_id: productId || null,
    interest_query: interestQuery || null,
    top_n: topN,
    cf_weight: cfWeight,
  });
  return response.data;
};