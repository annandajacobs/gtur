import { api } from "./api.js";

const getToken = () => localStorage.getItem("token");

export const getFavoritosPasseios = async () => {
  const token = getToken();
  const response = await api.get("/api/interacoes/favoritos/passeios/", {
    headers: { Authorization: `Bearer ${token}` },
  });
  return response.data;
};

export const addFavoritoPasseios = async (passeioId) => {
  const token = getToken();
  const response = await api.post(
    `/api/interacoes/favoritos/passeios/${passeioId}/adicionar/`,
    {},
    { headers: { Authorization: `Bearer ${token}` } }
  );
  return response.data;
};

export const removeFavoritoPasseios = async (passeioId) => {
  const token = getToken();
  const response = await api.delete(
    `/api/interacoes/favoritos/passeios/${passeioId}/remover/`,
    { headers: { Authorization: `Bearer ${token}` } }
  );
  return response.data;
};