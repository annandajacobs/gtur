import { useState, useRef, useEffect } from 'react';
import { Search, Waves, Compass, Sparkles, Clock, RotateCcw, Loader2 } from 'lucide-react';
import '../styles/sugestao.css';
import { getSugestoes } from '../services/sugestao.service.js';
import { getPasseioById } from '../services/destination.service';
import { useNavigate } from 'react-router-dom';

const PasseioCard = ({ passeio, index }) => {
  const navigate = useNavigate();

  return (
    <div className="sp-card" style={{ animationDelay: `${index * 0.08}s` }}>
      <div className="sp-card-header">
        <span className="sp-card-tag">Sugerido</span>
        {passeio.preco !== undefined && (
          <span className="sp-card-preco">
            {new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(passeio.preco)}
          </span>
        )}
      </div>
      <h3 className="sp-card-nome">{passeio.nome}</h3>
      <p className="sp-card-desc">{passeio.descricao}</p>
      <div className="sp-card-footer">
        {passeio.duracao && (
          <span className="sp-card-duracao">
            <Clock size={13} />
            {passeio.duracao}
          </span>
        )}
        <button
          className="sp-card-btn"
          onClick={() => navigate(`/passeios/${passeio.id}`)}
        >
          Ver detalhes
        </button>
      </div>
    </div>
  );
};

export default function SugestaoPage() {
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [mensagem, setMensagem] = useState('');
  const [sugestoes, setSugestoes] = useState([]);
  const [historico, setHistorico] = useState([]);
  const [fase, setFase] = useState('idle');
  const [erro, setErro] = useState('');
  const textareaRef = useRef(null);
  const resultRef = useRef(null);

  useEffect(() => {
    if (fase === 'resultado' || fase === 'semresultado') {
      resultRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }, [fase]);

  const handleBuscar = async () => {
    if (!input.trim() || loading) return;

    const descricaoAtual = input.trim();
    setLoading(true);
    setFase('loading');
    setSugestoes([]);
    setErro('');

    const novoHistorico = [...historico, { role: 'user', texto: descricaoAtual }];

    try {
      const response = await getSugestoes(descricaoAtual);
      const { sugestoes: ids } = response.data;

      if (!ids || ids.length === 0) {
        setMensagem('Não encontrei passeios com essas características. Tente descrever de outra forma!');
        setHistorico([...novoHistorico, { role: 'assistant', texto: 'Nenhum passeio encontrado.' }]);
        setFase('semresultado');
        setInput('');
        return;
      }

      const passeiosCompletos = await Promise.all(
        ids.map(({ id }) => getPasseioById(id))
      ).then(results => results.filter(Boolean));

      const mensagemIA = `Encontrei ${passeiosCompletos.length} passeio${passeiosCompletos.length > 1 ? 's' : ''} que combinam com o que você procura!`;

      setSugestoes(passeiosCompletos);
      setMensagem(mensagemIA);
      setHistorico([...novoHistorico, { role: 'assistant', texto: mensagemIA }]);
      setFase('resultado');
      setInput('');

    } catch (err) {
      setErro('Ops! Não consegui me conectar ao servidor. Tente novamente.');
      setFase('semresultado');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setInput('');
    setSugestoes([]);
    setMensagem('');
    setFase('idle');
    setHistorico([]);
    setErro('');
    textareaRef.current?.focus();
  };

  const handleKey = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleBuscar();
    }
  };

  return (
    <div className="sp-page">
      <div className="sp-hero">
        <div className="sp-hero-icons" aria-hidden="true">
          <Waves size={28} strokeWidth={1.5} />
          <Compass size={28} strokeWidth={1.5} />
          <Sparkles size={28} strokeWidth={1.5} />
        </div>
        <h1 className="sp-title">Qual experiência você procura?</h1>
        <p className="sp-subtitle">
          Descreva o que imagina — praia, aventura, cultura, tranquilidade — e a gente encontra o passeio ideal pra você.
        </p>
      </div>

      <div className="sp-input-area">
        {historico.length > 0 && (
          <div className="sp-historico">
            {historico.map((h, i) => (
              <div key={i} className={`sp-historico-item sp-historico-${h.role}`}>
                <span className="sp-historico-label">{h.role === 'user' ? 'Você' : 'Gtur'}</span>
                <span className="sp-historico-texto">{h.texto}</span>
              </div>
            ))}
          </div>
        )}

        <div className="sp-textarea-wrap">
          <textarea
            ref={textareaRef}
            className="sp-textarea"
            placeholder={
              fase === 'semresultado'
                ? 'Conte mais detalhes sobre o que você procura...'
                : 'Ex: quero algo na beira do mar, tranquilo, bom pra família...'
            }
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKey}
            rows={3}
            disabled={loading}
          />
          <button
            className="sp-btn-buscar"
            onClick={handleBuscar}
            disabled={!input.trim() || loading}
          >
            {loading ? (
              <Loader2 size={18} className="sp-spinner" aria-label="Carregando" />
            ) : (
              <>
                <Search size={16} />
                {fase === 'semresultado' ? 'Tentar novamente' : 'Buscar passeios'}
              </>
            )}
          </button>
        </div>
        <p className="sp-hint">Pressione Enter para buscar · Shift+Enter para nova linha</p>
      </div>

      <div ref={resultRef}>
        {fase === 'loading' && (
          <div className="sp-loading-state">
            <div className="sp-loading-dots">
              <span /><span /><span />
            </div>
            <p>Procurando o passeio perfeito pra você...</p>
          </div>
        )}

        {erro && (
          <div className="sp-mensagem sp-mensagem-semresultado">
            <span className="sp-mensagem-icon"><Search size={18} strokeWidth={1.5} /></span>
            <p>{erro}</p>
          </div>
        )}

        {(fase === 'resultado' || fase === 'semresultado') && mensagem && !erro && (
          <div className={`sp-mensagem sp-mensagem-${fase}`}>
            <span className="sp-mensagem-icon">
              {fase === 'resultado'
                ? <Sparkles size={18} strokeWidth={1.5} />
                : <Search size={18} strokeWidth={1.5} />
              }
            </span>
            <p>{mensagem}</p>
          </div>
        )}

        {fase === 'resultado' && sugestoes.length > 0 && (
          <div className="sp-resultados">
            <div className="sp-cards-grid">
              {sugestoes.map((p, i) => (
                <PasseioCard key={p.id} passeio={p} index={i} />
              ))}
            </div>
            <button className="sp-btn-reset" onClick={handleReset}>
              <RotateCcw size={14} />
              Buscar outro tipo de passeio
            </button>
          </div>
        )}
      </div>
    </div>
  );
}