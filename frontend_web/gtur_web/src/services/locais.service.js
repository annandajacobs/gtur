import { api } from "../services/api.js";

// Ajustado para incluir o prefixo turismo
export const getLocais = () => api.get("/api/turismo/lugares/");
export const getLocalById = (id) => api.get(`/api/turismo/lugares/${id}/`);
