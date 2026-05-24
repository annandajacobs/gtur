import React, { useContext, useEffect, useState } from 'react';
import { Heart, Sparkles, Loader2, MapPin, Compass } from 'lucide-react';
import { useNavigate } from "react-router-dom";
import AppContext from '../context/AppContext';
import PageTitle from '../components/common/PageTitle';
import "../styles/favorites.css";
import FavoriteCard from '../components/common/FavoriteCard';

const TABS = [
  { key: 'lugares', label: 'Lugares', icon: MapPin },
  { key: 'passeios', label: 'Passeios', icon: Compass },
];

const FavoritesPage = () => {
  const { favoritePlaces, favoritePasseios, user, loadFavorites, isLoadingFavorites } = useContext(AppContext);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('lugares');
  const navigate = useNavigate();

  useEffect(() => {
    if (!user) {
      navigate('/login', {
        state: { message: 'Você precisa estar logado para ver seus favoritos!' }
      });
      return;
    }

    const fetchFavorites = async () => {
      try {
        setLoading(true);
        await loadFavorites();
      } catch (error) {
        console.error('Erro ao carregar favoritos:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchFavorites();
  }, [user, navigate, loadFavorites]);

  const currentList = activeTab === 'lugares' ? favoritePlaces : favoritePasseios;
  const totalFavoritos = (favoritePlaces?.length || 0) + (favoritePasseios?.length || 0);

  if (loading || isLoadingFavorites) {
    return (
      <div className="favorites-page">
        <PageTitle title="Meus Favoritos" icon={Heart} />
        <div className="loading-container">
          <Loader2 className="loading-icon" size={48} />
          <p className="loading-text">Carregando favoritos...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="favorites-page">
      <PageTitle title="Meus Favoritos" icon={Heart} />

      {totalFavoritos === 0 ? (
        <div className="empty-state">
          <div className="empty-icon-wrapper">
            <Heart size={80} className="empty-icon" />
            <Sparkles size={32} className="sparkle-icon" />
          </div>
          <h2 className="empty-title">Nenhum favorito ainda</h2>
          <p className="empty-description">
            Comece a explorar Maceió e salve seus lugares e passeios favoritos!
          </p>
          <button onClick={() => navigate("/")} className="explore-btn">
            <Sparkles size={20} />
            Explorar Lugares
          </button>
        </div>
      ) : (
        <>

          <div className="favorites-tabs">
            {TABS.map(({ key, label, icon: Icon }) => {
              const count = key === 'lugares' ? favoritePlaces?.length : favoritePasseios?.length;
              return (
                <button
                  key={key}
                  className={`favorites-tab ${activeTab === key ? 'active' : ''}`}
                  onClick={() => setActiveTab(key)}
                >
                  <Icon size={18} />
                  {label}
                  <span className="tab-badge">{count || 0}</span>
                </button>
              );
            })}
          </div>

          {currentList?.length === 0 ? (
            <div className="empty-state empty-state--tab">
              <Heart size={48} className="empty-icon" />
              <p className="empty-description">
                Nenhum {activeTab === 'lugares' ? 'lugar' : 'passeio'} favorito ainda.
              </p>
            </div>
          ) : (
            <div className="favorites-grid">
              {currentList.map((item) => (
                <FavoriteCard key={item.id} lugar={item} tipo={activeTab === 'passeios' ? 'passeio' : 'lugar'} />
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default FavoritesPage;