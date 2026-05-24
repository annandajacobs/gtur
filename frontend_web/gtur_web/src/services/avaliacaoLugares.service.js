import { api } from "./api";

export const getAvaliacoesLugar = async (lugarId) => {
  return api.get(`/api/interacoes/avaliacoes/lugares/${lugarId}/`);
};

export const criarAvaliacaoLugar = async (dados) => {
  const payload = {
    lugar: Number(dados.lugar_id),
    nota: Number(dados.nota),
    comentario: String(dados.comentario),
    seguranca: 5,
    acessibilidade: 5,
    limpeza: 5,
    custo_beneficio: 5
  };

  return api.post("/api/interacoes/avaliacoes/lugares/criar/", payload);
};