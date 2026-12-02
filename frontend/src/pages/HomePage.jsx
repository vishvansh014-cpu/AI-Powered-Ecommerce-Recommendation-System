import { useEffect, useState } from 'react';
import { useNavigate, Link } from 'react-router';
import { Search, Sparkles, AlertCircle, Loader2, ArrowRight } from 'lucide-react';
import { fetchSampleIds, getContentRecommendations } from '../services/api';
import ProductCard from '../component/ProductCard';

export default function HomePage() {
  const navigate = useNavigate();

  const [searchQuery, setSearchQuery] = useState('');
  const [featuredIds, setFeaturedIds] = useState([]);
  const [recommendedProducts, setRecommendedProducts] = useState([]);
  const [seedProductId, setSeedProductId] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let isMounted = true;

    const loadHomeData = async () => {
      setLoading(true);
      setError('');
      try {
        // 1. Fetch real product IDs from your backend dataset
        const sampleData = await fetchSampleIds();
        const productIds = sampleData.sample_product_ids || [];

        if (!isMounted) return;
        setFeaturedIds(productIds);

        // 2. Fetch real content-based recommendations for the first featured product
        if (productIds.length > 0) {
          const firstId = productIds[0];
          setSeedProductId(firstId);
          const recData = await getContentRecommendations(firstId, 4);
          if (isMounted) {
            setRecommendedProducts(recData.recommendations || []);
          }
        }
      } catch (err) {
        if (isMounted) {
          setError(
            err.response?.data?.error ||
              'Could not connect to Flask backend at http://127.0.0.1:5000. Make sure app.py is running.'
          );
        }
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    loadHomeData();
    return () => {
      isMounted = false;
    };
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    const trimmed = searchQuery.trim();
    if (!trimmed) return;
    navigate(`/products/${encodeURIComponent(trimmed)}`);
  };

  return (
    <div className="space-y-12 pb-16">
      {/* HERO & SEARCH SECTION */}
      <section className="bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 text-white py-16 px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto text-center space-y-6">
          <span className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-semibold bg-indigo-500/20 text-indigo-200 border border-indigo-400/30">
            <Sparkles className="w-3.5 h-3.5" />
            Powered by TF-IDF, Cosine Similarity, KNN & Logistic Regression
          </span>

          <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight leading-tight">
            Smarter Product Discovery with Real-Time Machine Learning
          </h1>

          <p className="text-slate-300 text-base sm:text-lg max-w-2xl mx-auto">
            Search any catalog Product ID to inspect item details, explore content-based and
            collaborative recommendations, or analyze customer review sentiment.
          </p>

          {/* Product Search Bar */}
          <form
            onSubmit={handleSearch}
            className="max-w-xl mx-auto flex flex-col sm:flex-row gap-3 pt-2"
          >
            <div className="relative flex-1">
              <Search className="w-5 h-5 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Enter Product ID (e.g., 0615638309)..."
                className="w-full pl-11 pr-4 py-3.5 rounded-xl bg-white text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-400"
              />
            </div>
            <button
              type="submit"
              className="px-6 py-3.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 font-semibold text-white transition-colors cursor-pointer"
            >
              Search Product
            </button>
          </form>

          {/* Quick Sample ID Chips */}
          {featuredIds.length > 0 && (
            <div className="flex flex-wrap items-center justify-center gap-2 text-xs text-slate-300 pt-1">
              <span>Try sample IDs:</span>
              {featuredIds.slice(0, 4).map((id) => (
                <button
                  key={id}
                  type="button"
                  onClick={() => navigate(`/products/${encodeURIComponent(id)}`)}
                  className="px-2.5 py-1 rounded-md bg-white/10 hover:bg-white/20 font-mono text-indigo-200 transition-colors cursor-pointer"
                >
                  {id}
                </button>
              ))}
            </div>
          )}
        </div>
      </section>

      {/* MAIN CONTENT CONTAINER */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-14">
        {/* ERROR BANNER */}
        {error && (
          <div className="flex items-start gap-3 p-4 rounded-xl bg-red-50 border border-red-200 text-red-700">
            <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" />
            <div>
              <p className="font-semibold">Backend Connection Error</p>
              <p className="text-sm">{error}</p>
            </div>
          </div>
        )}

        {/* LOADING SPINNER */}
        {loading ? (
          <div className="flex flex-col items-center justify-center py-16 text-slate-500">
            <Loader2 className="w-8 h-8 animate-spin text-indigo-600 mb-3" />
            <p className="text-sm font-medium">Fetching real products and ML recommendations...</p>
          </div>
        ) : (
          <>
            {/* FEATURED PRODUCTS SECTION */}
            <section className="space-y-5">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-2xl font-bold text-slate-900">Featured Catalog Products</h2>
                  <p className="text-sm text-slate-500">
                    Real items loaded directly from your trained dataset
                  </p>
                </div>
                <Link
                  to="/products"
                  className="inline-flex items-center gap-1 text-sm font-semibold text-indigo-600 hover:text-indigo-700"
                >
                  Browse All <ArrowRight className="w-4 h-4" />
                </Link>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
                {featuredIds.slice(0, 4).map((id) => (
                  <ProductCard key={id} product={{ product_id: id }} />
                ))}
              </div>
            </section>

            {/* RECOMMENDED PRODUCTS SECTION */}
            <section className="space-y-5">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div>
                  <h2 className="text-2xl font-bold text-slate-900">
                    Recommended Products (Content-Based)
                  </h2>
                  <p className="text-sm text-slate-500">
                    Top TF-IDF + Cosine Similarity matches for{' '}
                    <span className="font-mono font-semibold text-slate-700">{seedProductId}</span>
                  </p>
                </div>
                <Link
                  to="/personalized"
                  className="inline-flex items-center gap-1 text-sm font-semibold text-indigo-600 hover:text-indigo-700"
                >
                  Try Personalized Hybrid <ArrowRight className="w-4 h-4" />
                </Link>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
                {recommendedProducts.map((item) => (
                  <ProductCard
                    key={item.product_id}
                    product={item}
                    badgeLabel="Similarity"
                  />
                ))}
              </div>
            </section>
          </>
        )}
      </div>
    </div>
  );
}