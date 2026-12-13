import axios from "axios";
import Cookies from "js-cookie";

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  withCredentials: true,
});

const REFRESH_URL = "/api/auth/token/refresh/";

// Requisições que falham ao mesmo tempo esperam a mesma renovação
let renovacaoEmAndamento = null;

const renovarSessao = () => {
  renovacaoEmAndamento ??= api.post(REFRESH_URL).finally(() => {
    renovacaoEmAndamento = null;
  });
  return renovacaoEmAndamento;
};

const encerrarSessao = () => {
  console.warn("Sessão expirada ou token inválido. Limpando credenciais por segurança...");

  Cookies.remove("is_authenticated");
  localStorage.removeItem("user");

  window.location.href = "/login";
};

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const { config, response } = error;

    if (response?.status !== 401) {
      return Promise.reject(error);
    }

    // Tenta renovar o access token uma única vez e repete a requisição
    if (config && config.url !== REFRESH_URL && !config.jaRenovou) {
      try {
        await renovarSessao();
      } catch (erroDaRenovacao) {
        // Só encerra a sessão se o refresh token foi recusado, não em falha de rede
        if (erroDaRenovacao.response?.status === 401) {
          encerrarSessao();
        }
        return Promise.reject(error);
      }
      return api({ ...config, jaRenovou: true });
    }

    if (config?.url !== REFRESH_URL) {
      encerrarSessao();
    }
    return Promise.reject(error);
  }
);
