/* eslint-disable no-unused-vars */
import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, User, Calendar } from 'lucide-react';
import { getPasseiosById } from '../services/destination.service'; 
import '../styles/reserva.css';

const ReservaPage = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [local, setLocal] = useState(null);
  
  const today = new Date().toISOString().split('T')[0];
  
  const [formData, setFormData] = useState({
    nome: '',
    dataInicio: today,
    dataFim: '',
    pessoas: '1',
    observacoes: ''
  });

  useEffect(() => {
    const fetchLocal = async () => {
      try {
        const res = await getPasseiosById(id);
        setLocal(res);
      } catch (err) {
        console.error("Erro ao buscar local para reserva", err);
      }
    };
    fetchLocal();
  }, [id]);

  const handleChange = (e) => {
    const { name, value } = e.target;

    if (name === 'dataFim' && value < formData.dataInicio) {
      alert("A data de volta não pode ser anterior à data de ida!");
      return;
    }
    
    if (name === 'dataInicio' && formData.dataFim && value > formData.dataFim) {
      setFormData(prev => ({ ...prev, [name]: value, dataFim: '' }));
      return;
    }

    setFormData({ ...formData, [name]: value });
  };

  const formatarDataBR = (data) => {
    if (!data) return "";
    return data.split('-').reverse().join('/');
  };

  const handleEnviarWhats = (e) => {
    e.preventDefault();
    
    const numeroAgencia = "5582999999999"; 
    const saudacao = `Olá! Gostaria de reservar um passeio.`;
    
    const dataIdaBR = formatarDataBR(formData.dataInicio);
    const dataVoltaBR = formatarDataBR(formData.dataFim);

    const detalhes = `*Passeio:* ${local?.nome}\n*Nome:* ${formData.nome}\n*Ida:* ${dataIdaBR}\n*Volta:* ${dataVoltaBR}\n*Quantidade de pessoas:* ${formData.pessoas}\n*Observações:* ${formData.observacoes}`;
    
    const mensagemFinal = encodeURIComponent(`${saudacao}\n\n${detalhes}`);
    window.open(`https://wa.me/${numeroAgencia}?text=${mensagemFinal}`, '_blank');
  };

  return (
    <div className="reserva-page">
      <div className="reserva-container">
        <button onClick={() => navigate(-1)} className="reserva-back-btn">
          <ArrowLeft size={20} /> Voltar para o passeio
        </button>

        <div className="reserva-card">
          <div className="reserva-header">
            {/* Adicionado a classe para travar o tamanho do ícone gigante */}
            <img 
              src="https://upload.wikimedia.org/wikipedia/commons/6/6b/WhatsApp.svg" 
              alt="WhatsApp" 
              className="whatsapp-logo-header"
            />
            <h1>Solicitar Reserva</h1>
            <p>Combine os detalhes do passeio <strong>{local?.nome}</strong> direto pelo WhatsApp.</p>
          </div>

          <form onSubmit={handleEnviarWhats} className="reserva-form">
            <div className="input-group">
              <label><User size={18} /> Seu Nome Completo</label>
              <input 
                type="text" name="nome" required 
                placeholder="Ex: Roberto Junior"
                value={formData.nome} onChange={handleChange} 
              />
            </div>

            <div className="input-row date-row">
              <div className="input-group">
                <label><Calendar size={18} /> Data de Ida</label>
                <input 
                  type="date" name="dataInicio" required 
                  min={today}
                  value={formData.dataInicio} onChange={handleChange} 
                />
              </div>
              <div className="input-group">
                <label><Calendar size={18} /> Data de Volta</label>
                <input 
                  type="date" name="dataFim" required 
                  min={formData.dataInicio || today}
                  value={formData.dataFim} onChange={handleChange} 
                />
              </div>
            </div>

            <div className="input-group">
              <label>Nº de Pessoas</label>
              <input 
                type="number" name="pessoas" min="1" required 
                value={formData.pessoas} onChange={handleChange} 
              />
            </div>

            <div className="input-group">
              <label>Observações</label>
              <textarea 
                name="observacoes" 
                placeholder="Ex: Tenho interesse em mergulho, crianças de colo, etc."
                value={formData.observacoes} onChange={handleChange}
              />
            </div>

            <button type="submit" className="reserva-submit-btn">
              <img 
                src="https://upload.wikimedia.org/wikipedia/commons/6/6b/WhatsApp.svg" 
                alt="WA" 
                className="btn-whatsapp-icon"
              /> 
              Enviar para o WhatsApp
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default ReservaPage;