import axios from "axios";

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    // Se a API responder 401, o token expirou ou é inválido
    if (error.response && error.response.status === 401) {
      console.warn("Sessão expirada ou token inválido. Limpando credenciais por segurança...");
      localStorage.removeItem("token");
      localStorage.removeItem("user");
      
      // Força um reload limpo para atualizar o AppContext visualmente sem quebrar o fluxo do React
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);