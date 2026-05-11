import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, it, expect, vi } from 'vitest';
import Header from '../components/layout/Header';

// Mock do hook useApp para controlar o estado do menu nos testes
const mockSetMenuOpen = vi.fn();
let mockMenuOpen = false;

vi.mock('../hooks/useApp', () => ({
  useApp: () => ({ menuOpen: mockMenuOpen, setMenuOpen: mockSetMenuOpen }),
}));

const renderHeader = (path = '/') => {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <Header />
    </MemoryRouter>
  );
};

describe('Header', () => {
  it('renderiza o logo da aplicação', () => {
    renderHeader();
    expect(screen.getByAltText(/gtur/i)).toBeInTheDocument();
  });

  it('renderiza todos os itens de navegação', () => {
    renderHeader();
    expect(screen.getByText('Início')).toBeInTheDocument();
    expect(screen.getByText('Mapa')).toBeInTheDocument();
    expect(screen.getByText('Sugestões')).toBeInTheDocument();
    expect(screen.getByText('Favoritos')).toBeInTheDocument();
    expect(screen.getByText('Perfil')).toBeInTheDocument();
  });

  it('renderiza o botão de toggle do menu mobile', () => {
    renderHeader();
    expect(screen.getByLabelText('Toggle menu')).toBeInTheDocument();
  });

  it('link Início aponta para a rota /', () => {
    renderHeader();
    const link = screen.getByText('Início').closest('a');
    expect(link).toHaveAttribute('href', '/');
  });

  it('link Mapa aponta para a rota /mapa', () => {
    renderHeader();
    const link = screen.getByText('Mapa').closest('a');
    expect(link).toHaveAttribute('href', '/mapa');
  });

  it('link Sugestões aponta para a rota /sugestao', () => {
    renderHeader();
    const link = screen.getByText('Sugestões').closest('a');
    expect(link).toHaveAttribute('href', '/sugestao');
  });

  it('link Favoritos aponta para a rota /favoritos', () => {
    renderHeader();
    const link = screen.getByText('Favoritos').closest('a');
    expect(link).toHaveAttribute('href', '/favoritos');
  });

  it('link Perfil aponta para a rota /perfil', () => {
    renderHeader();
    const link = screen.getByText('Perfil').closest('a');
    expect(link).toHaveAttribute('href', '/perfil');
  });

  it('link da rota atual recebe a classe active', () => {
    renderHeader('/mapa');
    const link = screen.getByText('Mapa').closest('a');
    expect(link).toHaveClass('active');
  });

  it('link de sugestões recebe a classe nav-link-sugestao', () => {
    renderHeader();
    const link = screen.getByText('Sugestões').closest('a');
    expect(link).toHaveClass('nav-link-sugestao');
  });

  it('chama setMenuOpen ao clicar no botão de toggle', () => {
    renderHeader();
    fireEvent.click(screen.getByLabelText('Toggle menu'));
    expect(mockSetMenuOpen).toHaveBeenCalled();
  });

  it('exibe o menu mobile quando menuOpen está ativo', () => {
    mockMenuOpen = true;
    renderHeader();
    const linksMenuMobile = document.querySelectorAll('.nav-mobile-link');
    expect(linksMenuMobile.length).toBeGreaterThan(0);
    mockMenuOpen = false;
  });

  it('fecha o menu mobile ao clicar em um link', () => {
    mockMenuOpen = true;
    renderHeader();
    const linksMenuMobile = document.querySelectorAll('.nav-mobile-link');
    fireEvent.click(linksMenuMobile[0]);
    expect(mockSetMenuOpen).toHaveBeenCalledWith(false);
    mockMenuOpen = false;
  });

  it('link de sugestões no menu mobile recebe a classe nav-mobile-link-sugestao', () => {
    mockMenuOpen = true;
    renderHeader();
    const linkSugestaoMobile = document.querySelector('.nav-mobile-link-sugestao');
    expect(linkSugestaoMobile).toBeInTheDocument();
    mockMenuOpen = false;
  });

  it('link ativo no menu mobile recebe a classe active', () => {
    mockMenuOpen = true;
    renderHeader('/mapa');
    const linkMapaMobile = Array.from(document.querySelectorAll('.nav-mobile-link'))
      .find(el => el.textContent.includes('Mapa'));
    expect(linkMapaMobile).toHaveClass('active');
    mockMenuOpen = false;
  });

  it('exibe ícone de fechar quando o menu está aberto', () => {
    mockMenuOpen = true;
    renderHeader();
    expect(document.querySelector('.menu-toggle svg')).toBeInTheDocument();
    mockMenuOpen = false;
  });
});