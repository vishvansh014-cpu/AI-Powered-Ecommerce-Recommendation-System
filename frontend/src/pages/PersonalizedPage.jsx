import { useEffect, useState } from 'react';
import { UserCheck, UserPlus, Sparkles, Loader2, AlertCircle, ShoppingBag } from 'lucide-react';
import {
  fetchSampleIds,
  fetchUserHistory,
  getCollaborativeRecommendations,
  getHybridRecommendations,
} from '../services/api';
import ProductCard from '../component/ProductCard';

export default function PersonalizedPage() {
  const [sampleUsers, setSampleUsers] = useState([]);
  const [sampleProducts, setSampleProducts] = useState([]);

  const [userId, setUserId] = useState('');
  const [seedProductId, setSeedProductId] = useState('');
  const [interestQuery, setInterestQuery] = useState('');
  const [mode, setMode] = useState('hybrid');

  const [isExternalUser, setIsExternalUser] = useState(false);
  const [statusMessage, setStatusMessage] = useState('');
  const [pastPurchases, setPastPurchases] = useState([]);
  const [recommendations, setRecommendations] = useState([]);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    const initSamples = async () => {
      try {
        const data = await fetchSampleIds();
        const users = data.sample_user_ids || [];
        const prods = data.sample_product_ids || [];
        setSampleUsers(users);
        setSampleProducts(prods);

        if (users.length > 0) {
          setUserId(users[0]);
          if (prods.length > 0) setSeedProductId(prods[0]);
        }
      } catch (err) {
        setError('Could not connect to Flask backend on http://127.0.0.1:5000.');
      }
    };
    initSamples();
  }, []);

  const handleGenerate = async (e) => {
    if (e) e.preventDefault();
    const trimmedUser = userId.trim();
    if (!trimmedUser) {
      setError('Please enter or select a User ID.');
      return;
    }

    setLoading(true);
    setError('');
    setStatusMessage('');

    try {
      // 1. Check user history / whether user is external
      const historyData = await fetchUserHistory(trimmedUser);
      setIsExternalUser(Boolean(historyData.is_external_user));
      setPastPurchases(historyData.past_purchases || []);

      // 2. Fetch recommendations
      let recResponse;
      if (mode === 'collaborative') {
        recResponse = await getCollaborativeRecommendations(trimmedUser, 6);
      } else {
        recResponse = await getHybridRecommendations({
          userId: trimmedUser,
          productId: seedProductId.trim() || null,
          interestQuery: interestQuery.trim() || null,
          topN: 6,
          cfWeight: 0.5,
        });
      }

      setRecommendations(recResponse.recommendations || []);
      if (recResponse.message) {
        setStatusMessage(recResponse.message);
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to generate recommendations.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      <div className="border-b border-slate-200 pb-6">
        <h1 className="text-3xl font-bold text-slate-900">Personalized Product Recommendations</h1>
        <p className="text-slate-500 mt-1">
          Select an existing dataset User ID or type any <strong>external User ID</strong> to test
          cold-start recommendations.
        </p>
      </div>

      {/* CONTROLS FORM */}
      <form
        onSubmit={handleGenerate}
        className="bg-white p-6 rounded-2xl border border-slate-200 shadow-xs space-y-5"
      >
        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
          {/* User ID Input with Datalist */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1.5">
              User ID (Dataset or External)
            </label>
            <input
              type="text"
              list="dataset-user-ids"
              value={userId}
              onChange={(e) => setUserId(e.target.value)}
              placeholder="Select or type any external User ID..."
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
            <datalist id="dataset-user-ids">
              {sampleUsers.map((uid) => (
                <option key={uid} value={uid} />
              ))}
            </datalist>
            <div className="flex flex-wrap gap-1.5 mt-2">
              <button
                type="button"
                onClick={() => setUserId('EXTERNAL_GUEST_2026')}
                className="text-xs px-2 py-1 rounded-md bg-amber-50 text-amber-700 border border-amber-200 hover:bg-amber-100 cursor-pointer"
              >
                + Try External ID
              </button>
              {sampleUsers.slice(0, 2).map((uid) => (
                <button
                  key={uid}
                  type="button"
                  onClick={() => setUserId(uid)}
                  className="text-xs px-2 py-1 rounded-md bg-slate-100 text-slate-700 hover:bg-slate-200 font-mono truncate max-w-[140px] cursor-pointer"
                >
                  {uid}
                </button>
              ))}
            </div>
          </div>

          {/* Algorithm Mode */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1.5">
              Algorithm Mode
            </label>
            <select
              value={mode}
              onChange={(e) => setMode(e.target.value)}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
            >
              <option value="hybrid">Hybrid (Content + Collaborative)</option>
              <option value="collaborative">Collaborative Filtering (KNN / Popularity Fallback)</option>
            </select>
          </div>

          {/* Optional Seed Product ID for Hybrid */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1.5">
              Seed Product ID (Optional for Hybrid)
            </label>
            <input
              type="text"
              list="dataset-product-ids"
              value={seedProductId}
              onChange={(e) => setSeedProductId(e.target.value)}
              placeholder="e.g., 0615638309"
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
            <datalist id="dataset-product-ids">
              {sampleProducts.map((pid) => (
                <option key={pid} value={pid} />
              ))}
            </datalist>
          </div>
        </div>

        {/* External User Interest Query Input */}
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pt-2 border-t border-slate-100">
          <div className="flex-1">
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Interest Keyword (Optional — helps personalize external users without history)
            </label>
            <input
              type="text"
              value={interestQuery}
              onChange={(e) => setInterestQuery(e.target.value)}
              placeholder="e.g., kitchen curtain, coffee maker, blender..."
              className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="inline-flex items-center justify-center gap-2 px-6 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold transition-colors cursor-pointer disabled:opacity-60"
          >
            {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
            Get Recommendations
          </button>
        </div>
      </form>

      {/* ERROR BANNER */}
      {error && (
        <div className="flex items-start gap-3 p-4 rounded-xl bg-red-50 border border-red-200 text-red-700">
          <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" />
          <p className="text-sm font-medium">{error}</p>
        </div>
      )}

      {/* USER STATUS & PAST PURCHASES */}
      {!loading && userId && (
        <div className="bg-white p-6 rounded-2xl border border-slate-200 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              {isExternalUser ? (
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-amber-100 text-amber-800">
                  <UserPlus className="w-3.5 h-3.5" />
                  External User (Not in Dataset)
                </span>
              ) : (
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800">
                  <UserCheck className="w-3.5 h-3.5" />
                  Dataset User ({pastPurchases.length} Past Purchases)
                </span>
              )}
              <span className="font-mono text-sm text-slate-600">{userId}</span>
            </div>
          </div>

          {statusMessage && (
            <p className="text-sm text-amber-800 bg-amber-50 border border-amber-200 px-3.5 py-2 rounded-xl">
              {statusMessage}
            </p>
          )}

          {pastPurchases.length > 0 && (
            <div className="space-y-2">
              <h3 className="text-sm font-semibold text-slate-700 flex items-center gap-1.5">
                <ShoppingBag className="w-4 h-4 text-indigo-600" />
                User&apos;s Past Purchases
              </h3>
              <ul className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs text-slate-600">
                {pastPurchases.map((item) => (
                  <li
                    key={item.product_id}
                    className="p-2.5 rounded-lg bg-slate-50 border border-slate-200 flex justify-between gap-2"
                  >
                    <span className="truncate font-medium text-slate-800">
                      {item.title || item.product_id}
                    </span>
                    <span className="font-mono text-slate-400 shrink-0">{item.product_id}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* RECOMMENDATIONS GRID */}
      {recommendations.length > 0 && (
        <section className="space-y-4">
          <h2 className="text-2xl font-bold text-slate-900">Recommended For You</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {recommendations.map((item) => (
              <ProductCard
                key={item.product_id}
                product={item}
                badgeLabel={mode === 'hybrid' ? 'Hybrid' : 'Match'}
              />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}