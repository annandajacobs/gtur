import { useState } from 'react';
import { Waves, Send } from 'lucide-react';
import { formatarData, formatarPreco, linkComNome } from './formatacao';

const Mare = ({ horarios }) => {
  if (horarios == null) return null;

  return (
    <p className="as-pedido-mare">
      <Waves size={18} aria-hidden="true" />
      {horarios.length > 0 ? (
        <span>
          Maré baixa durante o dia: <strong>{horarios.join(' e ')}</strong>. É o melhor horário para ver as
          piscinas naturais.
        </span>
      ) : (
        <span>Nesse dia não há maré baixa entre 5h e 18h.</span>
      )}
    </p>
  );
};

const PedidoWhatsApp = ({ pedido }) => {
  const [nome, setNome] = useState('');
  const { passeio } = pedido;

  return (
    <section className="as-pedido" aria-label="Resumo do pedido">
      <h3 className="as-pedido-titulo">Seu pedido</h3>
      <dl className="as-pedido-dados">
        <dt>Passeio</dt>
        <dd>{passeio.nome}</dd>
        <dt>Data</dt>
        <dd>{formatarData(pedido.data)}</dd>
        <dt>Pessoas</dt>
        <dd>
          {pedido.adultos} {pedido.adultos === 1 ? 'adulto' : 'adultos'}
          {pedido.criancas > 0 && `, ${pedido.criancas} ${pedido.criancas === 1 ? 'criança' : 'crianças'}`}
        </dd>
        <dt>Valor por pessoa</dt>
        <dd>{formatarPreco(passeio.preco)}</dd>
      </dl>

      <Mare horarios={pedido.mare_baixa_de_dia} />

      <label className="as-pedido-label" htmlFor="as-pedido-nome">
        Seu nome <span>(vai só na mensagem do WhatsApp)</span>
      </label>
      <input
        id="as-pedido-nome"
        className="as-pedido-input"
        value={nome}
        onChange={(e) => setNome(e.target.value)}
        maxLength={100}
        autoComplete="name"
      />

      <button
        type="button"
        className="as-pedido-botao"
        onClick={() => window.open(linkComNome(pedido, nome), '_blank', 'noopener,noreferrer')}
      >
        <Send size={18} aria-hidden="true" />
        Enviar pedido pelo WhatsApp
      </button>
      <p className="as-pedido-aviso">A agência confirma a disponibilidade e o valor final pelo WhatsApp.</p>
    </section>
  );
};

export default PedidoWhatsApp;
