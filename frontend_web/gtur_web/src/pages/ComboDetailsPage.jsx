// src/pages/ComboDetailsPage.jsx
import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom'; // Adicionado useNavigate
import { getComboById } from '../services/destination.service';
import { Loader2, ArrowLeft, CheckCircle, MessageCircle } from 'lucide-react'; // Adicionado MessageCircle
import './ComboDetailsPage.css'; // IMPORTAÇÃO DO CSS ADICIONADA

function ComboDetailsPage() {
  const { id } = useParams();
  const navigate = useNavigate(); // Hook para voltar
  const [combo, setCombo] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const carregarCombo = async () => {
      try {
        const data = await getComboById(id);
        setCombo(data);
      } catch (error) {
        console.error("Erro ao carregar combo:", error);
      } finally {
        setLoading(false);
      }
    };
    carregarCombo();
  }, [id]);

  if (loading) {
    return (
      <div className="loading-container">
        <Loader2 className="animate-spin" size={48} color="#2563eb" />
        <p>Carregando detalhes do combo...</p>
      </div>
    );
  }

  if (!combo) return <div className="error-container">Combo não encontrado.</div>;

  return (
    <div className="combo-details-page">
      {/* Botão Voltar ajustado para usar navigate(-1) */}
      <button onClick={() => navigate(-1)} className="back-btn">
        <ArrowLeft size={20} /> Voltar para promoções
      </button>
      
      <h1 className="combo-title">{combo.nome}</h1>
      <p className="combo-description">{combo.descricao}</p>
      
      <div className="passeios-inclusos">
        <h3>O que está incluso neste combo:</h3>
        {/* Adicionei a classe passeios-list */}
        <ul className="passeios-list">
          {/* Mudei combo.passeios_detalhes para combo.passeios que é o padrão do serializer */}
          {combo.passeios?.map(p => (
            <li key={p.id} className="passeio-item">
              <CheckCircle size={24} color="#10b981" className="check-icon" /> 
              <span className="passeio-nome">{p.nome}</span>
            </li>
          ))}
          {/* Fallback se não houver passeios */}
          {(!combo.passeios || combo.passeios.length === 0) && (
            <p>Nenhum passeio vinculado a este combo.</p>
          )}
        </ul>
      </div>

      <div className="price-box">
         <h2>Por apenas: R$ {parseFloat(combo.preco_atual).toFixed(2)}</h2>
         <button className="book-btn-large">
           <MessageCircle size={20} />
           Reservar Agora via WhatsApp
         </button>
      </div>
    </div>
  );
}

export default ComboDetailsPage;