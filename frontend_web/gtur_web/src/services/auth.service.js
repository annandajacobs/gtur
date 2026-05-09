import { api } from "../services/api.js";

export const authService = {
  // Usei a versão da dev: mais completa com nome, sobrenome e refresh_token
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

      const accessToken = response.data.access;
      const refreshToken = response.data.refresh;
      const user = response.data.usuario;

      if (accessToken) {
        localStorage.setItem('token', accessToken);
        localStorage.setItem('refresh_token', refreshToken);
      }

      if (user) {
        localStorage.setItem('user', JSON.stringify(user));
      }

      return response.data;
    } catch (error) {
      throw error.response?.data || { error: "Erro ao cadastrar usuário" };
    }
  },

  // Usei a versão da dev: garante o armazenamento de access e refresh token
  login: async (email, senha) => {
    try {
      const response = await api.post('/api/auth/login/', { email, senha });

      const accessToken = response.data.access;
      const refreshToken = response.data.refresh;
      const user = response.data.usuario;

      if (accessToken) {
        localStorage.setItem('token', accessToken);
        localStorage.setItem('refresh_token', refreshToken);
      } else {
        console.error("Token não encontrado na resposta da API");
      }

      if (user) {
        localStorage.setItem('user', JSON.stringify(user));
      }

      return response.data;
    } catch (error) {
      throw error.response?.data || { error: "Erro ao fazer login" };
    }
  },

  logout: () => {
    localStorage.removeItem("token");
    localStorage.removeItem("refresh_token");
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
      localStorage.removeItem("refresh_token"); // Incluído da branch dev
      return { message: "Usuário deletado com sucesso" };
    } catch (error) {
      throw error.response?.data || { error: "Erro ao deletar usuário" };
    }
  },

  // MANTIDO DA SUA BRANCH (HEAD): Essencial para o card de senha
  requestPasswordReset: async (email) => {
    try {
      const response = await api.post('/api/auth/password-reset/', { email });
      return response.data;
    } catch (error) {
      throw error.response?.data || { error: "Erro ao solicitar recuperação de senha" };
    }
  }
};