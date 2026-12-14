import { useEffect, useRef, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { Compass, Loader2, RotateCcw, Send, Sparkles, Waves } from 'lucide-react';
import '../styles/sugestao.css';
import { enviarMensagem, descreverErro } from '../services/assistente.service.js';
import PasseioSugerido from '../components/features/Assistente/PasseioSugerido';
import PedidoWhatsApp from '../components/features/Assistente/PedidoWhatsApp';

const CHAVE_SESSAO = 'gtur-assistente';
const TAMANHO_MAXIMO = 1000;

const EXEMPLOS = [
  'Quero uma praia tranquila com piscinas naturais para ir com crianças',
  'Prefiro algo cultural, sem praia',
  'Qual o passeio mais barato?',
];

// A conversa fica guardada só nesta aba: some quando ela é fechada.
const carregarSessao = () => {
  try {
    return JSON.parse(sessionStorage.getItem(CHAVE_SESSAO)) || { conversaId: null, mensagens: [] };
  } catch {
    return { conversaId: null, mensagens: [] };
  }
};

const salvarSessao = (sessao) => {
  try {
    sessionStorage.setItem(CHAVE_SESSAO, JSON.stringify(sessao));
  } catch {
    // Sem sessionStorage (modo privado, por exemplo), a conversa só não sobrevive ao recarregar.
  }
};

const Mensagem = ({ mensagem }) => {
  if (mensagem.papel === 'usuario') {
    return (
      <div className="as-msg as-msg-usuario">
        <p>{mensagem.texto}</p>
      </div>
    );
  }

  return (
    <div className={`as-msg as-msg-assistente ${mensagem.erro ? 'as-msg-erro' : ''}`}>
      <span className="as-msg-autor">Gtur</span>
      <p>{mensagem.texto}</p>
      {mensagem.passeios?.length > 0 && (
        <div className="as-cards">
          {mensagem.passeios.map((passeio) => (
            <PasseioSugerido key={passeio.id} passeio={passeio} />
          ))}
        </div>
      )}
      {mensagem.pedido && <PedidoWhatsApp pedido={mensagem.pedido} />}
    </div>
  );
};

export default function SugestaoPage() {
  const [sessao, setSessao] = useState(carregarSessao);
  const [input, setInput] = useState('');
  const [enviando, setEnviando] = useState(false);
  const fimRef = useRef(null);
  const textareaRef = useRef(null);

  const { conversaId, mensagens } = sessao;

  useEffect(() => {
    salvarSessao(sessao);
  }, [sessao]);

  useEffect(() => {
    fimRef.current?.scrollIntoView?.({ behavior: 'smooth', block: 'end' });
  }, [mensagens.length, enviando]);

  const adicionar = (mensagem, novoId = conversaId) =>
    setSessao((atual) => ({ conversaId: novoId, mensagens: [...atual.mensagens, mensagem] }));

  const enviar = async (texto) => {
    const mensagem = texto.trim();
    if (!mensagem || enviando) return;

    adicionar({ papel: 'usuario', texto: mensagem });
    setInput('');
    setEnviando(true);

    try {
      const resposta = await enviarMensagem(mensagem, conversaId);
      adicionar(
        {
          papel: 'assistente',
          texto: resposta.resposta,
          passeios: resposta.passeios,
          pedido: resposta.pedido,
          modo: resposta.modo,
        },
        // Na busca simples o servidor não cria conversa: mantém a atual.
        resposta.conversa_id ?? conversaId,
      );
    } catch (error) {
      const { texto: erro, reiniciar } = descreverErro(error);
      adicionar({ papel: 'assistente', texto: erro, erro: true }, reiniciar ? null : conversaId);
    } finally {
      setEnviando(false);
      textareaRef.current?.focus();
    }
  };

  const novaConversa = () => {
    setSessao({ conversaId: null, mensagens: [] });
    setInput('');
    textareaRef.current?.focus();
  };

  // Pergunta escolhida em outra página (ex.: os exemplos da página inicial): envia uma vez
  // e limpa o estado da navegação, para recarregar a página não mandar de novo.
  const location = useLocation();
  const navigate = useNavigate();
  const perguntaInicial = useRef(location.state?.pergunta);
  useEffect(() => {
    const pergunta = perguntaInicial.current;
    if (!pergunta) return;
    perguntaInicial.current = null;
    navigate(location.pathname, { replace: true, state: null });
    enviar(pergunta);
    // Só na montagem da página.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleKey = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      enviar(input);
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
          Converse com o assistente da Gtur: conte o que imagina e ele encontra o passeio, confere a maré e
          monta o pedido para você enviar pelo WhatsApp.
        </p>
      </div>

      <div className="sp-input-area">
        <div className="as-conversa" aria-live="polite">
          {mensagens.length === 0 ? (
            <div className="as-exemplos">
              <p>Experimente perguntar:</p>
              {EXEMPLOS.map((exemplo) => (
                <button key={exemplo} type="button" className="as-exemplo" onClick={() => enviar(exemplo)}>
                  {exemplo}
                </button>
              ))}
            </div>
          ) : (
            mensagens.map((mensagem, i) => <Mensagem key={i} mensagem={mensagem} />)
          )}
          {enviando && (
            <div className="as-msg as-msg-assistente as-digitando" aria-label="O assistente está respondendo">
              <span /><span /><span />
            </div>
          )}
          <div ref={fimRef} />
        </div>

        <div className="sp-textarea-wrap">
          <label htmlFor="as-entrada" className="as-visualmente-oculto">Sua mensagem</label>
          <textarea
            id="as-entrada"
            ref={textareaRef}
            className="sp-textarea"
            placeholder="Ex: quero algo na beira do mar, tranquilo, bom pra família..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKey}
            maxLength={TAMANHO_MAXIMO}
            rows={2}
            disabled={enviando}
          />
          <button
            type="button"
            className="sp-btn-buscar"
            onClick={() => enviar(input)}
            disabled={!input.trim() || enviando}
          >
            {enviando ? (
              <Loader2 size={18} className="sp-spinner" aria-label="Enviando" />
            ) : (
              <>
                <Send size={16} aria-hidden="true" />
                Enviar
              </>
            )}
          </button>
        </div>
        <p className="sp-hint">Enter para enviar · Shift+Enter para nova linha</p>
      </div>

      {mensagens.length > 0 && (
        <button type="button" className="sp-btn-reset" onClick={novaConversa}>
          <RotateCcw size={14} aria-hidden="true" />
          Nova conversa
        </button>
      )}

      <p className="as-privacidade">
        As mensagens são processadas por um serviço de inteligência artificial (Google Gemini). Não escreva
        dados pessoais, como telefone ou documentos.
      </p>
    </div>
  );
}
