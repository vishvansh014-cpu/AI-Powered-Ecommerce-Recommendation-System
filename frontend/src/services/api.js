import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:5000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15000,
});

// Helper to fetch real sample product_ids and user_ids from your backend
export const fetchSampleIds = async () => {
  const response = await apiClient.get('/api/sample-ids');
  return response.data;
};

// 1. POST /api/sentiment
export const analyzeSentiment = async (reviewText) => {
  const response = await apiClient.post('/api/sentiment', {
    review: reviewText,
  });
  return response.data;
};

// 2. GET /api/recommend/content/<product_id>
export const getContentRecommendations = async (productId, topN = 6) => {
  const response = await apiClient.get(
    `/api/recommend/content/${encodeURIComponent(productId)}`,
    { params: { top_n: topN } }
  );
  return response.data;
};

// 3. GET /api/recommend/collaborative/<user_id>
export const getCollaborativeRecommendations = async (userId, topN = 6) => {
  const response = await apiClient.get(
    `/api/recommend/collaborative/${encodeURIComponent(userId)}`,
    { params: { top_n: topN } }
  );
  return response.data;
};

// 4. POST /api/recommend/hybrid
export const getHybridRecommendations = async ({
  userId,
  productId,
  topN = 6,
  cfWeight = 0.5,
}) => {
  const response = await apiClient.post('/api/recommend/hybrid', {
    user_id: userId || null,
    product_id: productId || null,
    top_n: topN,
    cf_weight: cfWeight,
  });
  return response.data;
};