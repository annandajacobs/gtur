import { api } from "../services/api.js";

const getToken = () => localStorage.getItem("token");

export const getFavoritos = async () => {
  try {
    const token = getToken();
    const [lugares, passeios] = await Promise.all([
      api.get("/api/interacoes/favoritos/lugares/", {
        headers: { Authorization: `Bearer ${token}` },
      }),
      api.get("/api/interacoes/favoritos/passeios/", {
        headers: { Authorization: `Bearer ${token}` },
      })
    ]);
    return {
      lugares: lugares.data || [],
      passeios: passeios.data || []
    };
  } catch (error) {
    console.error("Erro ao carregar favoritos:", error);
    throw error;
  }
};

export const addFavorito = async (id, tipo = 'lugar') => {
  try {
    const token = getToken();
    // Rota corrigida: /favoritos/lugares/ID/adicionar/
    const endpoint = tipo === 'passeio' 
      ? `/api/interacoes/favoritos/passeios/${id}/adicionar/` 
      : `/api/interacoes/favoritos/lugares/${id}/adicionar/`;
    
    const response = await api.post(endpoint, {}, {
      headers: { Authorization: `Bearer ${token}` }
    });
    return response.data;
  } catch (error) {
    console.error(`Erro ao adicionar favorito (${tipo}):`, error);
    throw error;
  }
};

export const removeFavorito = async (id, tipo = 'lugar') => {
  try {
    const token = getToken();
    // Rota corrigida: /favoritos/lugares/ID/remover/
    const endpoint = tipo === 'passeio' 
      ? `/api/interacoes/favoritos/passeios/${id}/remover/` 
      : `/api/interacoes/favoritos/lugares/${id}/remover/`;

    const response = await api.delete(endpoint, {
      headers: { Authorization: `Bearer ${token}` }
    });
    return response.data;
  } catch (error) {
    console.error(`Erro ao remover favorito (${tipo}):`, error);
    throw error;
  }
};