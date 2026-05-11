import React from "react";
import { Heart, ArrowRight } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { useFavorites } from "../../hooks/useFavorites";
import { getImageUrl } from '../../utils/imageUrl';
import "./FavoriteCard.css";

export default function FavoriteCard({ lugar }) {
  const navigate = useNavigate();
  const { toggleFavorite, isFavorite } = useFavorites();

  // O lugar aqui já vem "limpo" do Contexto (favoritePlaces)
  const favorite = isFavorite(lugar);

  const imageSrc = lugar.imagem || (lugar.fotos?.[0] ? getImageUrl(lugar.fotos[0]) : "/placeholder-image.jpg");

  const handleCardClick = () => {
    const rota = (lugar.preco !== undefined || lugar.isPasseio) ? `/passeios/${lugar.id}` : `/detalhes/${lugar.id}`;
    navigate(rota);
  };

  const handleFavoriteClick = async (e) => {
    e.stopPropagation();
    await toggleFavorite(lugar);
  };

  return (
    <div className="place-card" onClick={handleCardClick}>
      <div className="place-image-wrapper">
        <img src={imageSrc} alt={lugar.nome} className="place-image" />
        <div className="image-overlay"></div>
        <div className="hover-overlay">
          <div className="view-details-btn">
            <span>Ver Detalhes</span>
            <ArrowRight size={18} />
          </div>
        </div>
        <button className="favorite-btn" onClick={handleFavoriteClick} type="button">
          <Heart
            size={22}
            fill={favorite ? "#ef4444" : "none"}
            color={favorite ? "#ef4444" : "#ffffff"}
            strokeWidth={2}
          />
        </button>
      </div>
      <div className="place-content">
        <h3 className="place-title">{lugar.nome}</h3>
      </div>
    </div>
  );
}