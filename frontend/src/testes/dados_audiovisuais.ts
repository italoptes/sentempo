import type { PosicaoAudiovisual, SessaoAudiovisual } from '../servicos/estudo_audiovisual';
import type { CondicaoEstudo } from '../servicos/estudo';

export function criarSessaoAudiovisual(): SessaoAudiovisual {
  const sons: CondicaoEstudo[] = ['SEM_ESTIMULO', 'LENTO', 'RAPIDO'];
  const grupos = [['I460', 'I774', 'I803'], ['I112', 'I124', 'I618'], ['I704', 'I662', 'I476']];
  const tentativas: PosicaoAudiovisual[] = Array.from({ length: 36 }, (_, indice) => {
    const som = Math.floor(indice / 12);
    const visual = Math.floor(indice % 12 / 3);
    const tempo = indice % 3;
    return {
      id: `av-${indice + 1}`, ordem: indice + 1, bloco: som + 1,
      condicao_sonora: sons[som], condicao_visual: (['SEM_IMAGEM', 'BAIXA', 'MEDIA', 'ALTA'] as const)[visual],
      tempo_alvo_ms: [5000, 10000, 15000][tempo], imagem_id: visual ? grupos[visual - 1][(som + tempo) % 3] : null,
      concluida: false, confianca: null, questionario_respondido: false,
      resultado_ms: null, erro_ms: null, erro_absoluto_ms: null,
      erro_relativo_percentual: null, erro_absoluto_relativo_percentual: null,
    };
  });
  return {
    id: 'av-sessao', versao_protocolo: 'ESTUDO_AUDIOVISUAL_V1', sequencia: 0, rotacao_imagens: 0,
    ordem_condicoes: sons, dispositivo: 'COMPUTADOR', usa_fones: true, volume: 0.5,
    consentido_em: '2026-12-06T12:00:00Z', concluida_em: null, bloco_liberado: 1,
    concluidas: 0, total: 36, situacao: 'EM_ANDAMENTO', proxima: tentativas[0],
    blocos: sons.map((condicao, indice) => ({ posicao: indice + 1, condicao, concluidas: 0, total: 12 })),
    tentativas, questionario_pendente: null, respostas_blocos: [], estrategia: null, comentario: null,
  };
}
