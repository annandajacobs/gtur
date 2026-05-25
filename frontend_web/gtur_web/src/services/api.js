import axios from "axios";
import Cookies from "js-cookie";

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  withCredentials: true,
});

api.interceptors.response.use(
  (response) => response,
  (error) => {

    if (error.response && error.response.status === 401) {
      console.warn("Sessão expirada ou token inválido. Limpando credenciais por segurança...");
      
      Cookies.remove("is_authenticated");
      localStorage.removeItem("user");
      
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);