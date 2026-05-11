import { describe, it, expect, vi, beforeEach } from 'vitest';
import {
  getCategorias,
  getLocais,
  getLugaresByCategoria,
  getPasseios,
  getCulturalTourById,
  getPasseiosByCategory,
  getCombos,
  getComboById,
} from '../services/destination.service';

// Mock do módulo de API para isolar os testes do serviço de destinos
vi.mock('../services/api.js', () => ({
  api: {
    get: vi.fn(),
  },
}));

import { api } from '../services/api.js';

beforeEach(() => {
  vi.clearAllMocks();
});

describe('getCategorias', () => {
  it('retorna a lista de categorias da API', async () => {
    api.get.mockResolvedValue({ data: [{ id: 1, nome: 'Praia' }] });
    const resultado = await getCategorias();
    expect(resultado).toEqual([{ id: 1, nome: 'Praia' }]);
    expect(api.get).toHaveBeenCalledWith('/api/turismo/categorias/');
  });
});

describe('getLocais', () => {
  it('retorna a lista de lugares da API', async () => {
    api.get.mockResolvedValue({ data: [{ id: 1, nome: 'Pajuçara' }] });
    const resultado = await getLocais();
    expect(resultado).toEqual([{ id: 1, nome: 'Pajuçara' }]);
    expect(api.get).toHaveBeenCalledWith('/api/turismo/lugares/');
  });
});

describe('getLugaresByCategoria', () => {
  it('retorna os lugares filtrados pela categoria informada', async () => {
    api.get.mockResolvedValue({ data: [{ id: 1, nome: 'Praia do Francês' }] });
    const resultado = await getLugaresByCategoria(1);
    expect(resultado).toEqual([{ id: 1, nome: 'Praia do Francês' }]);
    expect(api.get).toHaveBeenCalledWith('/api/turismo/lugares/categoria/1/');
  });
});

describe('getPasseios', () => {
  it('retorna a lista de passeios da API', async () => {
    api.get.mockResolvedValue({ data: [{ id: 1, nome: 'Passeio de Buggy' }] });
    const resultado = await getPasseios();
    expect(resultado).toEqual([{ id: 1, nome: 'Passeio de Buggy' }]);
  });

  it('retorna array vazio quando a API falha', async () => {
    api.get.mockRejectedValue(new Error('Network Error'));
    const resultado = await getPasseios();
    expect(resultado).toEqual([]);
  });
});

describe('getCulturalTourById', () => {
  it('retorna o passeio correspondente ao id informado', async () => {
    api.get.mockResolvedValue({ data: { id: 1, nome: 'Passeio de Buggy' } });
    const resultado = await getCulturalTourById(1);
    expect(resultado).toEqual({ id: 1, nome: 'Passeio de Buggy' });
    expect(api.get).toHaveBeenCalledWith('/api/turismo/passeios/1/');
  });

  it('retorna null quando o passeio não é encontrado', async () => {
    api.get.mockRejectedValue(new Error('Not found'));
    const resultado = await getCulturalTourById(999);
    expect(resultado).toBeNull();
  });
});

describe('getPasseiosByCategory', () => {
  it('retorna os passeios filtrados pela categoria informada', async () => {
    api.get.mockResolvedValue({ data: [{ id: 1 }] });
    const resultado = await getPasseiosByCategory(2);
    expect(api.get).toHaveBeenCalledWith('/api/turismo/passeios/categoria/2/');
    expect(resultado).toEqual([{ id: 1 }]);
  });

  it('retorna array vazio quando a API falha', async () => {
    api.get.mockRejectedValue(new Error('erro'));
    const resultado = await getPasseiosByCategory(999);
    expect(resultado).toEqual([]);
  });
});

describe('getCombos', () => {
  it('retorna a lista de combos da API', async () => {
    api.get.mockResolvedValue({ data: [{ id: 1, nome: 'Combo Praia' }] });
    const resultado = await getCombos();
    expect(resultado).toEqual([{ id: 1, nome: 'Combo Praia' }]);
  });

  it('retorna array vazio quando a API falha', async () => {
    api.get.mockRejectedValue(new Error('erro'));
    const resultado = await getCombos();
    expect(resultado).toEqual([]);
  });
});

describe('getComboById', () => {
  it('retorna o combo correspondente ao id informado', async () => {
    api.get.mockResolvedValue({ data: { id: 1, nome: 'Combo Praia' } });
    const resultado = await getComboById(1);
    expect(resultado).toEqual({ id: 1, nome: 'Combo Praia' });
    expect(api.get).toHaveBeenCalledWith('/api/turismo/combos/1/');
  });
});