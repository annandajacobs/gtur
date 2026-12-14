import { api } from "./api.js";

export const enviarMensagem = async (mensagem, conversaId) => {
  const { data } = await api.post("/api/turismo/assistente/", {
    mensagem,
    conversa_id: conversaId ?? null,
  });
  return data;
};

/**
 * Converte o erro da API em uma mensagem para a tela.
 * `reiniciar` indica que a conversa atual não pode continuar e é preciso começar outra.
 */
export const descreverErro = (error) => {
  const status = error?.response?.status;
  const detalhe = error?.response?.data?.detail;

  if (!error?.response) {
    return { texto: "Não consegui me conectar ao servidor. Verifique sua internet e tente de novo.", reiniciar: false };
  }
  if (status === 429) {
    return { texto: "Você mandou muitas mensagens seguidas. Espere um pouco e tente de novo.", reiniciar: false };
  }
  if (status === 404) {
    return { texto: detalhe || "Esta conversa não existe mais. Comece uma nova.", reiniciar: true };
  }
  if (status === 400 && detalhe) {
    // Hoje o único 400 com `detail` é a conversa no limite de mensagens.
    return { texto: detalhe, reiniciar: true };
  }
  if (status === 400) {
    return { texto: "Não consegui ler sua mensagem. Ela pode ter no máximo 1000 caracteres.", reiniciar: false };
  }
  return {
    texto: detalhe || "O assistente está indisponível no momento. Tente de novo em instantes.",
    reiniciar: false,
  };
};
