/* eslint-disable react-hooks/set-state-in-effect */
import React, { createContext, useState, useEffect, useCallback, useMemo } from "react";
import { getFavoritos, addFavorito, removeFavorito } from "../services/favoritos.service.js";
import { useNavigate } from "react-router-dom";
import { authService } from "../services/auth.service.js";
import Cookies from "js-cookie";

const AppContext = createContext();

export const AppProvider = ({ children }) => {
  const navigate = useNavigate();
  const [user, setUser] = useState(authService.getCurrentUser());
  const [favoritesData, setFavoritesData] = useState({ lugares: [], passeios: [] });
  const [isLoadingFavorites, setIsLoadingFavorites] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);

  /* Sincroniza estado se a sessão pública expirar em background */
  useEffect(() => {
    const authenticated = Cookies.get("is_authenticated") === "true";
    if (!authenticated && user) {
      setUser(null);
      setFavoritesData({ lugares: [], passeios: [] });
    }
  }, [user]);

  const loadFavorites = useCallback(async () => {
    if (!user) {
      setFavoritesData({ lugares: [], passeios: [] });
      return;
    }
    try {
      setIsLoadingFavorites(true);
      const data = await getFavoritos();
      setFavoritesData(data);
    } catch (err) {
      console.error("Erro ao carregar favoritos:", err);
    } finally {
      setIsLoadingFavorites(false);
    }
  }, [user]);

  useEffect(() => {
    loadFavorites();
  }, [loadFavorites]);

  const favoritePlaces = useMemo(() => {
    const uniqueMap = new Map();

    (favoritesData.lugares || []).forEach(f => {
      const item = f.lugar || f;
      if (item && item.id) uniqueMap.set(`lugar-${item.id}`, { ...item, isPasseio: false });
    });

    (favoritesData.passeios || []).forEach(f => {
      const item = f.passeio || f;
      if (item && item.id) uniqueMap.set(`passeio-${item.id}`, { ...item, isPasseio: true });
    });

    return Array.from(uniqueMap.values());
  }, [favoritesData]);

  const isFavorite = (item) => {
    if (!item) return false;
    const tipo = (item.preco !== undefined || item.isPasseio) ? 'passeio' : 'lugar';
    const list = tipo === 'passeio' ? favoritesData.passeios : favoritesData.lugares;
    
    return list.some(fav => {
      const favId = tipo === 'passeio' 
        ? (fav.passeio_id || fav.passeio?.id || fav.id) 
        : (fav.lugar_id || fav.lugar?.id || fav.id);
      return Number(favId) === Number(item.id);
    });
  };

  const toggleFavorite = async (item) => {
    if (!user) {
      localStorage.setItem("redirectAfterLogin", window.location.pathname);
      navigate("/login", { 
        state: { message: "Você precisa estar logado para favoritar este item!" } 
      });
      return;
    }

    const tipo = (item.preco !== undefined || item.isPasseio) ? 'passeio' : 'lugar';
    const favorited = isFavorite(item);

    try {
      if (favorited) {
        await removeFavorito(item.id, tipo);
        setFavoritesData(prev => ({
          ...prev,
          [tipo === 'passeio' ? 'passeios' : 'lugares']: prev[tipo === 'passeio' ? 'passeios' : 'lugares'].filter(fav => {
            const favId = tipo === 'passeio' ? (fav.passeio_id || fav.passeio?.id || fav.id) : (fav.lugar_id || fav.lugar?.id || fav.id);
            return Number(favId) !== Number(item.id);
          })
        }));
      } else {
        await addFavorito(item.id, tipo);
        await loadFavorites();
      }
    } catch (err) {
      console.error("Erro no toggle:", err);
    }
  };

  const logout = () => {
    authService.logout();
    setUser(null);
    setFavoritesData({ lugares: [], passeios: [] });
    setMenuOpen(false);
    navigate("/login");
  };

  return (
    <AppContext.Provider value={{
      user, setUser, favoritePlaces, isLoadingFavorites,
      loadFavorites, isFavorite, toggleFavorite, logout,
      menuOpen, setMenuOpen
    }}>
      {children}
    </AppContext.Provider>
  );
};

export default AppContext;