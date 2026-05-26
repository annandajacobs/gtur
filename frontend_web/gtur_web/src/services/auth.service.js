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
      await api.post('/api/auth/logout/');
    } catch (error) {
      console.error("Erro ao notificar encerramento no servidor:", error);
    } finally {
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
      const response = await api.patch(`/api/auth/atualizar-cadastro/`, data);
      const updatedUser = response.data;
      localStorage.setItem("user", JSON.stringify(updatedUser));
      return updatedUser;
    } catch (error) {
      throw error.response?.data || { error: "Erro ao atualizar usuário" };
    }
  },

  deleteUser: async () => {
    try {
      await api.delete('/api/auth/deletar-conta/');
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
  },

  changePassword: async (senha_atual, nova_senha) => {
    try {
      const response = await api.patch('/api/auth/alterar-senha/', {
        senha_atual,
        nova_senha,
      });
      return response.data;
    } catch (error) {
      throw error.response?.data || { error: "Erro ao alterar senha" };
    }
  }
};