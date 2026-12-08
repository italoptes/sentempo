import type { SessaoAudiovisualAdministrativa } from '../servicos/administracao_audiovisual';
import { visuaisAudiovisuais } from '../servicos/administracao_audiovisual';
import { rotularCondicaoEstudo } from '../servicos/estudo';
import { formatarData, formatarErro, formatarSegundos } from '../utilitarios/formatacao';

const estrategias: Record<string, string> = { SEM_CONTAGEM: 'Estimou sem contar', CONTAGEM_MENTAL: 'Contou mentalmente', CONTAGEM_BIPES: 'Usou os bipes para contar', COMBINADA: 'Combinou estratégias', OUTRA: 'Outra' };
const situacoes = { CONCLUIDA: 'Concluída', EM_ANDAMENTO: 'Em andamento', INTERVALO: 'Em intervalo', QUESTIONARIO_TENTATIVA: 'Questionário da tentativa', QUESTIONARIO_BLOCO: 'Questionário do bloco', QUESTIONARIO_FINAL: 'Questionário final' };
const percentual = (valor: number | null) => valor === null ? '—' : `${valor.toLocaleString('pt-BR', { maximumFractionDigits: 3 })}%`;

export function SessaoAudiovisualAdministracao({ sessao: s }: { sessao: SessaoAudiovisualAdministrativa }) {
  return <details className="border-b border-destaque-claro last:border-b-0">
    <summary className="cursor-pointer p-5 text-sm leading-6">
      <span className="font-semibold">Participante {s.nome_participante}</span>
      <span className="ml-3 inline-flex flex-wrap gap-3 text-texto-secundario"><span>{s.concluidas}/{s.total} tentativas</span><span>{s.arquivada ? s.concluida_em ? 'Arquivada · concluída' : 'Arquivada · incompleta' : situacoes[s.situacao]}</span></span>
    </summary>
    <div className="space-y-5 border-t border-destaque-claro p-4 sm:p-6">
      {!s.arquivada && <p className="text-sm">Referência ESTUDO_A_V2: {s.controle_concluido ? 'estudo simples concluído' : 'sem estudo simples concluído'}.</p>}
      <dl className="grid gap-4 text-sm sm:grid-cols-2 lg:grid-cols-4">
        <div><dt className="text-texto-secundario">Dispositivo</dt><dd>{{ COMPUTADOR: 'Computador', CELULAR: 'Celular', TABLET: 'Tablet', OUTRO: 'Outro' }[s.dispositivo] ?? s.dispositivo}</dd></div>
        <div><dt className="text-texto-secundario">Fones</dt><dd>{s.usa_fones ? 'Sim' : 'Não'}</dd></div>
        <div><dt className="text-texto-secundario">Volume configurado</dt><dd>{Math.round(s.volume * 100)}%</dd></div>
        <div><dt className="text-texto-secundario">Início</dt><dd>{formatarData(s.consentido_em)}</dd></div>
      </dl>
      {s.blocos.map(bloco => {
        const resposta = s.respostas_blocos.find(r => r.bloco === bloco.posicao);
        const nota = (valor: number | null | undefined) => resposta ? valor == null ? 'Não respondeu' : `${valor}/7` : 'Pendente';
        return <section key={bloco.posicao} aria-label={`Bloco audiovisual ${bloco.posicao}`} className="space-y-3 rounded-xl border border-destaque-claro p-3">
          <h4 className="font-semibold">Bloco {bloco.posicao} · {rotularCondicaoEstudo(bloco.condicao)}</h4>
          <div className="overflow-x-auto" role="region" aria-label={`Tentativas do bloco audiovisual ${bloco.posicao}`} tabIndex={0}>
            <table className="w-full text-left text-sm">
              <caption className="sr-only">Resultados e confiança do bloco {bloco.posicao}</caption>
              <thead className="bg-fundo"><tr>{['Ordem', 'Visual', 'ID OASIS', 'Alvo', 'Resultado', 'Erro', 'Erro relativo', 'Erro absoluto relativo', 'Confiança'].map(t => <th key={t} scope="col" className="whitespace-nowrap p-3">{t}</th>)}</tr></thead>
              <tbody>{s.tentativas.filter(t => t.bloco === bloco.posicao).map(t => <tr key={t.id} className="border-t border-destaque-claro">
                <th scope="row" className="p-3">{t.ordem}</th><td className="whitespace-nowrap p-3">{visuaisAudiovisuais[t.condicao_visual]}</td>
                <td className="p-3">{t.imagem_id ?? '—'}</td><td className="whitespace-nowrap p-3">{t.tempo_alvo_ms / 1000} s</td>
                <td className="whitespace-nowrap p-3">{t.concluida && t.resultado_ms !== null ? formatarSegundos(t.resultado_ms) : 'Pendente'}</td>
                <td className="whitespace-nowrap p-3">{t.erro_ms === null ? '—' : formatarErro(t.erro_ms)}</td>
                <td className="p-3">{percentual(t.erro_relativo_percentual)}</td><td className="p-3">{percentual(t.erro_absoluto_relativo_percentual)}</td>
                <td className="whitespace-nowrap p-3">{!t.questionario_respondido ? 'Pendente' : t.confianca === null ? 'Não respondeu' : `${t.confianca}/7`}</td>
              </tr>)}</tbody>
            </table>
          </div>
          <p className="text-sm">Agradabilidade do bloco: {nota(resposta?.agradabilidade)} · Ansiedade do bloco: {nota(resposta?.ansiedade)}</p>
        </section>;
      })}
      <section aria-label="Questionário final audiovisual" className="space-y-2 text-sm">
        <h4 className="font-semibold">Questionário final</h4>
        <p>Estratégia: {s.estrategia ? estrategias[s.estrategia] ?? s.estrategia : s.concluida_em ? 'Não respondeu' : 'Pendente'}</p>
        <p className="whitespace-pre-wrap break-words">Comentário: {s.comentario || (s.concluida_em ? 'Não informado' : 'Pendente')}</p>
      </section>
      <details className="text-sm"><summary className="min-h-11 cursor-pointer py-3 font-medium">Identificação audiovisual</summary>
        {!s.arquivada && <p className="text-sm">Referência ESTUDO_A_V2: {s.controle_concluido ? 'estudo simples concluído' : 'sem estudo simples concluído'}.</p>}
      <dl className="grid gap-3 break-all sm:grid-cols-2">
          <div><dt>Participante</dt><dd className="font-mono">{s.codigo_participante}</dd></div>
          <div><dt>Sessão</dt><dd className="font-mono">{s.id}</dd></div>
          <div><dt>Sequência / rotação</dt><dd>{s.sequencia + 1} / {s.rotacao_imagens + 1}</dd></div>
          <div><dt>Conclusão</dt><dd>{s.concluida_em ? formatarData(s.concluida_em) : s.arquivada ? 'Arquivada incompleta' : 'Em andamento'}</dd></div>
        </dl>
      </details>
    </div>
  </details>;
}
