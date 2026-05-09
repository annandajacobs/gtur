import { api } from "./api.js";

const getToken = () => localStorage.getItem("token");

export const getFavoritosLugares = async () => {
  const token = getToken();
  const response = await api.get("/api/interacoes/favoritos/lugares/", {
    headers: { Authorization: `Bearer ${token}` },
  });
  return response.data;
};

export const addFavoritoLugar = async (lugarId) => {
  const token = getToken();
  const response = await api.post(
    `/api/interacoes/favoritos/lugares/${lugarId}/adicionar/`,
    {},
    { headers: { Authorization: `Bearer ${token}` } }
  );
  return response.data;
};

export const removeFavoritoLugar = async (lugarId) => {
  const token = getToken();
  const response = await api.delete(
    `/api/interacoes/favoritos/lugares/${lugarId}/remover/`,
    { headers: { Authorization: `Bearer ${token}` } }
  );
  return response.data;
};