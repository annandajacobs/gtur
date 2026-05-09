/* eslint-disable react-hooks/set-state-in-effect */
import React, { createContext, useState, useEffect, useCallback, useMemo } from "react";
import {
  getFavoritosPasseios,
  addFavoritoPasseios,
  removeFavoritoPasseios,
} from "../services/favoritosPasseios.service.js";
import {
  getFavoritosLugares,
  addFavoritoLugar,
  removeFavoritoLugar,
} from "../services/favoritosLugares.service.js";
import { useNavigate } from "react-router-dom";
import { authService } from "../services/auth.service.js";
import { categoriaMap } from "../constantes/categorias.js";

const CATEGORIA_PASSEIOS = categoriaMap[4];
const CATEGORIAS_LUGARES = Object.values(categoriaMap).filter(
  (c) => c !== CATEGORIA_PASSEIOS
);
const EMPTY_FAVORITES = Object.values(categoriaMap).reduce(
  (acc, nome) => ({ ...acc, [nome]: [] }),
  {}
);

const AppContext = createContext();
export default AppContext;

export const AppProvider = ({ children }) => {
  const navigate = useNavigate();

  const [menuOpen, setMenuOpen] = useState(false);
  const [user, setUser] = useState(authService.getCurrentUser());

  const [favorites, setFavorites] = useState(EMPTY_FAVORITES);
  const [isLoadingFavorites, setIsLoadingFavorites] = useState(false);

  const loadFavorites = useCallback(async () => {
    if (!user) {
      setFavorites(EMPTY_FAVORITES);
      return;
    }

    try {
      setIsLoadingFavorites(true);

      const [lugaresFavoritos, passeiosFavoritos] = await Promise.all([
        getFavoritosLugares(),
        getFavoritosPasseios(),
      ]);

      const lugaresMap = new Map();
      lugaresFavoritos.forEach(fav => {
        if (fav.lugar && fav.lugar.id) {
          lugaresMap.set(fav.lugar.id, fav.lugar);
        }
      });
      const lugares = Array.from(lugaresMap.values());

      const passeiosMap = new Map();
      passeiosFavoritos.forEach(fav => {
        if (fav.passeio && fav.passeio.id) {
          passeiosMap.set(fav.passeio.id, fav.passeio);
        }
      });
      const passeios = Array.from(passeiosMap.values());

      const categorizados = { ...EMPTY_FAVORITES };

      lugares.forEach(lugar => {
        const categoria = lugar.categoria?.nome || lugar.categoria_nome;
        if (categoria && categorizados[categoria] !== undefined) {
          if (!categorizados[categoria].some(item => item.id === lugar.id)) {
            categorizados[categoria].push(lugar);
          }
        }
      });

      if (categorizados["Nossos Passeios"] !== undefined) {
        categorizados["Nossos Passeios"] = passeios;
      }

      setFavorites(categorizados);

    } catch (err) {
      console.error("Erro ao carregar favoritos:", err);
      if (err.response?.status === 401) {
        authService.logout();
        setUser(null);
        setFavorites(EMPTY_FAVORITES);
      }
    } finally {
      setIsLoadingFavorites(false);
    }
  }, [user]);

  useEffect(() => {
    loadFavorites();
  }, [loadFavorites]);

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

    const isPasseio = categoria === CATEGORIA_PASSEIOS;

    try {
      const isFav = favorites[categoria]?.some((fav) => fav.id === itemId);

      let newFavorites;

      if (isFav) {
        if (isPasseio) {
          await removeFavoritoPasseios(itemId);
        } else {
          await removeFavoritoLugar(itemId);
        }

        newFavorites = {
          ...favorites,
          [categoria]: favorites[categoria].filter((fav) => fav.id !== itemId),
        };
      } else {
        if (isPasseio) {
          await addFavoritoPasseios(itemId);
        } else {
          await addFavoritoLugar(itemId);
        }

        if (!favorites[categoria]?.some(fav => fav.id === itemId)) {
          newFavorites = {
            ...favorites,
            [categoria]: [...(favorites[categoria] || []), lugar],
          };
        } else {
          newFavorites = favorites;
        }
      }

      setFavorites(newFavorites);
    } catch (err) {
      console.error("Erro ao toggle favorito:", err);
      if (err.response?.status === 401) {
        authService.logout();
        setUser(null);
        setFavorites(EMPTY_FAVORITES);
      }
      await loadFavorites();
    }
  };

  const isFavorite = (lugar) => {
    if (!lugar) return false;
    
    const categoria = lugar.categoria?.nome;
    const itemId = lugar.id;

    return categoria && itemId
      ? favorites[categoria]?.some((fav) => fav.id === itemId) || false
      : false;
  };

  const logout = () => {
    authService.logout();
    setUser(null);
    setFavorites(EMPTY_FAVORITES);
    setMenuOpen(false);
  };

  const uniqueFavoritePlaces = useMemo(() => {
    const allPlaces = Object.values(favorites).flat();
    const uniqueMap = new Map();
    allPlaces.forEach(place => {
      if (place && place.id) {
        uniqueMap.set(place.id, place);
      }
    });
    return Array.from(uniqueMap.values());
  }, [favorites]);

  return (
    <AppContext.Provider
      value={{
        user,
        setUser,
        favorites,
        favoritePlaces: uniqueFavoritePlaces,
        isLoadingFavorites,
        toggleFavorite,
        isFavorite,
        loadFavorites,
        logout,
        menuOpen,
        setMenuOpen,
      }}
    >
      {children}
    </AppContext.Provider>
  );
};