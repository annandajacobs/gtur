import React, { useState } from 'react';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import DestinationCard from './DestinosCard';
import TourCard from './TourCard';
import { getImageUrl } from '../../utils/imageUrl';
import './Carousel.css';

const Carousel = ({ items, onItemClick, cardType = 'destination' }) => {
  const [currentIndex, setCurrentIndex] = useState(0);

  const getItemsPerPage = () => {
    if (window.innerWidth >= 1280) return 4;
    if (window.innerWidth >= 1024) return 3;
    if (window.innerWidth >= 640) return 2;
    return 1;
  };

  const [itemsPerPage, setItemsPerPage] = useState(getItemsPerPage());

  React.useEffect(() => {
    const handleResize = () => {
      setItemsPerPage(getItemsPerPage());
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  const nextSlide = () => {
    setCurrentIndex((prev) => {
      const nextIndex = prev + itemsPerPage;
      return nextIndex >= items.length ? 0 : nextIndex;
    });
  };

  const prevSlide = () => {
    setCurrentIndex((prev) => {
      const prevIndex = prev - itemsPerPage;
      return prevIndex < 0 ? Math.max(0, items.length - itemsPerPage) : prevIndex;
    });
  };

  const placeholder = cardType === 'destination' ? '/placeholder-image.jpg' : '/placeholder-tour.jpg';

  const itemsWithImages = items.map(item => ({
    ...item,
    fotos: item.fotos?.length > 0
      ? [{ imagem: getImageUrl(item.fotos[0]) }]
      : [{ imagem: placeholder }]
  }));

  const visibleItems = itemsWithImages.slice(currentIndex, currentIndex + itemsPerPage);

  const renderCard = (item, index) => {
    const uniqueKey = `${item.id || 'item'}-${currentIndex}-${index}`;

    if (cardType === 'tour') {
      return (
        <TourCard
          key={uniqueKey}
          tour={item}
          onClick={onItemClick}
        />
      );
    }
    return (
      <DestinationCard
        key={uniqueKey}
        destino={item}
        onClick={onItemClick}
      />
    );
  };

  if (!items || items.length === 0) {
    return null;
  }

  return (
    <div className="carousel-container">
      <div className="carousel-grid">
        {visibleItems.map((item, index) => renderCard(item, index))}
      </div>

      {items.length > itemsPerPage && (
        <div className="carousel-controls">
          <button
            onClick={prevSlide}
            disabled={currentIndex === 0}
            className="carousel-btn"
            aria-label="Anterior"
          >
            <ChevronLeft size={24} />
          </button>
          <button
            onClick={nextSlide}
            disabled={currentIndex + itemsPerPage >= items.length}
            className="carousel-btn"
            aria-label="Próximo"
          >
            <ChevronRight size={24} />
          </button>
        </div>
      )}

      {items.length > itemsPerPage && (
        <div className="carousel-indicators">
          {Array.from({ length: Math.ceil(items.length / itemsPerPage) }).map((_, idx) => (
            <div
              key={idx}
              className={`indicator-dot ${Math.floor(currentIndex / itemsPerPage) === idx ? 'active' : ''
                }`}
            />
          ))}
        </div>
      )}
    </div>
  );
};

export default Carousel;