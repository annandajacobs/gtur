import axios from "axios";
import Cookies from "js-cookie";

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  withCredentials: true // Obriga o axios a transacionar cookies HTTP nas requisições cruzadas
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    // Se a API responder 401, o token HttpOnly expirou ou foi invalidado
    if (error.response && error.response.status === 401) {
      console.warn("Sessão expirada ou token inválido. Limpando credenciais por segurança...");
      
      // Limpa os estados de controle visual do JavaScript do frontend
      Cookies.remove("is_authenticated");
      localStorage.removeItem("user");
      
      // Força um reload limpo para atualizar o AppContext visualmente
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);