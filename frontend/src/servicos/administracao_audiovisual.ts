import { requisicao } from './api';
import type { CondicaoEstudo } from './estudo';
export type VersaoAudiovisual = 'ESTUDO_AUDIOVISUAL_V2' | 'ESTUDO_AUDIOVISUAL_V1';
import type { CondicaoVisual, SessaoAudiovisual } from './estudo_audiovisual';

export const visuaisAudiovisuais = { SEM_IMAGEM: 'Sem imagem', BAIXA: 'Baixa ativação', MEDIA: 'Média ativação', ALTA: 'Alta ativação' };

export interface EstatisticaAudiovisual {
  condicao_sonora: CondicaoEstudo;
  condicao_visual: CondicaoVisual;
  tempo_alvo_ms: number;
  quantidade: number;
  participantes: number;
  erro_medio_ms: number | null;
  erro_absoluto_medio_ms: number | null;
  erro_relativo_medio_percentual: number | null;
  erro_absoluto_relativo_medio_percentual: number | null;
}
export type SessaoAudiovisualAdministrativa = SessaoAudiovisual & { codigo_participante: string; nome_participante: string; controle_concluido: boolean };
export interface PainelAudiovisual {
  versao_protocolo: string;
  arquivada: boolean;
  tentativas_por_sessao: number;
  controle: { versao_protocolo: string; com_referencia: number; sem_referencia: number; ambas_concluidas: number };
  sessoes_total: number;
  sessoes_completas: number;
  sessoes_em_andamento: number;
  tentativas_confirmadas: number;
  pagina: number;
  tamanho: number;
  total_paginas: number;
  analise: { criterio_inclusao: 'SESSOES_CONCLUIDAS'; participantes: number; estatisticas: EstatisticaAudiovisual[] };
  acompanhamento: { criterio_inclusao: 'TODAS_TENTATIVAS_CONFIRMADAS'; estatisticas: EstatisticaAudiovisual[] };
  sessoes: SessaoAudiovisualAdministrativa[];
}

export const consultarPainelAudiovisual = (token: string, pagina: number, versao: VersaoAudiovisual = 'ESTUDO_AUDIOVISUAL_V2') =>
  requisicao<PainelAudiovisual>(`/administracao/estudo-audiovisual?pagina=${pagina}&tamanho=10&versao=${versao}`, { token });

export async function baixarCSVAudiovisual(token: string, versao: VersaoAudiovisual = 'ESTUDO_AUDIOVISUAL_V2'): Promise<void> {
  const base = import.meta.env.VITE_URL_API ?? '/api';
  const resposta = await fetch(`${base}/administracao/estudo-audiovisual/exportacao.csv?versao=${versao}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!resposta.ok) throw new Error(`Não foi possível exportar o audiovisual (HTTP ${resposta.status}). Verifique sua sessão.`);
  const url = URL.createObjectURL(await resposta.blob());
  const link = document.createElement('a');
  link.href = url;
  link.download = `sentempo-${versao.toLowerCase().replaceAll('_', '-')}.csv`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
