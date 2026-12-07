import { requisicao } from './api';
import type { CondicaoEstudo, ContextoEstudo, RespostaQuestionario, SessaoEstudo } from './estudo';

export const VERSAO_AUDIOVISUAL = 'ESTUDO_AUDIOVISUAL_V2';
export type CondicaoVisual = 'SEM_IMAGEM' | 'BAIXA' | 'MEDIA' | 'ALTA';
export interface PosicaoAudiovisual {
  id: string;
  ordem: number;
  bloco: number;
  condicao_sonora: CondicaoEstudo;
  condicao_visual: CondicaoVisual;
  tempo_alvo_ms: number;
  imagem_id: string | null;
  concluida: boolean;
  confianca: number | null;
  questionario_respondido: boolean;
  resultado_ms: number | null;
  erro_ms: number | null;
  erro_absoluto_ms: number | null;
  erro_relativo_percentual: number | null;
  erro_absoluto_relativo_percentual: number | null;
}
export interface SessaoAudiovisual extends Omit<SessaoEstudo, 'proxima' | 'tentativas'> {
  arquivada?: boolean;
  rotacao_imagens: number;
  proxima: PosicaoAudiovisual | null;
  tentativas: PosicaoAudiovisual[];
}

const caminho = (id: string) => `/participantes/${id}/estudo-audiovisual`;
export const consultarAudiovisual = (id: string) => requisicao<SessaoAudiovisual | null>(caminho(id));
export const criarAudiovisual = (id: string, dados: ContextoEstudo) =>
  requisicao<SessaoAudiovisual>(caminho(id), { protocoloAudiovisual: VERSAO_AUDIOVISUAL, metodo: 'POST', corpo: dados });
export const continuarAudiovisual = (id: string) =>
  requisicao<SessaoAudiovisual>(`${caminho(id)}/continuar`, { protocoloAudiovisual: VERSAO_AUDIOVISUAL, metodo: 'POST' });
export const salvarResultadoAudiovisual = (id: string, tentativaId: string, resultadoMs: number) =>
  requisicao<SessaoAudiovisual>(`${caminho(id)}/tentativas/${tentativaId}`, { protocoloAudiovisual: VERSAO_AUDIOVISUAL, metodo: 'POST', corpo: { resultado_ms: resultadoMs } });
export const responderQuestionarioAudiovisual = (id: string, resposta: RespostaQuestionario) =>
  requisicao<SessaoAudiovisual>(`${caminho(id)}/questionario`, { protocoloAudiovisual: VERSAO_AUDIOVISUAL, metodo: 'POST', corpo: resposta });
