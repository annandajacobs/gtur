import { api } from "../services/api.js";

export const getCategorias = async () => {
  const res = await api.get("/api/turismo/categorias/");
  return res.data;
};

export const getLocais = async () => {
  const res = await api.get("/api/turismo/lugares/");
  return res.data;
};

export const getLugaresByCategoria = async (id) => {
  const res = await api.get(`/api/turismo/lugares/categoria/${id}/`);
  return res.data;
};

export const getPasseios = async () => {
  try {
    const response = await api.get('/api/turismo/passeios/');
    return response.data;
  } catch (error) {
    console.error('Erro ao buscar passeios culturais:', error);
    return [];
  }
};

export const getCulturalTourById = async (id) => {
  try {
    const response = await api.get(`/api/turismo/passeios/${id}/`);
    return response.data;
  } catch (error) {
    console.error('Erro ao buscar passeio cultural:', error);
    return null;
  }
};

export const getPasseiosByCategory = async (categoriaId) => {
  try {
    const response = await api.get(`/api/turismo/passeios/categoria/${categoriaId}/`);
    return response.data;
  } catch (error) {
    console.error('Erro ao buscar passeios por categoria:', error);
    return [];
  }
};

export const getCombos = async () => {
  try {
    const response = await api.get('/api/turismo/combos/');
    return response.data;
  } catch (error) {
    console.error('Erro ao buscar combos e promoções:', error);
    return [];
  }
};

export const getComboById = async (id) => {
  const response = await api.get(`/api/turismo/combos/${id}/`); 
  return response.data;
};