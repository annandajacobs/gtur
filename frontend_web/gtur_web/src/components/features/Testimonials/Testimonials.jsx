import { Star, Quote } from 'lucide-react';
import './Testimonials.css';

const MOCK_TESTIMONIALS = [
  {
    id: 1,
    texto: "Passeio incrível! O guia foi super atencioso e os lugares são de tirar o fôlego. Com certeza voltarei a Alagoas.",
    nome: "Ana Paula S.",
    estrelas: 5,
  },
  {
    id: 2,
    texto: "Melhor experiência de viagem que já tive. A organização foi impecável do início ao fim.",
    nome: "Carlos Mendes",
    estrelas: 5,
  },
  {
    id: 3,
    texto: "As praias de Alagoas são maravilhosas e a Gtur tornou tudo ainda mais especial. Super recomendo!",
    nome: "Fernanda Lima",
    estrelas: 5,
  },
];

const Testimonials = () => {
  return (
    <section className="testimonials-section">
      <div className="testimonials-container">

        <div className="testimonials-header">
          <h2 className="section-title">O que dizem nossos viajantes</h2>
          <p className="section-subtitle">Experiências reais de quem explorou Alagoas com a gente</p>
        </div>

        <div className="testimonials-grid">
          {MOCK_TESTIMONIALS.map((item) => (
            <div key={item.id} className="testimonial-card">
              <Quote className="quote-icon" size={32} />
              <p className="testimonial-text">"{item.texto}"</p>
              <div className="testimonial-footer">
                <span className="testimonial-name">{item.nome}</span>
                <div className="testimonial-stars">
                  {[...Array(item.estrelas)].map((_, i) => (
                    <Star key={i} size={16} fill="#fbbf24" color="#fbbf24" />
                  ))}
                </div>
              </div>
            </div>
          ))}
        </div>

      </div>
    </section>
  );
};

export default Testimonials;