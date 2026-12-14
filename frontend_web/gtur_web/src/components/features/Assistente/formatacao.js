export const formatarPreco = (valor) =>
  new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(valor);

export const formatarData = (iso) => iso.split('-').reverse().join('/');

/**
 * Link do WhatsApp com o nome da pessoa. O nome é pedido aqui, na tela,
 * para não passar pelo modelo de IA.
 */
export const linkComNome = (pedido, nome) => {
  const limpo = nome.trim();
  const texto = limpo ? pedido.resumo.replace('\n\n', `\n\n*Nome:* ${limpo}\n`) : pedido.resumo;
  const { origin, pathname } = new URL(pedido.link_whatsapp);
  return `${origin}${pathname}?text=${encodeURIComponent(texto)}`;
};
