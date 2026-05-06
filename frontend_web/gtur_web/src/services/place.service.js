import axios from "axios";

// Ajustado para incluir o prefixo turismo
const API_URL = `${import.meta.env.VITE_API_URL}/api/turismo/lugares/`;

export const getAllPlaces = async () => {
  const response = await axios.get(API_URL);
  return response.data;
};