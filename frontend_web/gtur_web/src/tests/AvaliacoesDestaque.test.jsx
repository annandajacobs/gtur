import { render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, it, expect, vi, beforeEach } from 'vitest';

vi.mock('../services/api.js', () => ({ api: { get: vi.fn() } }));

import { api } from '../services/api.js';
import { getAvaliacoesDestaque } from '../services/avaliacaoPasseios.service';
import AvaliacoesDestaque from '../components/features/Avaliacoes/AvaliacoesDestaque';

const AVALIACOES = [
  { id: 1, nota: 5, comentario: 'Piscinas lindas, guia atencioso!',
    passeio: { id: 7, nome: 'Maragogi' }, criado_em: '2026-12-05T10:00:00Z' },
  { id: 2, nota: 4, comentario: 'Muito bom, voltaria.',
    passeio: { id: 3, nome: 'Praia do Gunga' }, criado_em: '2026-11-20T10:00:00Z' },
];

const renderizar = () => render(<MemoryRouter><AvaliacoesDestaque /></MemoryRouter>);

describe('AvaliacoesDestaque', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.spyOn(console, 'error').mockImplementation(() => {});
  });

  it('mostra as avaliações na ordem do backend, com nota, autor e passeio', async () => {
    api.get.mockResolvedValue({ data: AVALIACOES });
    renderizar();

    expect(await screen.findByRole('heading', { name: 'O que dizem nossos viajantes' })).toBeInTheDocument();
    expect(api.get).toHaveBeenCalledWith('/api/interacoes/avaliacoes/passeios/destaques/');

    const cartoes = screen.getAllByRole('article');
    expect(cartoes).toHaveLength(2);
    expect(cartoes[0]).toHaveTextContent('Piscinas lindas, guia atencioso!');
    expect(cartoes[0]).toHaveTextContent('Avaliado em dezembro de 2026');
    expect(screen.getByRole('img', { name: 'Nota 5 de 5' })).toBeInTheDocument();
    expect(screen.getByRole('img', { name: 'Nota 4 de 5' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Maragogi' })).toHaveAttribute('href', '/passeios/7');
  });

  it('não aparece sem avaliações', async () => {
    api.get.mockResolvedValue({ data: [] });
    const { container } = renderizar();
    await waitFor(() => expect(api.get).toHaveBeenCalled());
    expect(container).toBeEmptyDOMElement();
  });

  it('não aparece se a API falhar', async () => {
    api.get.mockRejectedValue(new Error('fora do ar'));
    const { container } = renderizar();
    await waitFor(() => expect(console.error).toHaveBeenCalled());
    expect(container).toBeEmptyDOMElement();
  });

  it('o serviço trata resposta fora do formato como lista vazia', async () => {
    api.get.mockResolvedValue({ data: { erro: 'x' } });
    expect(await getAvaliacoesDestaque()).toEqual([]);
  });

  it('não atualiza a tela depois de desmontada', async () => {
    let resolver;
    api.get.mockReturnValue(new Promise((r) => { resolver = r; }));
    const { unmount } = renderizar();
    unmount();
    resolver({ data: AVALIACOES });
    await Promise.resolve();
    expect(console.error).not.toHaveBeenCalled();
  });
});
