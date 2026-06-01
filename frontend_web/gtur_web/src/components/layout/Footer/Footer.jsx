import { MapPin, Phone, Mail, Instagram, Facebook, Youtube, Compass, ChevronRight } from "lucide-react";
import "./Footer.css";
import { Link } from "react-router-dom";

const links = {
  navegacao: [
    { label: "Início", href: "#inicio", tipo: "ancora" },
    { label: "Nossos Passeios", href: "#passeios", tipo: "ancora" },
    { label: "Destinos", href: "#destinos", tipo: "ancora" },
    { label: "Sobre Nós", href: "#sobre", tipo: "ancora" },
    { label: "Contato", href: "#contato", tipo: "ancora" },
  ],
  contato: [
    { icon: MapPin, texto: "Maceió, Alagoas — Brasil" },
    { icon: Phone, texto: "(82) 99935-5730" },
    { icon: Mail, texto: "contato@gtur.com.br" },
  ],
  redes: [
    { icon: Instagram, label: "Instagram", href: "https://www.instagram.com/gturmaceio" },
    { icon: Facebook, label: "Facebook", href: "https://web.facebook.com/gturmaceio" }
  ],
};

export default function Footer() {
  return (
    <footer className="footer">
      <div className="footer-inner">
        <div className="footer-brand">
          <div className="footer-logo">

            <span>GTUR</span>
          </div>
          <p className="footer-tagline">
            Alagoas é uma viagem única, onde cada detalhe conta. Deixe a experiência nas mãos de quem mais entende.
          </p>
          <div className="footer-socials">
            {links.redes.map(({ icon: Icon, label, href }) => (
              <a key={label} href={href} aria-label={label} className="footer-social-link" target="_blank" rel="noopener noreferrer">
                <Icon size={18} strokeWidth={1.8} />
              </a>
            ))}
          </div>
        </div>


        <div className="footer-col">
          <h4 className="footer-col-title">Navegação</h4>
          <ul className="footer-nav-list">
            {links.navegacao.map(({ label, href, tipo }) => (
              <li key={label}>
                {tipo === "rota" ? (
                  <Link to={href} className="footer-nav-link">
                    <ChevronRight size={14} strokeWidth={2} />
                    {label}
                  </Link>
                ) : (
                  <a href={href} className="footer-nav-link">
                    <ChevronRight size={14} strokeWidth={2} />
                    {label}
                  </a>
                )}
              </li>
            ))}
          </ul>
        </div>

        <div className="footer-col">
          <h4 className="footer-col-title">Contato</h4>
          <ul className="footer-contact-list">
            {links.contato.map(({ icon: Icon, texto }) => (
              <li key={texto} className="footer-contact-item">
                <Icon size={16} strokeWidth={1.8} className="footer-contact-icon" />
                <span>{texto}</span>
              </li>
            ))}
          </ul>

          <div className="footer-logos-container">
            <div className="logo-item logo-1"></div>
            <div className="logo-item logo-2"></div>
          </div>
        </div>
      </div>

      <div className="footer-bottom">
        <p>© {new Date().getFullYear()} GTUR. Todos os direitos reservados.</p>
      </div>
    </footer>
  );
}