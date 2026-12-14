import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, it, expect, vi, beforeEach } from 'vitest';

vi.mock('../services/destination.service', () => ({
  getCategorias: vi.fn(),
  getLugaresByCategoria: vi.fn(),
  getPasseios: vi.fn(),
}));
vi.mock('../services/combo.service', () => ({
  getCombos: vi.fn(),
  getComboById: vi.fn(),
}));

const navegar = vi.fn();
vi.mock('react-router-dom', async (original) => ({ ...(await original()), useNavigate: () => navegar }));

// Os filhos têm seus próprios testes (ou rede): aqui entram versões simples,
// que mostram o que receberam e deixam clicar no primeiro item.
vi.mock('../components/common/Carousel', () => ({
  default: ({ items, cardType, onItemClick }) => (
    <button data-testid={`carrossel-${cardType}`} onClick={() => onItemClick(items[0])}>
      {items.map((i) => i.nome).join(', ')}
    </button>
  ),
}));
vi.mock('../components/common/PromoCard', () => ({
  default: ({ combo, isSingle }) => <div data-testid="combo">{combo.nome}{isSingle ? ' (único)' : ''}</div>,
}));
vi.mock('../components/features/AboutUs/SobreNos', () => ({ default: () => null }));
vi.mock('../components/features/Avaliacoes/AvaliacoesDestaque', () => ({ default: () => null }));
vi.mock('../components/features/WeatherTide/WeatherTideWid', () => ({ default: () => null }));

import { getCategorias, getLugaresByCategoria, getPasseios } from '../services/destination.service';
import { getCombos, getComboById } from '../services/combo.service';
import HomePage from '../pages/HomePage';

const CATEGORIAS = [
  { id: 1, nome: 'Nossos Passeios' },
  { id: 2, nome: 'Praias' },
  { id: 3, nome: 'Museus' },
  { id: 4, nome: 'Feiras' },
];

const renderizar = () => render(<MemoryRouter><HomePage /></MemoryRouter>);

describe('HomePage', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    sessionStorage.clear();
    vi.spyOn(console, 'error').mockImplementation(() => {});
  });

  it('carrega passeios, combos e lugares e guarda no cache da sessão', async () => {
    getCategorias.mockResolvedValue(CATEGORIAS);
    getPasseios.mockResolvedValue([{ id: 7, nome: 'Maragogi' }]);
    getCombos.mockResolvedValue([{ id: 1, nome: 'Combo A' }, { id: 2, nome: 'Combo B' }]);
    getComboById.mockImplementation((id) => (id === 1 ? Promise.resolve({ id: 1, nome: 'Combo A detalhado' })
                                                       : Promise.reject(new Error('falhou'))));
    getLugaresByCategoria.mockImplementation((id) => {
      if (id === 2) return Promise.resolve([{ id: 20, nome: 'Pajuçara' }]);
      if (id === 3) return Promise.resolve([]);
      return Promise.reject(new Error('falhou'));
    });

    const { container } = renderizar();

    expect(await screen.findByTestId('carrossel-destination')).toHaveTextContent('Pajuçara');
    expect(screen.getByTestId('carrossel-tour')).toHaveTextContent('Maragogi');
    // Combo com detalhe que falhou fica com os dados da lista.
    expect(screen.getAllByTestId('combo').map((c) => c.textContent)).toEqual(['Combo A detalhado', 'Combo B']);
    // "Nossos Passeios" não vira seção de lugares; categoria sem lugares mostra aviso.
    expect(screen.getAllByRole('heading', { name: 'Nossos Passeios' })).toHaveLength(1);
    expect(screen.getByText('1 lugar')).toBeInTheDocument();
    expect(screen.getAllByText('0 lugares')).toHaveLength(2);
    expect(screen.getAllByText('Nenhum lugar encontrado nesta categoria ainda.')).toHaveLength(2);
    expect(container.querySelector('.skeleton-carousel')).not.toBeInTheDocument();

    fireEvent.click(screen.getByTestId('carrossel-tour'));
    expect(navegar).toHaveBeenCalledWith('/passeios/7');
    fireEvent.click(screen.getByTestId('carrossel-destination'));
    expect(navegar).toHaveBeenCalledWith('/detalhes/20');

    const cache = JSON.parse(sessionStorage.getItem('gtur_home_cache'));
    expect(cache.passeios).toEqual([{ id: 7, nome: 'Maragogi' }]);
    expect(cache.lugaresPorCategoria).toEqual({ 1: [], 2: [{ id: 20, nome: 'Pajuçara' }], 3: [], 4: [] });
  });

  it('usa o cache da sessão sem chamar a API', async () => {
    sessionStorage.setItem('gtur_home_cache', JSON.stringify({
      categorias: [{ id: 2, nome: 'Praias' }],
      passeios: [],
      combos: [{ id: 1, nome: 'Combo A' }],
      lugaresPorCategoria: {},
    }));

    const { container } = renderizar();

    expect(await screen.findByText('Nenhum passeio encontrado ainda.')).toBeInTheDocument();
    expect(screen.getByTestId('combo')).toHaveTextContent('Combo A (único)');
    // Categoria ainda sem lugares carregados continua com o esqueleto.
    expect(container.querySelectorAll('.skeleton-carousel')).toHaveLength(1);
    expect(getCategorias).not.toHaveBeenCalled();
  });

  it('tira os esqueletos de carregamento quando a API falha', async () => {
    getCategorias.mockRejectedValue(new Error('fora do ar'));
    getPasseios.mockResolvedValue([]);
    getCombos.mockResolvedValue([]);

    const { container } = renderizar();

    await waitFor(() => expect(container.querySelector('.skeleton-carousel')).not.toBeInTheDocument());
    expect(console.error).toHaveBeenCalledWith('Erro ao carregar dados:', expect.any(Error));
  });
});
