import { api } from "../services/api.js";

export const getAvaliacoesPasseio = async (passeioId) => {
  try {
    const res = await api.get(`/api/interacoes/avaliacoes/passeios/${passeioId}/`);
    return res.data;
  } catch (error) {
    console.error("Erro ao buscar avaliações:", error);
    return [];
  }
};

export const criarAvaliacaoPasseio = async (passeioId, { nota, comentario }) => {
  const res = await api.post(`/api/interacoes/avaliacoes/passeios/criar/`, {
    passeio: passeioId,
    nota,
    comentario,
  });
  return res.data;
};

export const getAvaliacoesDestaque = async () => {
  try {
    const res = await api.get(`/api/interacoes/avaliacoes/passeios/destaques/`);
    return Array.isArray(res.data) ? res.data : [];
  } catch (error) {
    console.error("Erro ao buscar avaliações em destaque:", error);
    return [];
  }
};
