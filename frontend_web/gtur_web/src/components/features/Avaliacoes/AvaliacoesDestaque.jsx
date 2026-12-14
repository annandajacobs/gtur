import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { MapPin, Quote, Star } from 'lucide-react';
import { getAvaliacoesDestaque } from '../../../services/avaliacaoPasseios.service';
import './AvaliacoesDestaque.css';

const formatarMes = (iso) =>
  new Date(iso).toLocaleDateString('pt-BR', { month: 'long', year: 'numeric' });

const Estrelas = ({ nota }) => (
  <div className="ad-estrelas" role="img" aria-label={`Nota ${nota} de 5`}>
    {[1, 2, 3, 4, 5].map((n) => (
      <Star key={n} size={18} className={n <= nota ? 'ad-estrela-cheia' : 'ad-estrela-vazia'} aria-hidden="true" />
    ))}
  </div>
);

const CartaoAvaliacao = ({ avaliacao }) => (
  <article className="ad-cartao">
    <Quote size={28} className="ad-aspas" aria-hidden="true" />
    <Estrelas nota={avaliacao.nota} />
    <blockquote className="ad-comentario">{avaliacao.comentario}</blockquote>
    {/* Sem nome de quem avaliou: a API pública não envia nenhum dado do autor. */}
    <footer className="ad-rodape">
      <span className="ad-icone" aria-hidden="true"><MapPin size={18} /></span>
      <div>
        <Link to={`/passeios/${avaliacao.passeio.id}`} className="ad-passeio">{avaliacao.passeio.nome}</Link>
        <span className="ad-detalhe">Avaliado em {formatarMes(avaliacao.criado_em)}</span>
      </div>
    </footer>
  </article>
);

/** Avaliações reais com nota 5 ou 4 (as de 5 primeiro, ordem que vem do backend). */
export default function AvaliacoesDestaque() {
  const [avaliacoes, setAvaliacoes] = useState([]);

  useEffect(() => {
    let ativo = true;
    getAvaliacoesDestaque().then((dados) => {
      if (ativo) setAvaliacoes(dados);
    });
    return () => { ativo = false; };
  }, []);


  if (avaliacoes.length === 0) return null;

  return (
    <section className="ad-secao" aria-labelledby="ad-titulo">
      <div className="ad-container">
        <h2 id="ad-titulo" className="ad-titulo">O que dizem nossos viajantes</h2>
        <p className="ad-subtitulo">Avaliações reais de quem já fez nossos passeios.</p>
        <div className="ad-grade">
          {avaliacoes.map((avaliacao) => (
            <CartaoAvaliacao key={avaliacao.id} avaliacao={avaliacao} />
          ))}
        </div>
      </div>
    </section>
  );
}
