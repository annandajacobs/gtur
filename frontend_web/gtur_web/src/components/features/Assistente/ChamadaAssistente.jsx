import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, MessageCircle, Sparkles, Waves } from 'lucide-react';
import './ChamadaAssistente.css';

const EXEMPLOS = [
  'Praia com piscinas naturais para ir com crianças',
  'Algo cultural, sem praia',
  'Qual o passeio mais barato?',
];

const RECURSOS = [
  { icone: Sparkles, titulo: 'Recomenda pelo que você descreve', texto: 'Conte o que imagina, com seu orçamento, e ele sugere passeios do nosso catálogo.' },
  { icone: Waves, titulo: 'Confere a maré do dia', texto: 'Para passeios de piscinas naturais, mostra o horário da maré baixa na data escolhida.' },
  { icone: MessageCircle, titulo: 'Monta o pedido pelo WhatsApp', texto: 'Com a data e o número de pessoas, o pedido fica pronto para você enviar à agência.' },
];

// Prévia ilustrativa, resumida de uma conversa real com o assistente.
const Previa = () => (
  <figure className="ca-previa">
    <figcaption className="ca-previa-topo">
      <Sparkles size={16} aria-hidden="true" /> Exemplo de conversa
    </figcaption>
    <p className="ca-bolha ca-bolha-usuario">Quero uma praia tranquila com piscinas naturais, vou com 2 crianças, até 100 reais</p>
    <p className="ca-bolha ca-bolha-assistente">
      Para a sua família, recomendo a Praia do Francês por R$ 80,00 por pessoa. Qual dia vocês querem ir?
    </p>
    <p className="ca-bolha ca-bolha-usuario">Dia 20 de dezembro, 2 adultos e 2 crianças</p>
    <p className="ca-bolha ca-bolha-assistente">
      <Waves size={14} aria-hidden="true" /> A maré baixa nesse dia é às 06:27. Seu pedido está pronto para enviar pelo WhatsApp!
    </p>
  </figure>
);

export default function ChamadaAssistente() {
  const navigate = useNavigate();

  const perguntar = (pergunta) => navigate('/sugestao', { state: { pergunta } });

  return (
    <section className="ca-secao" aria-labelledby="ca-titulo">
      <div className="ca-container">
        <div className="ca-conteudo">
          <span className="ca-selo">
            <Sparkles size={16} aria-hidden="true" /> Novo: assistente com IA
          </span>
          <h2 id="ca-titulo" className="ca-titulo">Não sabe qual passeio escolher?</h2>
          <p className="ca-subtitulo">
            Converse com o assistente da Gtur. Ele entende o que você procura, encontra o passeio ideal e
            deixa o pedido pronto.
          </p>

          <ul className="ca-recursos">
            {RECURSOS.map((recurso) => (
              <li key={recurso.titulo} className="ca-recurso">
                <span className="ca-recurso-icone" aria-hidden="true"><recurso.icone size={20} /></span>
                <div>
                  <strong>{recurso.titulo}</strong>
                  <p>{recurso.texto}</p>
                </div>
              </li>
            ))}
          </ul>

          <p className="ca-exemplos-rotulo">Comece com um exemplo:</p>
          <div className="ca-exemplos">
            {EXEMPLOS.map((exemplo) => (
              <button key={exemplo} type="button" className="ca-exemplo" onClick={() => perguntar(exemplo)}>
                {exemplo}
              </button>
            ))}
          </div>

          <Link to="/sugestao" className="ca-botao">
            Conversar com o assistente <ArrowRight size={18} aria-hidden="true" />
          </Link>
        </div>

        <Previa />
      </div>
    </section>
  );
}
