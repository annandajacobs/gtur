import { api } from "../services/api.js";

export const getLocais = () => api.get("/api/turismo/lugares/");
export const getLocalById = (id) => api.get(`/api/turismo/lugares/${id}/`);

export const getPasseios = () => api.get("/api/turismo/passeios/");