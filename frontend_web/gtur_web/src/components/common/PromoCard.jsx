import React from 'react';
import { Tag, ArrowRight } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import './PromoCard.css';

const PromoCard = ({ combo }) => {
  const navigate = useNavigate();
  // preco_original e preco_atual vêm calculados do backend via @property
  const { id, nome, descricao, preco_original, preco_atual, tem_promocao_ativa } = combo;

  const handleDetails = () => {
    navigate(`/detalhes-combo/${id}`);
  };

  // Convertendo para número para garantir a comparação
  const pOriginal = parseFloat(preco_original);
  const pAtual = parseFloat(preco_atual);
  const descontoAtivo = pAtual < pOriginal;

  return (
    <div className="promo-card" onClick={handleDetails}>
      {descontoAtivo && (
        <div className="promo-badge">
          <Tag size={14} />
          <span>OFERTA ATIVA</span>
        </div>
      )}
      
      <div className="promo-content">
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