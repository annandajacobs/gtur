import "./App.css"; 
import Header from "./components/layout/Header";
import HomePage from "./pages/HomePage";
import FavoritesPage from "./pages/FavoritesPage";
import DetailsPage from "./pages/LugaresDetailsPage";
import PasseioDetailPage from "./pages/PasseiosDetailsPage";
import { AppProvider } from "./context/AppContext";
import { BrowserRouter, Routes, Route, useLocation } from "react-router-dom";
import MapPage from "./pages/MapPage";
import ProfilePage from "./pages/ProfilePage";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import Footer from "./components/layout/Footer/Footer";
import ComboDetailsPage from './pages/ComboDetailsPage';
import ForgotPasswordPage from './pages/ForgotPasswordPage';
import ResetPasswordConfirmPage from './pages/ResetPasswordConfirmPage';
import SugestaoPage from './pages/SugestaoPage';
import ReservaPage from './pages/ReservaPage';

function AppLayout() {
  const location = useLocation();
  const showFooter = location.pathname === "/";

  return (
    <>
      <Header />
      <div className="app-container">
        <Routes>
          <Route path="/" element={<HomePage />} />
            <Route path="/mapa" element={<MapPage />} />
            <Route path="/detalhes/:id" element={<DetailsPage />} />
            <Route path="/passeios/:id" element={<PasseioDetailPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/cadastro" element={<RegisterPage />} />
            <Route path="/perfil" element={<ProfilePage />} />
            <Route path="/favoritos" element={<FavoritesPage />} />
            <Route path="/detalhes-combo/:id" element={<ComboDetailsPage />} />
            <Route path="/recuperar-senha" element={<ForgotPasswordPage />} />
            <Route path="/api/auth/password-reset-confirm/:uid/:token" element={<ResetPasswordConfirmPage />} />
            <Route path="/sugestao" element={<SugestaoPage />} />
            <Route path="/reservar/:id" element={<ReservaPage />} />
        </Routes>
      </div>
      {showFooter && <Footer />}
    </>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AppProvider>
        <AppLayout />
      </AppProvider>
    </BrowserRouter>
  );
}
