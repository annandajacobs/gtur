import { api } from "../services/api.js";

const getToken = () => localStorage.getItem("token");

export const getFavoritos = async () => {
  try {
    const token = getToken();
    // Ajustado para o prefixo de interacoes
    const response = await api.get("/api/interacoes/favoritos-lugar/", {
      headers: { Authorization: `Bearer ${token}` },
    });
    return response.data;
  } catch (error) {
    console.error("Erro ao carregar favoritos:", error);
    throw error;
  }
};

export const addFavorito = async (lugarId) => {
  try {
    const token = getToken();
    // Ajustado para o prefixo de interacoes
    const response = await api.post(
      "/api/interacoes/favoritos-lugar/",
      { lugar_id: lugarId },
      { headers: { Authorization: `Bearer ${token}` } }
    );
    return response.data;
  } catch (error) {
    console.error("Erro ao adicionar favorito:", error);
    throw error;
  }
};

export const removeFavorito = async (lugarId) => {
  try {
    const token = getToken();
    // Ajustado para o prefixo de interacoes
    const response = await api.delete("/api/interacoes/favoritos-lugar/remover/", {
      headers: { Authorization: `Bearer ${token}` },
      data: { lugar_id: lugarId }
    });
    return response.data;
  } catch (error) {
    console.error("Erro ao remover favorito:", error);
    throw error;
  }
};