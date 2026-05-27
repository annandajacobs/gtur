import React from 'react';
import { Tag, ArrowRight } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import './PromoCard.css';

const API_BASE_URL = import.meta.env.VITE_API_URL ?? '';

const PromoCard = ({ combo, isSingle = false }) => {
  const navigate = useNavigate();
  const { id, nome, descricao, preco_original, preco_atual, passeios = [] } = combo;

  const handleDetails = () => {
    navigate(`/detalhes-combo/${id}`);
  };

  const pOriginal = parseFloat(preco_original);
  const pAtual = parseFloat(preco_atual);
  const descontoAtivo = pAtual < pOriginal;

  const rawImage = passeios
    .flatMap(p => p.fotos ?? [])
    .find(f => f?.imagem)?.imagem ?? null;

  const coverImage = rawImage
    ? rawImage.startsWith('http') ? rawImage : `${API_BASE_URL}${rawImage}`
    : null;

  return (
    <div
      className={`promo-card${isSingle ? ' promo-card--single' : ''}`}
      onClick={handleDetails}
    >
      {descontoAtivo && (
        <div className="promo-badge">
          <Tag size={14} />
          <span>OFERTA ATIVA</span>
        </div>
      )}

      {coverImage && (
        <div className="promo-image-wrapper">
          <img src={coverImage} alt={nome} className="promo-image" />
          <div className="promo-image-overlay" />
        </div>
      )}

      <div className={`promo-content${coverImage ? ' promo-content--has-image' : ''}`}>
        <h3>{nome}</h3>
        <p>{descricao}</p>

        <div className="promo-prices">
          {descontoAtivo ? (
            <>
              <span className="price-old">R$ {pOriginal.toFixed(2)}</span>
              <span className="price-new">R$ {pAtual.toFixed(2)}</span>
              <span className="save-tag">
                Economize R$ {(pOriginal - pAtual).toFixed(2)}
              </span>
            </>
          ) : (
            <div className="price-info">
              <span className="price-label">Valor do Combo:</span>
              <span className="price-new">R$ {pOriginal.toFixed(2)}</span>
            </div>
          )}
        </div>

        <button className="promo-button">
          Ver Passeios do Combo <ArrowRight size={18} />
        </button>
      </div>
    </div>
  );
};

export default PromoCard;