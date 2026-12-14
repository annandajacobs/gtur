import { useState } from 'react';
import { Link } from 'react-router-dom';
import { ImageOff } from 'lucide-react';
import { formatarPreco } from './formatacao';

const Foto = ({ src, nome }) => {
  const [falhou, setFalhou] = useState(false);

  if (!src || falhou) {
    return (
      <div className="as-card-foto as-card-foto-vazia" aria-hidden="true">
        <ImageOff size={28} />
      </div>
    );
  }

  return (
    <img
      className="as-card-foto"
      src={src}
      alt={`Foto do passeio ${nome}`}
      loading="lazy"
      onError={() => setFalhou(true)}
    />
  );
};

// Nome, preço e foto vêm do banco (pelas ferramentas do assistente), nunca do texto do modelo.
const PasseioSugerido = ({ passeio }) => (
  <article className="as-card">
    <Foto src={passeio.foto} nome={passeio.nome} />
    <div className="as-card-corpo">
      <h3 className="as-card-nome">{passeio.nome}</h3>
      <p className="as-card-preco">
        {passeio.preco_sem_desconto != null && (
          <s className="as-card-preco-antigo">{formatarPreco(passeio.preco_sem_desconto)}</s>
        )}
        <span>{formatarPreco(passeio.preco)}</span>
        <span className="as-card-preco-unidade"> por pessoa</span>
      </p>
      <Link to={`/passeios/${passeio.id}`} className="as-card-link">
        Ver detalhes
      </Link>
    </div>
  </article>
);

export default PasseioSugerido;
