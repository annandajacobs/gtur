// src/pages/ComboDetailsPage.jsx
import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom'; // Adicionado useNavigate
import { getComboById } from '../services/combo.service';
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

  // Função auxiliar corrigida de forma estrita substituindo o caractere 'p' incorreto por 'passeio'
  const getFotoPasseio = (passeio) => {
    const fallback = "/media/lugares/placeholder.jpeg";
    if (!passeio) return fallback;
    
    const fotoRaw = passeio.fotos && passeio.fotos.length > 0 
      ? passeio.fotos[0].imagem 
      : passeio.foto;
      
    if (!fotoRaw) return fallback;
    
    if (fotoRaw.startsWith('http://') || fotoRaw.startsWith('https://')) {
      return fotoRaw;
    }
    
    const baseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
    return `${baseUrl}${fotoRaw.startsWith('/') ? '' : '/'}${fotoRaw}`;
  };

  return (
    <div className="combo-details-page">
      <button onClick={() => navigate(-1)} className="back-btn">
        <ArrowLeft size={20} /> Voltar para promoções
      </button>

      <h1 className="combo-title">{combo.nome}</h1>
      <p className="combo-description">{combo.descricao}</p>

      {/* SEÇÃO DOS PASSEIOS ASSOCIADOS COM REDIRECIONAMENTO AO CLICAR */}
      <div className="passeios-inclusos">
        <h3>O que está incluso neste combo:</h3>
        
        <div className="passeios-cards-grid">
          {combo.passeios?.map((p) => {
            const fotoUrl = getFotoPasseio(p);

            return (
              <div 
                key={p.id} 
                className="passeio-associated-card clickable"
                onClick={() => navigate(`/passeios/${p.id}`)} // Redireciona para a página de detalhes do passeio individual
                title={`Ver detalhes de ${p.nome}`}
              >
                <div className="card-image-wrapper">
                  <img 
                    src={fotoUrl} 
                    alt={p.nome} 
                    className="passeio-card-image"
                    onError={(e) => { e.target.src = "/media/lugares/placeholder.jpeg"; }}
                  />
                </div>
                <div className="passeio-card-content-box">
                  <div className="passeio-card-title-row">
                    <CheckCircle size={18} color="#10b981" className="check-icon" />
                    <h4 className="passeio-nome-card">{p.nome}</h4>
                  </div>
                  <p className="passeio-descricao-card">
                    {p.descricao?.length > 100 
                      ? `${p.descricao.substring(0, 100)}...` 
                      : p.descricao}
                  </p>
                  <div className="passeio-card-meta-info">
                    <span className="lugar-origem">{p.lugar?.nome || "Maceió, AL"}</span>
                  </div>
                </div>
              </div>
            );
          })}
          
          {(!combo.passeios || combo.passeios.length === 0) && (
            <p>Nenhum passeio vinculado a este combo.</p>
          )}
        </div>
      </div>

      <div className="price-box">
        <h2>Por apenas: R$ {parseFloat(combo.preco_atual).toFixed(2)}</h2>
        <a href="https://api.whatsapp.com/send/?phone=%2B5582999355730&text&type=phone_number&app_absent=0"
          target="_blank"
          rel="noopener noreferrer"
          className="book-btn-large">
          <MessageCircle size={20} />
          Reservar Agora via WhatsApp
        </a>
      </div>
    </div>
  );
}

export default ComboDetailsPage;