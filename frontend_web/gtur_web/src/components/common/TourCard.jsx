import React, { useContext } from 'react';
import { Heart, ArrowRight, Calendar, Clock, MapPin } from 'lucide-react';
import AppContext from '../../context/AppContext';
import { useNavigate } from 'react-router-dom';
import { getImageUrl } from '../../utils/imageUrl';
import './TourCard.css';

export default function TourCard({ tour, onClick }) {
  const { toggleFavorite, isFavorite } = useContext(AppContext);
  const navigate = useNavigate();
  const favorite = isFavorite(tour);

  const handleFavoriteClick = (e) => {
    e.stopPropagation();
    toggleFavorite(tour);
  };

  const handleCardClick = () => {
    if (onClick) {
      onClick(tour);
    } else {
      navigate(`/passeios/${tour._id}`);
    }
  };

  const handleBookWhatsApp = (e) => {
    e.stopPropagation();
    
    const message = `Olá! Gostaria de reservar o passeio cultural: ${tour.nome}${tour.preco ? ` - R$ ${tour.preco}` : ''}. Poderia me passar mais informações?`;
    const encodedMessage = encodeURIComponent(message);
    
    const whatsappNumber = "5511999999999";

    window.open(`https://wa.me/${whatsappNumber}?text=${encodedMessage}`, '_blank');
  };

  const formatPrice = (price) => {
    if (!price && price !== 0) return null;
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL'
    }).format(price);
  };

  return (
    <div className="cultural-tour-card" onClick={handleCardClick}>
      <div className="tour-image-wrapper">
        <img
          src={
            tour.fotos?.[0]
              ? getImageUrl(tour.fotos[0])
              : '/placeholder-tour.jpg'
          }
          alt={tour.nome}
          className="tour-image"
          loading="lazy"
        />
        <div className="tour-image-overlay"></div>
        <div className="tour-hover-overlay">
          <div
            className="quick-view-btn"
            onClick={(e) => {
              e.stopPropagation();
              navigate(`/passeios/${tour.id}`);
            }}
          >
            <span>Ver Detalhes</span>
            <ArrowRight size={18} />
          </div>
        </div>
        <button
          className="tour-favorite-btn"
          onClick={handleFavoriteClick}
          aria-label={favorite ? 'Remover dos favoritos' : 'Adicionar aos favoritos'}
        >
          <Heart
            size={20}
            className={favorite ? 'favorite-active' : 'favorite-inactive'}
          />
        </button>
      </div>
      
      <div className="tour-content">
        <h3 className="tour-title">{tour.nome}</h3>
        
        <p className="tour-description">
          {tour.descricao || "Descrição do passeio cultural não disponível."}
        </p>
        
        <div className="tour-footer">
          {tour.preco !== undefined && (
            <div className="tour-price">
              <span className="price-label">A partir de</span>
              <span className="price-value">
                {formatPrice(tour.preco)}
                {tour.preco !== false && <small>/pessoa</small>}
              </span>
            </div>
          )}
          
          <button 
            className="book-btn" 
            onClick={handleBookWhatsApp}
            aria-label="Reservar passeio"
          >
            <span>Reservar</span>
            <ArrowRight size={16} />
          </button>
        </div>
      </div>
    </div>
  );
}