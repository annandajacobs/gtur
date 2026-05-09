/* eslint-disable no-unused-vars */
import React from 'react';
import logo from '../../../images/logo-nova-maior.webp';
import { Home, MapPin, Heart, User, Menu, X, Sparkles } from 'lucide-react';
import { Link, useLocation } from 'react-router-dom';
import { useApp } from '../../../hooks/useApp';
import './Header.css';

const Header = () => {
  const { menuOpen, setMenuOpen } = useApp();
  const location = useLocation();

  const navItems = [
    { to: "/", label: "Início", icon: Home },
    { to: "/mapa", label: "Mapa", icon: MapPin },
    { to: "/sugestao", label: "Sugestões", icon: Sparkles },
    { to: "/favoritos", label: "Favoritos", icon: Heart },
    { to: "/perfil", label: "Perfil", icon: User },
  ];

  const isActive = (path) => location.pathname === path;

  return (
    <header className="header">
      <div className="header-container">

        <Link to="/" className="logo-section">
          <img
            src={logo}
            alt="Gtur - Explore os melhores lugares"
            className="logo-image"
            style={{ height: '48px', width: 'auto' }}
          />
        </Link>

        <nav className="nav-desktop">
          {navItems.map(({ to, label, icon: Icon }) => (
            <Link
              key={to}
              to={to}
              className={`nav-link ${isActive(to) ? 'active' : ''} ${to === '/sugestao' ? 'nav-link-sugestao' : ''}`}
            >
              <Icon size={20} />
              <span>{label}</span>
            </Link>
          ))}
        </nav>

        <button
          onClick={() => setMenuOpen(!menuOpen)}
          className="menu-toggle"
          aria-label="Toggle menu"
        >
          {menuOpen ? <X size={24} /> : <Menu size={24} />}
        </button>
      </div>

      {menuOpen && (
        <nav className="nav-mobile">
          {navItems.map(({ to, label, icon: Icon }) => (
            <Link
              key={to}
              to={to}
              onClick={() => setMenuOpen(false)}
              className={`nav-mobile-link ${isActive(to) ? 'active' : ''} ${to === '/sugestao' ? 'nav-mobile-link-sugestao' : ''}`}
            >
              <Icon size={20} />
              <span>{label}</span>
            </Link>
          ))}
        </nav>
      )}
    </header>
  );
};

export default Header;