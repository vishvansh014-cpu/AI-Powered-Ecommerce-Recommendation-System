import { BrowserRouter, Routes, Route } from 'react-router';
import Navbar from './component/Navbar';
import HomePage from './pages/HomePage';
import ProductsPage from './pages/ProductsPage';
import PersonalizedPage from './pages/PersonalizedPage';

function ComingSoon({ title }) {
  return (
    <div className="max-w-4xl mx-auto px-4 py-20 text-center">
      <h2 className="text-2xl font-bold text-slate-900">{title}</h2>
      <p className="text-slate-500 mt-2">Ready to build in the next step.</p>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col">
        <Navbar />
        <main className="flex-1">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/products" element={<ProductsPage />} />
            <Route path="/products/:productId" element={<ComingSoon title="Product Details Page" />} />
            <Route path="/personalized" element={<PersonalizedPage />} />
            <Route path="/sentiment" element={<ComingSoon title="Sentiment Analysis" />} />
            <Route path="/about" element={<ComingSoon title="About Page" />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}