import { describe, it, expect, vi, beforeEach } from 'vitest';

vi.mock('js-cookie', () => ({ default: { remove: vi.fn() } }));

import Cookies from 'js-cookie';
import { api } from '../services/api';

const REFRESH = '/api/auth/token/refresh/';

const responder = (config, status) => {
  const response = { status, data: {}, config, headers: {} };
  if (status < 400) return Promise.resolve(response);
  return Promise.reject(Object.assign(new Error(`HTTP ${status}`), { config, response }));
};

// Simula o backend: o access token só volta a valer depois do refresh
const simularBackend = ({ statusDoRefresh = 200, continuaNegando = false } = {}) => {
  const chamadas = [];
  let renovado = false;

  api.defaults.adapter = (config) => {
    chamadas.push(config.url);
    if (config.url === REFRESH) {
      renovado = statusDoRefresh === 200;
      return responder(config, statusDoRefresh);
    }
    return responder(config, renovado && !continuaNegando ? 200 : 401);
  };

  return chamadas;
};

const vezes = (chamadas, url) => chamadas.filter((c) => c === url).length;

beforeEach(() => {
  vi.clearAllMocks();
  vi.spyOn(console, 'warn').mockImplementation(() => {});
  vi.stubGlobal('localStorage', { removeItem: vi.fn() });
});

describe('renovação de sessão', () => {
  it('renova o token e repete a requisição', async () => {
    const chamadas = simularBackend();

    const res = await api.get('/api/auth/dados/');

    expect(res.status).toBe(200);
    expect(chamadas).toEqual(['/api/auth/dados/', REFRESH, '/api/auth/dados/']);
    expect(Cookies.remove).not.toHaveBeenCalled();
  });

  it('faz uma só renovação para requisições simultâneas', async () => {
    const chamadas = simularBackend();

    await Promise.all([api.get('/a'), api.get('/b'), api.get('/c')]);

    expect(vezes(chamadas, REFRESH)).toBe(1);
  });

  it('encerra a sessão quando o refresh token é recusado', async () => {
    const chamadas = simularBackend({ statusDoRefresh: 401 });

    await expect(api.get('/a')).rejects.toThrow();

    expect(vezes(chamadas, REFRESH)).toBe(1);
    expect(Cookies.remove).toHaveBeenCalledWith('is_authenticated');
  });

  it('mantém a sessão se a renovação falhar por erro do servidor', async () => {
    simularBackend({ statusDoRefresh: 500 });

    await expect(api.get('/a')).rejects.toThrow();

    expect(Cookies.remove).not.toHaveBeenCalled();
  });

  it('não entra em loop se continuar recebendo 401', async () => {
    const chamadas = simularBackend({ continuaNegando: true });

    await expect(api.get('/a')).rejects.toThrow();

    expect(chamadas).toEqual(['/a', REFRESH, '/a']);
    expect(Cookies.remove).toHaveBeenCalled();
  });
});
