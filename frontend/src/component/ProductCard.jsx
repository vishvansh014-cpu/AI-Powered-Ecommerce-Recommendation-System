import { useState } from 'react';
import { Link } from 'react-router';
import { Package, ArrowUpRight, Sparkles } from 'lucide-react';

export default function ProductCard({ product, badgeLabel }) {
  const [imgError, setImgError] = useState(false);

  const id = product.product_id;
  const title =
    product.title ||
    product.product_name ||
    product.name ||
    `Catalog Item (${id})`;

  const score =
    product.hybrid_score ??
    product.similarity_score ??
    product.cf_score ??
    null;

  const imageUrl = product.image_url || product.image || product.imUrl;

  return (
    <div className="group bg-white rounded-2xl border border-slate-200 p-5 shadow-xs hover:shadow-md hover:border-indigo-300 transition-all flex flex-col justify-between">
      <div>
        {/* Top Row: Thumbnail or Fallback Icon + Optional Score Badge */}
        <div className="flex items-start justify-between gap-2 mb-4">
          <div className="w-14 h-14 rounded-xl bg-slate-100 group-hover:bg-indigo-50 flex items-center justify-center text-slate-600 group-hover:text-indigo-600 transition-colors overflow-hidden shrink-0">
            {imageUrl && !imgError ? (
              <img
                src={imageUrl}
                alt={title}
                onError={() => setImgError(true)}
                className="w-full h-full object-contain p-1"
              />
            ) : (
              <Package className="w-6 h-6" />
            )}
          </div>

          {score !== null && (
            <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
              <Sparkles className="w-3 h-3" />
              {badgeLabel || 'Score'}: {Number(score).toFixed(3)}
            </span>
          )}
        </div>

        {/* Product ID & Title */}
        <p className="text-xs font-mono text-slate-500 mb-1">ASIN / ID: {id}</p>
        <h3
          className="font-semibold text-slate-900 line-clamp-2 mb-2 group-hover:text-indigo-600 transition-colors"
          title={title}
        >
          {title}
        </h3>

        {/* Optional Metadata if present in backend response */}
        {product.category && (
          <p className="text-xs text-slate-500 mb-2">Category: {product.category}</p>
        )}
        {product.price && (
          <p className="text-base font-bold text-slate-900">
            {String(product.price).startsWith('$') ? product.price : `$${product.price}`}
          </p>
        )}
      </div>

      {/* Action Link to Product Details Page */}
      <div className="mt-5 pt-4 border-t border-slate-100">
        <Link
          to={`/products/${encodeURIComponent(id)}`}
          className="w-full inline-flex items-center justify-center gap-1.5 px-4 py-2 rounded-xl text-sm font-medium bg-slate-900 text-white hover:bg-indigo-600 transition-colors"
        >
          View Details & Similar
          <ArrowUpRight className="w-4 h-4" />
        </Link>
      </div>
    </div>
  );
}