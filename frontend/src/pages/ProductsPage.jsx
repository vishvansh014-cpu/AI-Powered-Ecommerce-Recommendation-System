import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router';
import { Search, SlidersHorizontal, Loader2, AlertCircle, Sparkles } from 'lucide-react';
import { fetchSampleIds, getContentRecommendations } from '../services/api';
import ProductCard from '../component/ProductCard';

export default function ProductsPage() {
  const navigate = useNavigate();

  const [products, setProducts] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedSeedId, setSelectedSeedId] = useState('');
  const [sampleIds, setSampleIds] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let isMounted = true;

    const loadCatalog = async () => {
      setLoading(true);
      setError('');
      try {
        // 1. Fetch real sample product IDs from the backend
        const sampleData = await fetchSampleIds();
        const ids = sampleData.sample_product_ids || [];
        if (!isMounted) return;

        setSampleIds(ids);

        if (ids.length > 0) {
          const seedId = ids[0];
          setSelectedSeedId(seedId);

          // 2. Fetch real content-based recommendations to expand the browseable catalog
          const recData = await getContentRecommendations(seedId, 8);
          if (!isMounted) return;

          const baseItems = ids.map((id) => ({ product_id: id }));
          const recItems = recData.recommendations || [];

          // Merge without duplicate product_ids
          const seen = new Set(baseItems.map((item) => item.product_id));
          const combined = [...baseItems];
          for (const item of recItems) {
            if (!seen.has(item.product_id)) {
              seen.add(item.product_id);
              combined.push(item);
            }
          }

          setProducts(combined);
        }
      } catch (err) {
        if (isMounted) {
          setError(
            err.response?.data?.error ||
              'Failed to load products from backend. Ensure Flask is running on port 5000.'
          );
        }
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    loadCatalog();
    return () => {
      isMounted = false;
    };
  }, []);

  // Load similar products when a user clicks a different seed Product ID pill
  const handleSelectSeed = async (seedId) => {
    setSelectedSeedId(seedId);
    setLoading(true);
    setError('');
    try {
      const recData = await getContentRecommendations(seedId, 8);
      const recs = recData.recommendations || [];
      setProducts([{ product_id: seedId }, ...recs]);
    } catch (err) {
      setError(err.response?.data?.error || `Could not fetch products for ${seedId}.`);
    } finally {
      setLoading(false);
    }
  };

  // Filter currently displayed cards as the user types
  const filteredProducts = products.filter((item) => {
    const query = searchQuery.trim().toLowerCase();
    if (!query) return true;
    const idMatch = String(item.product_id).toLowerCase().includes(query);
    const titleMatch = String(item.title || item.product_name || item.name || '')
      .toLowerCase()
      .includes(query);
    return idMatch || titleMatch;
  });

  // Allow jumping directly to any typed Product ID even if not in the initial 12 cards
  const handleDirectLookup = (e) => {
    e.preventDefault();
    const trimmed = searchQuery.trim();
    if (!trimmed) return;
    navigate(`/products/${encodeURIComponent(trimmed)}`);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* PAGE HEADER */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 border-b border-slate-200 pb-6">
        <div>
          <h1 className="text-3xl font-bold text-slate-900">Product Catalog</h1>
          <p className="text-slate-500 mt-1">
            Browse real catalog items or search any Product ID to view details and AI recommendations.
          </p>
        </div>

        {/* Direct Product Search Bar */}
        <form onSubmit={handleDirectLookup} className="flex w-full md:w-auto gap-2">
          <div className="relative flex-1 md:w-72">
            <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Filter or enter exact Product ID..."
              className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-white border border-slate-300 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>
          <button
            type="submit"
            className="px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold transition-colors cursor-pointer"
          >
            Open ID
          </button>
        </form>
      </div>

      {/* SEED CLUSTER FILTER BAR */}
      {sampleIds.length > 0 && (
        <div className="flex flex-wrap items-center gap-2 bg-white p-4 rounded-2xl border border-slate-200">
          <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 mr-2">
            <SlidersHorizontal className="w-3.5 h-3.5 text-indigo-600" />
            Explore Similar Cluster:
          </span>
          {sampleIds.map((id) => (
            <button
              key={id}
              type="button"
              onClick={() => handleSelectSeed(id)}
              className={`px-3 py-1.5 rounded-lg text-xs font-mono font-medium transition-colors cursor-pointer ${
                selectedSeedId === id
                  ? 'bg-indigo-600 text-white'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              {id}
            </button>
          ))}
        </div>
      )}

      {/* ERROR STATE */}
      {error && (
        <div className="flex items-start gap-3 p-4 rounded-xl bg-red-50 border border-red-200 text-red-700">
          <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" />
          <div>
            <p className="font-semibold">Error Loading Products</p>
            <p className="text-sm">{error}</p>
          </div>
        </div>
      )}

      {/* LOADING STATE */}
      {loading ? (
        <div className="flex flex-col items-center justify-center py-20 text-slate-500">
          <Loader2 className="w-8 h-8 animate-spin text-indigo-600 mb-3" />
          <p className="text-sm font-medium">Loading catalog products from ML backend...</p>
        </div>
      ) : filteredProducts.length === 0 ? (
        <div className="text-center py-16 bg-white rounded-2xl border border-slate-200 space-y-3">
          <p className="text-slate-700 font-semibold">
            No loaded cards match "{searchQuery}"
          </p>
          <p className="text-sm text-slate-500">
            Click below to query your backend directly for Product ID{' '}
            <span className="font-mono font-semibold">{searchQuery.trim()}</span>.
          </p>
          <button
            type="button"
            onClick={() => navigate(`/products/${encodeURIComponent(searchQuery.trim())}`)}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 cursor-pointer"
          >
            <Sparkles className="w-4 h-4" />
            Search Backend for "{searchQuery.trim()}"
          </button>
        </div>
      ) : (
        /* PRODUCT GRID */
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {filteredProducts.map((product) => (
            <ProductCard
              key={product.product_id}
              product={product}
              badgeLabel="Similarity"
            />
          ))}
        </div>
      )}
    </div>
  );
}