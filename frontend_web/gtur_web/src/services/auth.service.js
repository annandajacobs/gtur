import { api } from "../services/api.js";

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

      if (response.data.usuario) {
        localStorage.setItem('user', JSON.stringify(response.data.usuario));
      }

      return response.data;
    } catch (error) {
      throw error.response?.data || { error: "Erro ao cadastrar usuário" };
    }
  },

  login: async (email, senha) => {
    try {
      const response = await api.post('/api/auth/login/', { email, senha });

      if (response.data.usuario) {
        localStorage.setItem('user', JSON.stringify(response.data.usuario));
      }

      return response.data;
    } catch (error) {
      throw error.response?.data || { error: "Erro ao fazer login" };
    }
  },

  logout: async () => {
    try {
      await api.post('/api/auth/logout/');
    } catch {

    } finally {
      localStorage.removeItem("user");
      window.location.href = "/login";
    }
  },

  getToken: () => null,

  isAuthenticated: () => !!localStorage.getItem("user"),

  getCurrentUser: () => {
    const user = localStorage.getItem("user");
    return user ? JSON.parse(user) : null;
  },

  updateUser: async (id, data) => {
    try {
      const response = await api.put(`/api/auth/atualizar-cadastro/`, data);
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
    } catch (error) {
      throw error.response?.data || { error: "Erro ao deletar usuário" };
    } finally {
      localStorage.removeItem("user");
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