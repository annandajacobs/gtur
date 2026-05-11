import { describe, it, expect, vi, beforeEach } from 'vitest';
import { authService } from '../services/auth.service';

// Mock do módulo de API para isolar os testes do serviço de autenticação
vi.mock('../services/api.js', () => ({
  api: {
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

import { api } from '../services/api.js';

const mockUsuario = { id: 1, email: 'usuario@teste.com', first_name: 'João' };
const mockResposta = {
  data: {
    access: 'access-token-123',
    refresh: 'refresh-token-456',
    usuario: mockUsuario,
  },
};

beforeEach(() => {
  vi.clearAllMocks();
  localStorage.clear();
});

describe('authService.login', () => {
  it('faz login e salva tokens no localStorage', async () => {
    api.post.mockResolvedValue(mockResposta);
    await authService.login('usuario@teste.com', 'Senha@1234');
    expect(localStorage.getItem('token')).toBe('access-token-123');
    expect(localStorage.getItem('refresh_token')).toBe('refresh-token-456');
  });

  it('salva usuário no localStorage após login bem-sucedido', async () => {
    api.post.mockResolvedValue(mockResposta);
    await authService.login('usuario@teste.com', 'Senha@1234');
    expect(JSON.parse(localStorage.getItem('user'))).toEqual(mockUsuario);
  });

  it('retorna os dados da resposta da API', async () => {
    api.post.mockResolvedValue(mockResposta);
    const resultado = await authService.login('usuario@teste.com', 'Senha@1234');
    expect(resultado.access).toBe('access-token-123');
  });

  it('não salva token quando a API não retorna access', async () => {
    api.post.mockResolvedValue({ data: { usuario: mockUsuario } });
    await authService.login('usuario@teste.com', 'Senha@1234');
    expect(localStorage.getItem('token')).toBeNull();
  });

  it('não salva usuário quando a API não retorna usuario', async () => {
    api.post.mockResolvedValue({ data: { access: 'token-abc', refresh: 'ref-abc' } });
    await authService.login('usuario@teste.com', 'Senha@1234');
    expect(localStorage.getItem('user')).toBeNull();
  });

  it('lança erro da API quando as credenciais são inválidas', async () => {
    api.post.mockRejectedValue({ response: { data: { detail: 'Credenciais inválidas' } } });
    await expect(authService.login('x@teste.com', 'errado')).rejects.toEqual({ detail: 'Credenciais inválidas' });
  });

  it('lança erro genérico quando não há resposta da API', async () => {
    api.post.mockRejectedValue(new Error('Network Error'));
    await expect(authService.login('x@teste.com', 'errado')).rejects.toEqual({ error: 'Erro ao fazer login' });
  });
});

describe('authService.register', () => {
  it('registra usuário e salva tokens no localStorage', async () => {
    api.post.mockResolvedValue(mockResposta);
    await authService.register('João', 'Silva', 'usuario@teste.com', '11999999999', 'Senha@1234', 'Senha@1234');
    expect(localStorage.getItem('token')).toBe('access-token-123');
  });

  it('não salva token quando a API não retorna access', async () => {
    api.post.mockResolvedValue({ data: { usuario: mockUsuario } });
    await authService.register('João', 'Silva', 'usuario@teste.com', '', 'Senha@1234', 'Senha@1234');
    expect(localStorage.getItem('token')).toBeNull();
  });

  it('não salva usuário quando a API não retorna usuario', async () => {
    api.post.mockResolvedValue({ data: { access: 'token-abc', refresh: 'ref-abc' } });
    await authService.register('João', 'Silva', 'usuario@teste.com', '', 'Senha@1234', 'Senha@1234');
    expect(localStorage.getItem('user')).toBeNull();
  });

  it('lança erro da API quando o email já está cadastrado', async () => {
    api.post.mockRejectedValue({ response: { data: { email: 'Já existe' } } });
    await expect(
      authService.register('João', 'Silva', 'dup@teste.com', '', 'Senha@1234', 'Senha@1234')
    ).rejects.toEqual({ email: 'Já existe' });
  });

  it('lança erro genérico quando não há resposta da API', async () => {
    api.post.mockRejectedValue(new Error('Network Error'));
    await expect(
      authService.register('João', 'Silva', 'x@teste.com', '', 'Senha@1234', 'Senha@1234')
    ).rejects.toEqual({ error: 'Erro ao cadastrar usuário' });
  });
});

describe('authService.logout', () => {
  it('remove todos os dados do localStorage ao fazer logout', () => {
    localStorage.setItem('token', 'abc');
    localStorage.setItem('refresh_token', 'def');
    localStorage.setItem('user', JSON.stringify(mockUsuario));

    delete window.location;
    window.location = { href: '' };

    authService.logout();
    expect(localStorage.getItem('token')).toBeNull();
    expect(localStorage.getItem('refresh_token')).toBeNull();
    expect(localStorage.getItem('user')).toBeNull();
  });
});

describe('authService.isAuthenticated', () => {
  it('retorna false quando não há token salvo', () => {
    expect(authService.isAuthenticated()).toBe(false);
  });

  it('retorna true quando há token salvo no localStorage', () => {
    localStorage.setItem('token', 'abc');
    expect(authService.isAuthenticated()).toBe(true);
  });
});

describe('authService.getToken', () => {
  it('retorna null quando não há token salvo', () => {
    expect(authService.getToken()).toBeNull();
  });

  it('retorna o token salvo no localStorage', () => {
    localStorage.setItem('token', 'meu-token');
    expect(authService.getToken()).toBe('meu-token');
  });
});

describe('authService.getCurrentUser', () => {
  it('retorna null quando não há usuário salvo', () => {
    expect(authService.getCurrentUser()).toBeNull();
  });

  it('retorna o usuário parseado do localStorage', () => {
    localStorage.setItem('user', JSON.stringify(mockUsuario));
    expect(authService.getCurrentUser()).toEqual(mockUsuario);
  });
});

describe('authService.updateUser', () => {
  it('atualiza o usuário e salva os novos dados no localStorage', async () => {
    api.put.mockResolvedValue({ data: mockUsuario });
    const resultado = await authService.updateUser(1, { first_name: 'Novo' });
    expect(resultado).toEqual(mockUsuario);
    expect(JSON.parse(localStorage.getItem('user'))).toEqual(mockUsuario);
  });

  it('lança erro da API quando a atualização falha', async () => {
    api.put.mockRejectedValue({ response: { data: { error: 'Falha' } } });
    await expect(authService.updateUser(1, {})).rejects.toEqual({ error: 'Falha' });
  });

  it('lança erro genérico quando não há resposta da API', async () => {
    api.put.mockRejectedValue(new Error('Network Error'));
    await expect(authService.updateUser(1, {})).rejects.toEqual({ error: 'Erro ao atualizar usuário' });
  });
});

describe('authService.deleteUser', () => {
  it('deleta o usuário e limpa todos os dados do localStorage', async () => {
    api.delete.mockResolvedValue({});
    localStorage.setItem('token', 'abc');
    localStorage.setItem('user', JSON.stringify(mockUsuario));
    const resultado = await authService.deleteUser(1);
    expect(resultado).toEqual({ message: 'Usuário deletado com sucesso' });
    expect(localStorage.getItem('user')).toBeNull();
    expect(localStorage.getItem('token')).toBeNull();
  });

  it('lança erro da API quando a exclusão falha', async () => {
    api.delete.mockRejectedValue({ response: { data: { error: 'Falha' } } });
    await expect(authService.deleteUser(1)).rejects.toEqual({ error: 'Falha' });
  });

  it('lança erro genérico quando não há resposta da API', async () => {
    api.delete.mockRejectedValue(new Error('Network Error'));
    await expect(authService.deleteUser(1)).rejects.toEqual({ error: 'Erro ao deletar usuário' });
  });
});

describe('authService.requestPasswordReset', () => {
  it('chama o endpoint correto com o email informado', async () => {
    api.post.mockResolvedValue({ data: { message: 'Email enviado' } });
    const resultado = await authService.requestPasswordReset('usuario@teste.com');
    expect(api.post).toHaveBeenCalledWith('/api/auth/password-reset/', { email: 'usuario@teste.com' });
    expect(resultado.message).toBe('Email enviado');
  });

  it('lança erro da API quando o email não é encontrado', async () => {
    api.post.mockRejectedValue({ response: { data: { error: 'Email não encontrado' } } });
    await expect(authService.requestPasswordReset('x@teste.com')).rejects.toEqual({ error: 'Email não encontrado' });
  });

  it('lança erro genérico quando não há resposta da API', async () => {
    api.post.mockRejectedValue(new Error('Network Error'));
    await expect(authService.requestPasswordReset('x@teste.com')).rejects.toEqual({ error: 'Erro ao solicitar recuperação de senha' });
  });
});