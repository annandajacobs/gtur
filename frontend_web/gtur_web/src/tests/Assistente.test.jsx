import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter, Routes, Route, useLocation } from 'react-router-dom';
import { describe, it, expect, vi, beforeEach } from 'vitest';

vi.mock('../services/api.js', () => ({ api: { post: vi.fn() } }));

import { api } from '../services/api.js';
import { descreverErro, enviarMensagem } from '../services/assistente.service.js';
import SugestaoPage from '../pages/SugestaoPage';
import PedidoWhatsApp from '../components/features/Assistente/PedidoWhatsApp';
import { linkComNome } from '../components/features/Assistente/formatacao';
import PasseioSugerido from '../components/features/Assistente/PasseioSugerido';
import ChamadaAssistente from '../components/features/Assistente/ChamadaAssistente';

const URL_ASSISTENTE = '/api/turismo/assistente/';

const PEDIDO = {
  passeio: { id: 14, nome: 'Praia do Francês', preco: 80, preco_sem_desconto: null, promocao: null },
  data: '2026-12-20',
  adultos: 2,
  criancas: 2,
  mare_baixa_de_dia: ['06:27'],
  resumo: 'Olá! Gostaria de reservar um passeio.\n\n*Passeio:* Praia do Francês\n*Data:* 20/12/2026',
  link_whatsapp: 'https://wa.me/5582999355730?text=qualquer',
};

const resposta = (dados) => ({
  data: { conversa_id: 'c1', passeios: [], pedido: null, modo: 'assistente', ...dados },
});

const erroHttp = (status, detail) => Object.assign(new Error(`HTTP ${status}`), {
  response: { status, data: detail ? { detail } : {} },
});

const renderPagina = () => render(<MemoryRouter><SugestaoPage /></MemoryRouter>);

const escrever = (texto) => {
  fireEvent.change(screen.getByLabelText('Sua mensagem'), { target: { value: texto } });
  fireEvent.click(screen.getByRole('button', { name: /Enviar$/ }));
};

beforeEach(() => {
  vi.clearAllMocks();
  const guardado = {};
  vi.stubGlobal('sessionStorage', {
    getItem: (k) => guardado[k] ?? null,
    setItem: (k, v) => { guardado[k] = v; },
  });
});

// ─── serviço ──────────────────────────────────────────────────────────────────

describe('assistente.service', () => {
  it('envia a mensagem e o id da conversa', async () => {
    api.post.mockResolvedValue(resposta({ resposta: 'oi' }));
    const dados = await enviarMensagem('olá', 'c1');
    expect(api.post).toHaveBeenCalledWith(URL_ASSISTENTE, { mensagem: 'olá', conversa_id: 'c1' });
    expect(dados.resposta).toBe('oi');
  });

  it('começa conversa nova sem id', async () => {
    api.post.mockResolvedValue(resposta({}));
    await enviarMensagem('olá');
    expect(api.post).toHaveBeenCalledWith(URL_ASSISTENTE, { mensagem: 'olá', conversa_id: null });
  });

  it.each([
    [new Error('rede'), /conectar ao servidor/, false],
    [erroHttp(429), /muitas mensagens/, false],
    [erroHttp(404, 'Conversa não encontrada.'), /Conversa não encontrada/, true],
    [erroHttp(404), /não existe mais/, true],
    [erroHttp(400, 'Esta conversa chegou ao limite.'), /limite/, true],
    [erroHttp(400), /1000 caracteres/, false],
    [erroHttp(503, 'Fora do ar.'), /Fora do ar/, false],
    [erroHttp(500), /indisponível/, false],
  ])('descreve o erro %#', (erro, texto, reiniciar) => {
    const descricao = descreverErro(erro);
    expect(descricao.texto).toMatch(texto);
    expect(descricao.reiniciar).toBe(reiniciar);
  });
});

// ─── cards e pedido ───────────────────────────────────────────────────────────

describe('PasseioSugerido', () => {
  it('mostra o preço com desconto e o link para o passeio', () => {
    render(<MemoryRouter><PasseioSugerido passeio={{ id: 3, nome: 'Maragogi', preco: 60, preco_sem_desconto: 120 }} /></MemoryRouter>);
    expect(screen.getByText('Maragogi')).toBeInTheDocument();
    expect(screen.getByText(/60,00/)).toBeInTheDocument();
    expect(screen.getByText(/120,00/).tagName).toBe('S');
    expect(screen.getByRole('link', { name: 'Ver detalhes' })).toHaveAttribute('href', '/passeios/3');
    expect(screen.queryByRole('img')).not.toBeInTheDocument();
  });

  it('mostra a foto e troca por um espaço vazio se ela não carregar', () => {
    const { container } = render(
      <MemoryRouter>
        <PasseioSugerido passeio={{ id: 3, nome: 'Maragogi', preco: 60, preco_sem_desconto: null, foto: 'http://x/m.jpg' }} />
      </MemoryRouter>,
    );
    const foto = screen.getByRole('img', { name: 'Foto do passeio Maragogi' });
    expect(foto).toHaveAttribute('src', 'http://x/m.jpg');
    fireEvent.error(foto);
    expect(screen.queryByRole('img')).not.toBeInTheDocument();
    expect(container.querySelector('.as-card-foto-vazia')).toBeInTheDocument();
  });
});

describe('PedidoWhatsApp', () => {
  it('mostra o resumo e a maré baixa', () => {
    render(<PedidoWhatsApp pedido={PEDIDO} />);
    expect(screen.getByText('20/12/2026')).toBeInTheDocument();
    expect(screen.getByText('2 adultos, 2 crianças')).toBeInTheDocument();
    expect(screen.getByText('06:27')).toBeInTheDocument();
  });

  it('avisa quando não há maré baixa de dia e esconde a maré sem tábua', () => {
    const { rerender } = render(<PedidoWhatsApp pedido={{ ...PEDIDO, adultos: 1, criancas: 0, mare_baixa_de_dia: [] }} />);
    expect(screen.getByText(/não há maré baixa entre 5h e 18h/)).toBeInTheDocument();
    expect(screen.getByText('1 adulto')).toBeInTheDocument();

    rerender(<PedidoWhatsApp pedido={{ ...PEDIDO, criancas: 1, mare_baixa_de_dia: null }} />);
    expect(screen.queryByText(/maré baixa/i)).not.toBeInTheDocument();
    expect(screen.getByText('2 adultos, 1 criança')).toBeInTheDocument();
  });

  it('abre o WhatsApp com o nome digitado', () => {
    const abrir = vi.spyOn(window, 'open').mockImplementation(() => null);
    render(<PedidoWhatsApp pedido={PEDIDO} />);

    fireEvent.change(screen.getByLabelText(/Seu nome/), { target: { value: '  Ana  ' } });
    fireEvent.click(screen.getByRole('button', { name: /Enviar pedido pelo WhatsApp/ }));

    const [link, alvo] = abrir.mock.calls[0];
    expect(alvo).toBe('_blank');
    const texto = decodeURIComponent(link.split('text=')[1]);
    expect(link.startsWith('https://wa.me/5582999355730?text=')).toBe(true);
    expect(texto).toBe('Olá! Gostaria de reservar um passeio.\n\n*Nome:* Ana\n*Passeio:* Praia do Francês\n*Data:* 20/12/2026');
  });

  it('sem nome, manda o resumo como veio', () => {
    expect(decodeURIComponent(linkComNome(PEDIDO, ' ').split('text=')[1])).toBe(PEDIDO.resumo);
  });
});

// ─── página ───────────────────────────────────────────────────────────────────

describe('SugestaoPage', () => {
  it('conversa, mostra cards do banco e continua com o mesmo id', async () => {
    api.post
      .mockResolvedValueOnce(resposta({
        resposta: 'Recomendo a Praia do Gunga.',
        passeios: [{ id: 16, nome: 'Praia do Gunga', preco: 80, preco_sem_desconto: null }],
      }))
      .mockResolvedValueOnce(resposta({ resposta: 'Pronto! Toque no botão.', pedido: PEDIDO }));
    renderPagina();

    escrever('quero praia');
    expect(await screen.findByText('Recomendo a Praia do Gunga.')).toBeInTheDocument();
    expect(screen.getByText('quero praia')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Ver detalhes' })).toHaveAttribute('href', '/passeios/16');

    escrever('dia 20, 2 adultos');
    expect(await screen.findByText('Seu pedido')).toBeInTheDocument();
    expect(api.post).toHaveBeenLastCalledWith(URL_ASSISTENTE, { mensagem: 'dia 20, 2 adultos', conversa_id: 'c1' });
  });

  it('os exemplos enviam a pergunta', async () => {
    api.post.mockResolvedValue(resposta({ resposta: 'Claro!' }));
    renderPagina();

    fireEvent.click(screen.getByRole('button', { name: 'Prefiro algo cultural, sem praia' }));

    expect(await screen.findByText('Claro!')).toBeInTheDocument();
    expect(api.post).toHaveBeenCalledWith(URL_ASSISTENTE, { mensagem: 'Prefiro algo cultural, sem praia', conversa_id: null });
  });

  it('envia uma vez a pergunta escolhida na página inicial e limpa o estado da navegação', async () => {
    api.post.mockResolvedValue(resposta({ resposta: 'Achei estes passeios.' }));
    const Sonda = () => <span data-testid="estado">{JSON.stringify(useLocation().state)}</span>;
    render(
      <MemoryRouter initialEntries={['/']}>
        <Routes>
          <Route path="/" element={<ChamadaAssistente />} />
          <Route path="/sugestao" element={<><SugestaoPage /><Sonda /></>} />
        </Routes>
      </MemoryRouter>,
    );

    fireEvent.click(screen.getByRole('button', { name: 'Algo cultural, sem praia' }));

    expect(await screen.findByText('Achei estes passeios.')).toBeInTheDocument();
    expect(api.post).toHaveBeenCalledTimes(1);
    expect(api.post).toHaveBeenCalledWith(URL_ASSISTENTE, { mensagem: 'Algo cultural, sem praia', conversa_id: null });
    expect(screen.getByTestId('estado')).toHaveTextContent('null');
  });

  it('Enter envia e Shift+Enter não', async () => {
    api.post.mockResolvedValue(resposta({ resposta: 'ok' }));
    renderPagina();
    const entrada = screen.getByLabelText('Sua mensagem');
    fireEvent.change(entrada, { target: { value: 'oi' } });

    fireEvent.keyDown(entrada, { key: 'Enter', shiftKey: true });
    expect(api.post).not.toHaveBeenCalled();

    fireEvent.keyDown(entrada, { key: 'Enter' });
    expect(await screen.findByText('ok')).toBeInTheDocument();
  });

  it('não envia mensagem vazia', () => {
    renderPagina();
    expect(screen.getByRole('button', { name: /Enviar$/ })).toBeDisabled();
    fireEvent.keyDown(screen.getByLabelText('Sua mensagem'), { key: 'Enter' });
    expect(api.post).not.toHaveBeenCalled();
  });

  it('na busca simples mantém a conversa atual', async () => {
    api.post
      .mockResolvedValueOnce(resposta({ resposta: 'primeira' }))
      .mockResolvedValueOnce(resposta({ resposta: 'busca simples', conversa_id: null, modo: 'busca_simples' }))
      .mockResolvedValueOnce(resposta({ resposta: 'terceira' }));
    renderPagina();

    escrever('a');
    await screen.findByText('primeira');
    escrever('b');
    await screen.findByText('busca simples');
    escrever('c');
    await screen.findByText('terceira');

    expect(api.post).toHaveBeenLastCalledWith(URL_ASSISTENTE, { mensagem: 'c', conversa_id: 'c1' });
  });

  it('mostra o erro e, se a conversa acabou, começa outra', async () => {
    api.post
      .mockResolvedValueOnce(resposta({ resposta: 'oi' }))
      .mockRejectedValueOnce(erroHttp(400, 'Esta conversa chegou ao limite de mensagens. Comece uma nova.'))
      .mockResolvedValueOnce(resposta({ resposta: 'nova', conversa_id: 'c2' }));
    renderPagina();

    escrever('a');
    await screen.findByText('oi');
    escrever('b');
    expect(await screen.findByText(/chegou ao limite/)).toBeInTheDocument();
    escrever('c');
    await screen.findByText('nova');

    expect(api.post).toHaveBeenLastCalledWith(URL_ASSISTENTE, { mensagem: 'c', conversa_id: null });
  });

  it('nova conversa limpa a tela e o id', async () => {
    api.post.mockResolvedValue(resposta({ resposta: 'oi' }));
    renderPagina();
    escrever('a');
    await screen.findByText('oi');

    fireEvent.click(screen.getByRole('button', { name: /Nova conversa/ }));

    expect(screen.queryByText('oi')).not.toBeInTheDocument();
    expect(screen.getByText('Experimente perguntar:')).toBeInTheDocument();
    escrever('b');
    await waitFor(() => expect(api.post).toHaveBeenLastCalledWith(URL_ASSISTENTE, { mensagem: 'b', conversa_id: null }));
  });

  it('recupera a conversa da aba ao recarregar', () => {
    sessionStorage.setItem('gtur-assistente', JSON.stringify({
      conversaId: 'c9', mensagens: [{ papel: 'assistente', texto: 'mensagem guardada' }],
    }));
    renderPagina();
    expect(screen.getByText('mensagem guardada')).toBeInTheDocument();
  });

  it('funciona sem sessionStorage', async () => {
    vi.stubGlobal('sessionStorage', {
      getItem: () => { throw new Error('bloqueado'); },
      setItem: () => { throw new Error('bloqueado'); },
    });
    api.post.mockResolvedValue(resposta({ resposta: 'ok' }));
    renderPagina();
    escrever('oi');
    expect(await screen.findByText('ok')).toBeInTheDocument();
  });

  it('avisa sobre o uso de IA', () => {
    renderPagina();
    expect(screen.getByText(/processadas por um serviço de inteligência artificial/)).toBeInTheDocument();
  });
});

describe('ChamadaAssistente', () => {
  it('apresenta o assistente e leva para a conversa', () => {
    render(<MemoryRouter><ChamadaAssistente /></MemoryRouter>);
    expect(screen.getByRole('heading', { name: 'Não sabe qual passeio escolher?' })).toBeInTheDocument();
    expect(screen.getByText('Confere a maré do dia')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Conversar com o assistente/ })).toHaveAttribute('href', '/sugestao');
    expect(screen.getAllByRole('button')).toHaveLength(3);
  });
});
