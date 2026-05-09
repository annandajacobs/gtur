import { api } from "../services/api.js";

export const authService = {
  register: async (nome, email, senha) => {
    try {
      const response = await api.post('/api/auth/usuarios/', { nome, email, senha });
      return response.data;
    } catch (error) {
      throw error.response?.data || { error: "Erro ao cadastrar usuário" };
    }
  },

  login: async (email, senha) => {
    try {
      const response = await api.post('/api/auth/login/', { email, senha });
      const token = response.data.token;
      const user = response.data.usuario;

      if (token) localStorage.setItem('token', token);
      if (user) localStorage.setItem('user', JSON.stringify(user));

      return response.data;
    } catch (error) {
      throw error.response?.data || { error: "Erro ao fazer login" };
    }
  },

  logout: () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    window.location.href = "/login";
  },

  getToken: () => localStorage.getItem("token"),

  isAuthenticated: () => !!localStorage.getItem("token"),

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
      localStorage.removeItem("user");
      localStorage.removeItem("token");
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