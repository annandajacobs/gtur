import { useState, useRef, useEffect } from 'react';
import { Search, Waves, Compass, Sparkles, Clock, RotateCcw, Loader2 } from 'lucide-react';
import '../styles/sugestao.css';

const PASSEIOS_MOCK = [
  { id: 1, nome: "Mergulho em Maragogi", tags: ["praia", "mar", "mergulho", "snorkel", "natureza", "água"], descricao: "Explore as piscinas naturais de Maragogi em um mergulho inesquecível com águas cristalinas.", duracao: "6h", preco: "R$ 180" },
  { id: 2, nome: "Passeio de Buggy em Maceió", tags: ["aventura", "praia", "buggy", "natureza", "litoral"], descricao: "Percorra as praias de Maceió em um emocionante passeio de buggy pelas dunas e orla.", duracao: "4h", preco: "R$ 120" },
  { id: 3, nome: "Lagoa Azul e Verde", tags: ["lagoa", "natureza", "tranquilo", "família", "barco", "água"], descricao: "Navegue pelas icônicas lagoas azul e verde, cercadas por coqueirais e dunas douradas.", duracao: "8h", preco: "R$ 150" },
  { id: 4, nome: "Centro Histórico de Penedo", tags: ["história", "cultura", "passeio urbano", "arquitetura", "família"], descricao: "Descubra a história colonial de Penedo com visita às igrejas barrocas e museus.", duracao: "5h", preco: "R$ 90" },
  { id: 5, nome: "Trilha na Reserva de Murici", tags: ["trilha", "natureza", "fauna", "flora", "ecoturismo", "mata"], descricao: "Uma trilha guiada pela Reserva Biológica de Murici, um dos últimos remanescentes de Mata Atlântica.", duracao: "5h", preco: "R$ 100" },
  { id: 6, nome: "Passeio de Catamarã na Orla", tags: ["barco", "mar", "pôr do sol", "relaxar", "tranquilo", "romântico"], descricao: "Navegue na orla de Maceió ao pôr do sol a bordo de um catamarã, com petiscos e bebidas.", duracao: "2h", preco: "R$ 80" },
  { id: 7, nome: "Surf e Bodyboard em Pajuçara", tags: ["surf", "praia", "esporte", "aventura", "mar"], descricao: "Aulas de surf e bodyboard para iniciantes e intermediários nas ondas de Pajuçara.", duracao: "3h", preco: "R$ 110" },
  { id: 8, nome: "Gastronomia e Feirinha Artesanal", tags: ["gastronomia", "cultura", "artesanato", "compras", "família"], descricao: "Tour gastronômico por restaurantes típicos e visita à feirinha de artesanato local.", duracao: "4h", preco: "R$ 70" },
];

const buildPrompt = (descricao, tentativa) => {
  const lista = PASSEIOS_MOCK.map(p =>
    `ID ${p.id}: "${p.nome}" — ${p.descricao} (tags: ${p.tags.join(', ')})`
  ).join('\n');

  return `Você é um assistente de turismo da agência Gtur em Alagoas, Brasil.
O usuário está buscando um passeio. Analise a descrição dele e os passeios disponíveis abaixo.

Passeios disponíveis:
${lista}

Descrição do usuário: "${descricao}"
Tentativa número: ${tentativa}

Responda APENAS com JSON válido, sem texto extra, sem markdown, sem \`\`\`. Formato exato:

Se encontrar passeios compatíveis (mesmo que parcialmente):
{"encontrou": true, "ids": [1, 2], "mensagem": "Frase curta e entusiasmada apresentando as sugestões (max 1 linha)"}

Se não encontrar nenhuma compatibilidade e for a primeira tentativa (tentativa === 1):
{"encontrou": false, "ids": [], "mensagem": "Mensagem curta pedindo ao usuário para detalhar mais o que busca, mencionando exemplos como tipo de atividade, ambiente, etc."}

Se não encontrar nenhuma compatibilidade e for tentativa >= 2:
{"encontrou": false, "ids": [], "mensagem": "Mensagem simpática dizendo que não há passeios exatos mas sugerindo entrar em contato com a agência para uma experiência personalizada"}

Seja objetivo, caloroso e use linguagem brasileira informal.`;
};

const PasseioCard = ({ passeio, index }) => (
  <div className="sp-card" style={{ animationDelay: `${index * 0.08}s` }}>
    <div className="sp-card-header">
      <span className="sp-card-tag">Sugerido</span>
      <span className="sp-card-preco">{passeio.preco}</span>
    </div>
    <h3 className="sp-card-nome">{passeio.nome}</h3>
    <p className="sp-card-desc">{passeio.descricao}</p>
    <div className="sp-card-footer">
      <span className="sp-card-duracao">
        <Clock size={13} />
        {passeio.duracao}
      </span>
      <button className="sp-card-btn" onClick={() => alert(`Reservar: ${passeio.nome}`)}>
        Ver detalhes
      </button>
    </div>
  </div>
);

export default function SugestaoPage() {
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [mensagem, setMensagem] = useState('');
  const [sugestoes, setSugestoes] = useState([]);
  const [tentativa, setTentativa] = useState(1);
  const [historico, setHistorico] = useState([]);
  const [fase, setFase] = useState('idle');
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

    const novoHistorico = [...historico, { role: 'user', texto: descricaoAtual }];

    try {
      const response = await fetch('https://api.anthropic.com/v1/messages', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model: 'claude-sonnet-4-20250514',
          max_tokens: 1000,
          messages: [{ role: 'user', content: buildPrompt(descricaoAtual, tentativa) }],
        }),
      });

      const data = await response.json();
      const texto = data.content?.find(b => b.type === 'text')?.text ?? '';

      let parsed;
      try {
        parsed = JSON.parse(texto.trim());
      } catch {
        parsed = { encontrou: false, ids: [], mensagem: 'Hmm, algo deu errado. Tente novamente!' };
      }

      const passeisSugeridos = parsed.ids
        .map(id => PASSEIOS_MOCK.find(p => p.id === id))
        .filter(Boolean);

      setMensagem(parsed.mensagem);
      setSugestoes(passeisSugeridos);
      setHistorico([...novoHistorico, { role: 'assistant', texto: parsed.mensagem }]);

      if (parsed.encontrou) {
        setFase('resultado');
        setTentativa(1);
      } else {
        setFase('semresultado');
        setTentativa(t => t + 1);
      }

      setInput('');
    } catch {
      setMensagem('Ops! Não consegui me conectar. Tente novamente.');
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
    setTentativa(1);
    setHistorico([]);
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

        {(fase === 'resultado' || fase === 'semresultado') && mensagem && (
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