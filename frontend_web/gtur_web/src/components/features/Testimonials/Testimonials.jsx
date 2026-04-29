import { useEffect, useState } from 'react';
import { Star, Quote } from 'lucide-react';
import { api } from '../../../services/api';
import './Testimonials.css';

const Testimonials = () => {
  const [testimonials, setTestimonials] = useState([]);
  

  useEffect(() => {
    api.get('/api/avaliacoes-passeio/')
      .then(res => setTestimonials(res.data))
      .catch(() => setTestimonials([]));
  }, []);

  return (
    <section className="testimonials-section">
      <div className="testimonials-container">
        
        <div className="testimonials-header">
          <h2 className="section-title">O que dizem nossos viajantes</h2>
          <p className="section-subtitle">Experiências reais de quem explorou Alagoas com a gente</p>
        </div>

        <div className="testimonials-grid">
          {testimonials.map((item) => (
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