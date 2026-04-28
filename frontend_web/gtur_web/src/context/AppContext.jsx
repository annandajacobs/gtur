/* eslint-disable react-hooks/set-state-in-effect */
import React, { createContext, useState, useEffect, useCallback } from "react";
import { getFavoritos, addFavorito, removeFavorito } from "../services/favoritos.service";
import { useNavigate } from "react-router-dom";
import { authService } from "../services/auth.service.js";
// import { getLocalById } from "../services/locais.service";
// import { categoriaMap } from "../constantes/categorias";

const AppContext = createContext();
export default AppContext;

export const AppProvider = ({ children }) => {
  const navigate = useNavigate();

  const [menuOpen, setMenuOpen] = useState(false);
  const [user, setUser] = useState(authService.getCurrentUser());

  const [favorites, setFavorites] = useState({
    Praias: [],
    "Passeios Culturais": [],
    Lazer: [],
  });

  const [favoritePlaces, setFavoritePlaces] = useState([]);
  const [isLoadingFavorites, setIsLoadingFavorites] = useState(false);

  const loadFavorites = useCallback(async () => {
    if (!user) {
      setFavorites({ Praias: [], "Passeios Culturais": [], Lazer: [] });
      return;
    }

    try {
      setIsLoadingFavorites(true);
      const data = await getFavoritos();
      const newFavorites = data.categorias || { Praias: [], "Passeios Culturais": [], Lazer: [] };
      setFavorites(newFavorites);
    } catch (err) {
      console.error("Erro ao carregar favoritos:", err);
      if (err.response?.status === 401) {
        authService.logout();
        setUser(null);
      }
    } finally {
      setIsLoadingFavorites(false);
    }
  }, [user]);

  useEffect(() => {
    loadFavorites();
  }, [loadFavorites]);

  const loadFavoritePlaces = useCallback(() => {
    try {
      const resultados = Object.values(favorites).flat();
      setFavoritePlaces(resultados);
    } catch (err) {
      console.error("Erro ao carregar lugares favoritos completos", err);
    }
  }, [favorites]);

  useEffect(() => {
    if (user) loadFavoritePlaces();
  }, [favorites, user, loadFavoritePlaces]);

  const toggleFavorite = async (lugar) => {
    if (!user) {
      localStorage.setItem("redirectAfterLogin", window.location.pathname);
      navigate("/login", { state: { message: "Você precisa estar logado!" } });
      return;
    }

    const categoria = lugar.categoria?.nome;
    const itemId = lugar.id;

    if (!categoria) {
      console.error("Categoria não encontrada para:", lugar);
      return;
    }

    try {
      const isFav = favorites[categoria]?.some(
        (fav) => fav.id === itemId
      );

      let newFavorites;

      if (isFav) {
        await removeFavorito(itemId);

        newFavorites = {
          ...favorites,
          [categoria]: favorites[categoria].filter(
            (fav) => fav.id !== itemId
          ),
        };
      } else {
        await addFavorito(itemId);

        newFavorites = {
          ...favorites,
          [categoria]: [...(favorites[categoria] || []), lugar],
        };
      }

      setFavorites(newFavorites);

    } catch (err) {
      console.error("Erro ao toggle favorito:", err);

      if (err.response?.status === 401) {
        authService.logout();
        setUser(null);
      }

      await loadFavorites();
    }
  };

  const isFavorite = (lugar) => {
    const categoria = lugar.categoria?.nome;
    const itemId = lugar.id;

    return categoria
      ? favorites[categoria]?.some(fav => fav.id === itemId)
      : false;
  };

  const logout = () => {
    authService.logout();
    setUser(null);
    setFavorites({ Praias: [], "Passeios Culturais": [], Lazer: [] });
    setFavoritePlaces([]);
  };

  return (
    <AppContext.Provider
      value={{
        user,
        setUser,
        favorites,
        favoritePlaces,
        isLoadingFavorites,
        toggleFavorite,
        isFavorite,
        loadFavorites,
        loadFavoritePlaces,
        logout,
        menuOpen,
        setMenuOpen,
      }}
    >
      {children}
    </AppContext.Provider>
  );
};
