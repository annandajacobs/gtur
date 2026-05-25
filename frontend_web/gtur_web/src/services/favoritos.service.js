import { api } from "../services/api.js";

export const getFavoritos = async () => {
  try {
    // CORREÇÃO: Removidos os cabeçalhos manuais 'Authorization'. 
    // Com 'withCredentials: true' configurado na instância 'api', o navegador anexa o cookie automaticamente.
    const [lugares, passeios] = await Promise.all([
      api.get("/api/interacoes/favoritos/lugares/"),
      api.get("/api/interacoes/favoritos/passeios/")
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
    const endpoint = tipo === 'passeio' 
      ? `/api/interacoes/favoritos/passeios/${id}/adicionar/` 
      : `/api/interacoes/favoritos/lugares/${id}/adicionar/`;
    
    // CORREÇÃO: Chamada limpa baseada estritamente em sessões HttpOnly
    const response = await api.post(endpoint, {});
    return response.data;
  } catch (error) {
    console.error(`Erro ao adicionar favorito (${tipo}):`, error);
    throw error;
  }
};

export const removeFavorito = async (id, tipo = 'lugar') => {
  try {
    const endpoint = tipo === 'passeio' 
      ? `/api/interacoes/favoritos/passeios/${id}/remover/` 
      : `/api/interacoes/favoritos/lugares/${id}/remover/`;

    // CORREÇÃO: Chamada limpa baseada estritamente em sessões HttpOnly
    const response = await api.delete(endpoint);
    return response.data;
  } catch (error) {
    console.error(`Erro ao remover favorito (${tipo}):`, error);
    throw error;
  }
};