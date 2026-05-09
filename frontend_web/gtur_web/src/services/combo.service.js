import { api } from "../services/api.js";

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