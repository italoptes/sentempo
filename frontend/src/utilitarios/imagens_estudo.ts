import type { PosicaoAudiovisual } from '../servicos/estudo_audiovisual';

// Cópias integrais das fotos selecionadas, disponibilizadas no build do frontend.
const CATEGORIAS: Record<string, string> = {
  I460: 'BAIXA', I774: 'BAIXA', I803: 'BAIXA',
  I112: 'MEDIA', I124: 'MEDIA', I618: 'MEDIA',
  I704: 'ALTA', I662: 'ALTA', I476: 'ALTA',
};

export function enderecoImagemEstudo(posicao: PosicaoAudiovisual): string | null {
  if (posicao.condicao_visual === 'SEM_IMAGEM') {
    if (posicao.imagem_id !== null) throw new Error('A tentativa sem imagem recebeu uma fotografia. Consulte a sessão.');
    return null;
  }
  if (!posicao.imagem_id || CATEGORIAS[posicao.imagem_id] !== posicao.condicao_visual) {
    throw new Error('A imagem não corresponde ao plano desta tentativa. Consulte a sessão.');
  }
  return `/images/estudo-audiovisual/${posicao.imagem_id}.jpg`;
}

export async function prepararImagemEstudo(posicao: PosicaoAudiovisual, sinal: AbortSignal): Promise<string | null> {
  const endereco = enderecoImagemEstudo(posicao);
  if (sinal.aborted) throw new Error('Preparação interrompida.');
  if (!endereco) return null;
  const imagem = new Image();
  return new Promise((resolver, rejeitar) => {
    const limpar = () => {
      clearTimeout(limite);
      sinal.removeEventListener('abort', cancelar);
      imagem.onload = null;
      imagem.onerror = null;
    };
    const falhar = (mensagem: string) => {
      limpar();
      imagem.removeAttribute('src');
      rejeitar(new Error(mensagem));
    };
    const cancelar = () => falhar('Preparação interrompida.');
    const limite = setTimeout(() => falhar('A imagem não carregou. Verifique a conexão e tente novamente.'), 15000);
    sinal.addEventListener('abort', cancelar, { once: true });
    imagem.onerror = () => falhar('Não foi possível carregar a imagem. Tente novamente.');
    imagem.onload = () => {
      Promise.resolve().then(() => imagem.decode()).then(() => {
        if (sinal.aborted) return;
        if (!imagem.naturalWidth || !imagem.naturalHeight) { falhar('A imagem não pôde ser exibida.'); return; }
        limpar();
        resolver(endereco);
      }).catch(() => falhar('Não foi possível preparar a imagem. Tente novamente.'));
    };
    imagem.src = endereco;
  });
}
