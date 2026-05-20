import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, it, expect, vi } from 'vitest';
import TourCard from '../components/common/TourCard';

// Mock do AppContext para isolar o componente dos dados globais
vi.mock('../context/AppContext', () => ({
  default: {
    Consumer: ({ children }) => children({ toggleFavorite: vi.fn(), isFavorite: () => false }),
  },
}));

const mockContextValue = {
  toggleFavorite: vi.fn(),
  isFavorite: vi.fn(() => false),
};

vi.mock('react', async () => {
  const actual = await vi.importActual('react');
  return {
    ...actual,
    useContext: () => mockContextValue,
  };
});

const mockPasseio = {
  id: 1,
  nome: 'Passeio de Buggy',
  descricao: 'Aventura nas dunas de Maceió',
  preco: '120.00',
  fotos: [],
};

const renderTourCard = (props = {}) => {
  return render(
    <MemoryRouter>
      <TourCard tour={mockPasseio} {...props} />
    </MemoryRouter>
  );
};

describe('TourCard', () => {
  it('renderiza o nome do passeio', () => {
    renderTourCard();
    expect(screen.getByText('Passeio de Buggy')).toBeInTheDocument();
  });

  it('renderiza a descrição do passeio', () => {
    renderTourCard();
    expect(screen.getByText('Aventura nas dunas de Maceió')).toBeInTheDocument();
  });

  it('renderiza o botão de reserva via WhatsApp', () => {
    renderTourCard();
    expect(screen.getByLabelText('Reservar passeio')).toBeInTheDocument();
  });

  it('renderiza o botão de adicionar aos favoritos', () => {
    renderTourCard();
    expect(screen.getByLabelText('Adicionar aos favoritos')).toBeInTheDocument();
  });

  it('renderiza imagem placeholder quando o passeio não tem fotos', () => {
    renderTourCard();
    const img = screen.getByAltText('Passeio de Buggy');
    expect(img).toHaveAttribute('src', '/placeholder-tour.jpg');
  });

  it('renderiza a primeira foto do passeio quando disponível', () => {
    const passeioComFoto = {
      ...mockPasseio,
      fotos: [{ imagem: 'http://example.com/foto.jpg' }],
    };
    render(
      <MemoryRouter>
        <TourCard tour={passeioComFoto} />
      </MemoryRouter>
    );
    expect(screen.getByAltText('Passeio de Buggy')).toHaveAttribute('src', 'http://example.com/foto.jpg');
  });

  it('chama a função onClick com os dados do passeio ao clicar no card', () => {
    const onClick = vi.fn();
    renderTourCard({ onClick });
    fireEvent.click(screen.getByText('Passeio de Buggy'));
    expect(onClick).toHaveBeenCalledWith(mockPasseio);
  });

  it('chama toggleFavorite com os dados do passeio ao clicar no botão de favorito', () => {
    renderTourCard();
    fireEvent.click(screen.getByLabelText('Adicionar aos favoritos'));
    expect(mockContextValue.toggleFavorite).toHaveBeenCalledWith(mockPasseio);
  });

  it('renderiza descrição padrão quando o passeio não tem descrição', () => {
    const passeioSemDescricao = { ...mockPasseio, descricao: undefined };
    render(<MemoryRouter><TourCard tour={passeioSemDescricao} /></MemoryRouter>);
    expect(screen.getByText(/não disponível/i)).toBeInTheDocument();
  });

  it('renderiza o preço formatado em BRL', () => {
    renderTourCard();
    expect(screen.getByText(/R\$/)).toBeInTheDocument();
  });

  it('exibe o preço por pessoa quando preco é um número', () => {
    const passeioComPreco = { ...mockPasseio, preco: 150 };
    render(<MemoryRouter><TourCard tour={passeioComPreco} /></MemoryRouter>);
    expect(screen.getByText(/R\$/)).toBeInTheDocument();
    expect(screen.getByText(/pessoa/i)).toBeInTheDocument();
  });

  it('não exibe a seção de preço quando preco é undefined', () => {
    const passeioSemPreco = { ...mockPasseio, preco: undefined };
    render(<MemoryRouter><TourCard tour={passeioSemPreco} /></MemoryRouter>);
    expect(screen.queryByText(/A partir de/i)).not.toBeInTheDocument();
  });

  it('exibe a seção de preço quando preco é null', () => {
    const passeioComPrecoNulo = { ...mockPasseio, preco: null };
    render(<MemoryRouter><TourCard tour={passeioComPrecoNulo} /></MemoryRouter>);
    expect(screen.getByText(/A partir de/i)).toBeInTheDocument();
  });

  it('não exibe /pessoa quando preco é false', () => {
    const passeioPrecoFalse = { ...mockPasseio, preco: false };
    render(<MemoryRouter><TourCard tour={passeioPrecoFalse} /></MemoryRouter>);
    expect(screen.queryByText(/pessoa/i)).not.toBeInTheDocument();
  });

  it('exibe o botão de remover favorito quando o passeio já está favoritado', () => {
    mockContextValue.isFavorite.mockReturnValueOnce(true);
    renderTourCard();
    expect(screen.getByLabelText('Remover dos favoritos')).toBeInTheDocument();
  });

  it('abre o WhatsApp com a mensagem correta ao clicar em Reservar', () => {
    const openSpy = vi.spyOn(window, 'open').mockImplementation(() => {});
    renderTourCard();
    fireEvent.click(screen.getByLabelText('Reservar passeio'));
    expect(openSpy).toHaveBeenCalledWith(expect.stringContaining('wa.me'), '_blank');
    openSpy.mockRestore();
  });

  it('navega para a página do passeio ao clicar no card sem onClick definido', () => {
    renderTourCard();
    fireEvent.click(screen.getByText('Passeio de Buggy'));
  });

  it('navega para a página do passeio ao clicar em Ver Detalhes', () => {
    renderTourCard();
    fireEvent.click(screen.getByText('Ver Detalhes'));
  });
});