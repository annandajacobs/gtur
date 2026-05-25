import { api } from "../services/api.js";
import Cookies from "js-cookie";

export const authService = {
  register: async (firstName, lastName, email, telefone, senha, confirmarSenha) => {
    try {
      const response = await api.post('/api/auth/cadastrar/', {
        first_name: firstName,
        last_name: lastName,
        email,
        telefone,
        senha,
        confirmar_senha: confirmarSenha,
      });

      const user = response.data.usuario;

      // Cria flag leve e pública visível pelo JavaScript para controle de rotas no cliente
      Cookies.set("is_authenticated", "true", { expires: 14 });

      if (user) {
        localStorage.setItem('user', JSON.stringify(user));
      }

      return response.data;
    } catch (error) {
      throw error.response?.data || { error: "Erro ao cadastrar usuário" };
    }
  },

  login: async (email, senha) => {
    try {
      const response = await api.post('/api/auth/login/', { email, senha });
      const user = response.data.usuario;

      // Cria flag leve e pública visível pelo JavaScript para controle de rotas no cliente
      Cookies.set("is_authenticated", "true", { expires: 14 });

      if (user) {
        localStorage.setItem('user', JSON.stringify(user));
      }

      return response.data;
    } catch (error) {
      throw error.response?.data || { error: "Erro ao fazer login" };
    }
  },

  logout: async () => {
    try {
      // Dispara a rota do Django para colocar o token na blacklist e invalidar o cookie HttpOnly
      await api.post('/api/auth/logout/');
    } catch (error) {
      console.error("Erro ao notificar encerramento no servidor:", error);
    } finally {
      // Executa a limpeza dos estados locais do frontend obrigatoriamente
      Cookies.remove("is_authenticated");
      localStorage.removeItem("user");
      window.location.href = "/login";
    }
  },

  isAuthenticated: () => Cookies.get("is_authenticated") === "true",

  getCurrentUser: () => {
    const user = localStorage.getItem("user");
    return user ? JSON.parse(user) : null;
  },

  updateUser: async (id, data) => {
    try {
      const response = await api.put(`/api/auth/usuarios/${id}/`, data);
      const updatedUser = response.data;
      localStorage.setItem("user", JSON.stringify(updatedUser));
      return updatedUser;
    } catch (error) {
      throw error.response?.data || { error: "Erro ao atualizar usuário" };
    }
  },

  deleteUser: async (id) => {
    try {
      await api.delete(`/api/auth/usuarios/${id}/`);
      Cookies.remove("is_authenticated");
      localStorage.removeItem("user");
      return { message: "Usuário deletado com sucesso" };
    } catch (error) {
      throw error.response?.data || { error: "Erro ao deletar usuário" };
    }
  },

  requestPasswordReset: async (email) => {
    try {
      const response = await api.post('/api/auth/password-reset/', { email });
      return response.data;
    } catch (error) {
      throw error.response?.data || { error: "Erro ao solicitar recuperação de senha" };
    }
  }
};