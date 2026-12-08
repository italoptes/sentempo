import { useEffect, useState } from 'react';
import { consultarPainelAudiovisual, visuaisAudiovisuais } from '../servicos/administracao_audiovisual';
import type { EstatisticaAudiovisual, PainelAudiovisual, VersaoAudiovisual } from '../servicos/administracao_audiovisual';
import { IndicadorCarregamento } from './IndicadorCarregamento';
import { SessaoAudiovisualAdministracao } from './SessaoAudiovisualAdministracao';
import { rotularCondicaoEstudo } from '../servicos/estudo';
import { formatarErro, formatarSegundos } from '../utilitarios/formatacao';

function Estatisticas({ itens, legenda }: { itens: EstatisticaAudiovisual[]; legenda: string }) {
  const percentual = (valor: number | null) => valor === null ? '—' : `${valor.toLocaleString('pt-BR', { maximumFractionDigits: 3 })}%`;
  return <div className="overflow-x-auto rounded-xl border border-destaque-claro bg-branco" role="region" aria-label={legenda} tabIndex={0}>
    <table className="w-full text-left text-sm"><caption className="sr-only">{legenda}</caption>
      <thead className="bg-fundo"><tr>{['Som', 'Visual', 'Alvo', 'Observações', 'Participantes', 'Erro médio', 'Erro absoluto médio', 'Erro relativo médio', 'Erro absoluto relativo médio'].map(t => <th key={t} scope="col" className="p-3">{t}</th>)}</tr></thead>
      <tbody>{itens.map(e => <tr key={`${e.condicao_sonora}-${e.condicao_visual}-${e.tempo_alvo_ms}`} className="border-t border-destaque-claro">
        <td className="whitespace-nowrap p-3">{rotularCondicaoEstudo(e.condicao_sonora)}</td><td className="whitespace-nowrap p-3">{visuaisAudiovisuais[e.condicao_visual]}</td>
        <td className="whitespace-nowrap p-3">{e.tempo_alvo_ms / 1000} s</td><td className="p-3">{e.quantidade}</td><td className="p-3">{e.participantes}</td>
        <td className="whitespace-nowrap p-3">{e.erro_medio_ms === null ? '—' : formatarErro(e.erro_medio_ms)}</td>
        <td className="whitespace-nowrap p-3">{e.erro_absoluto_medio_ms === null ? '—' : formatarSegundos(e.erro_absoluto_medio_ms)}</td>
        <td className="p-3">{percentual(e.erro_relativo_medio_percentual)}</td><td className="p-3">{percentual(e.erro_absoluto_relativo_medio_percentual)}</td>
      </tr>)}</tbody>
    </table>
  </div>;
}

export function AdministracaoAudiovisual({ token, versao = 'ESTUDO_AUDIOVISUAL_V2', onVersao }: { token: string; versao?: VersaoAudiovisual; onVersao?: (versao: VersaoAudiovisual) => void }) {
  const [painel, definirPainel] = useState<PainelAudiovisual | null>(null);
  const [pagina, definirPagina] = useState(1);
  const [erro, definirErro] = useState<string | null>(null);
  const [som, definirSom] = useState('TODOS');
  const [ocupado, definirOcupado] = useState(false);
  const [revisao, definirRevisao] = useState(0);
  useEffect(() => {
    let presente = true;
    consultarPainelAudiovisual(token, pagina, versao).then(dados => {
      if (presente) { definirPainel(dados); definirErro(null); definirOcupado(false); }
    }).catch(() => { if (presente) { definirErro('Não foi possível consultar o estudo audiovisual. Tente atualizar os dados.'); definirOcupado(false); } });
    return () => { presente = false; };
  }, [token, pagina, revisao, versao]);
  const filtrar = (itens: EstatisticaAudiovisual[]) => itens.filter(e => som === 'TODOS' || e.condicao_sonora === som);
  function paginar(n: number) { definirOcupado(true); definirPainel(null); definirErro(null); definirPagina(n); }
  return <section aria-labelledby="titulo-painel-audiovisual" className="space-y-6">
    <h2 id="titulo-painel-audiovisual" className="sr-only">Painel de dados audiovisuais</h2>
    <label className="block text-sm font-medium">Versão do estudo audiovisual
      <select value={versao} onChange={e => { definirPainel(null); definirPagina(1); definirErro(null); onVersao?.(e.target.value as VersaoAudiovisual); }} className="mt-2 block min-h-12 rounded-xl border border-borda-controle bg-branco p-3">
        <option value="ESTUDO_AUDIOVISUAL_V2">Atual · 9 tentativas com imagem</option>
        <option value="ESTUDO_AUDIOVISUAL_V1">Histórico arquivado · 36 tentativas</option>
      </select>
    </label>
    {erro ? <div role="alert" className="space-y-3 rounded-xl border border-red-700 p-4"><p>{erro}</p><button className="min-h-11 underline" onClick={() => { definirErro(null); definirOcupado(true); definirRevisao(r => r + 1); }}>Tentar novamente</button></div> : !painel || ocupado ? <IndicadorCarregamento mensagem="Consultando estudo audiovisual..." /> : <>
      <p className="text-sm text-texto-secundario">Versão {painel.versao_protocolo} · {painel.tentativas_por_sessao} tentativas por sessão. Dados exclusivos do audiovisual.</p>
      {painel.arquivada && <p className="rounded-xl border border-destaque-claro p-4">Protocolo arquivado, disponível apenas para consulta e exportação. Sessões incompletas não podem ser retomadas.</p>}
      {!painel.arquivada && <section aria-label="Referência do estudo simples" className="space-y-2 rounded-xl border border-destaque-claro p-4">
        <h3 className="font-semibold">Referência sem imagem · ESTUDO_A_V2</h3>
        <p className="text-sm">{painel.controle.com_referencia} participantes com estudo simples concluído · {painel.controle.sem_referencia} sem referência concluída · {painel.controle.ambas_concluidas} com ambas as etapas concluídas.</p>
        <p className="text-sm text-texto-secundario">A entrada é livre. Somente quem concluiu ambas as etapas pode compor uma comparação pareada. O CSV identifica a sessão de referência; as médias abaixo são exclusivas do audiovisual.</p>
      </section>}
      <dl className="grid grid-cols-2 gap-4 lg:grid-cols-4">{[
        ['Sessões iniciadas', painel.sessoes_total], ['Sessões completas', painel.sessoes_completas],
        [painel.arquivada ? 'Arquivadas incompletas' : 'Em andamento', painel.sessoes_em_andamento], ['Tentativas confirmadas', painel.tentativas_confirmadas],
      ].map(([titulo, valor]) => <div key={titulo} className="rounded-xl border border-destaque-claro bg-branco p-4"><dt className="text-sm text-texto-secundario">{titulo}</dt><dd className="mt-2 text-2xl font-semibold">{valor}</dd></div>)}</dl>
      <section aria-labelledby="titulo-analise-audiovisual" className="space-y-4">
        <h3 id="titulo-analise-audiovisual" className="text-lg font-semibold">Análise de sessões completas</h3>
        <p className="text-sm text-texto-secundario">Inclui apenas quem concluiu as {painel.tentativas_por_sessao} tentativas e o questionário final, inclusive se preferiu não responder. As médias usam todos os participantes desse grupo, independentemente da página da lista.</p>
        <label className="block text-sm font-medium">Condição sonora das tabelas
          <select value={som} onChange={e => definirSom(e.target.value)} className="mt-2 block min-h-12 rounded-xl border border-borda-controle bg-branco p-3"><option value="TODOS">Todas</option><option value="SEM_ESTIMULO">Silêncio</option><option value="LENTO">Bipes lentos</option><option value="RAPIDO">Bipes rápidos</option></select>
        </label>
        <p className="text-xs text-texto-secundario">Role as tabelas horizontalmente para consultar todas as colunas em telas menores.</p>
        {painel.analise.participantes ? <Estatisticas itens={filtrar(painel.analise.estatisticas)} legenda="Médias do audiovisual — sessões completas" /> : <p className="rounded-xl border border-destaque-claro bg-branco p-5">Nenhuma sessão audiovisual completa para análise.</p>}
        <p className="text-xs text-texto-secundario">Uma observação por participante em cada combinação. Células sem observações aparecem com média ausente (—), não zero. São resultados descritivos, sem conclusão automática de efeito.</p>
      </section>
      <details className="space-y-4 rounded-xl border border-destaque-claro p-4"><summary className="min-h-11 cursor-pointer font-semibold">Acompanhamento de todas as tentativas confirmadas</summary>
        <p className="text-sm text-texto-secundario">Inclui sessões completas e parciais da versão selecionada. Esta tabela acompanha a coleta e pode mudar conforme as participações avançam; não é a amostra principal.</p>
        <Estatisticas itens={filtrar(painel.acompanhamento.estatisticas)} legenda="Acompanhamento audiovisual — inclui sessões parciais" />
      </details>
      <section aria-labelledby="titulo-sessoes-audiovisuais" className="space-y-4">
        <h3 id="titulo-sessoes-audiovisuais" className="text-lg font-semibold">Sessões e questionários do audiovisual</h3>
        <p className="text-sm text-texto-secundario">Abra uma sessão para consultar seu plano, resultados confirmados, perguntas pendentes e respostas. O CSV exporta todas as tentativas confirmadas, inclusive parciais, e identifica o estado da sessão.</p>
        {painel.sessoes.length ? <div className="overflow-hidden rounded-xl border border-destaque-claro bg-branco">{painel.sessoes.map(s => <SessaoAudiovisualAdministracao key={s.id} sessao={s} />)}</div> : <p>Nenhuma sessão audiovisual nesta página.</p>}
        {painel.total_paginas > 1 && <nav aria-label="Páginas de sessões audiovisuais" className="flex flex-wrap items-center gap-4"><button className="min-h-11 underline disabled:opacity-50" disabled={pagina <= 1 || ocupado} onClick={() => paginar(pagina - 1)}>Anterior</button><span>Página {painel.pagina} de {painel.total_paginas}</span><button className="min-h-11 underline disabled:opacity-50" disabled={pagina >= painel.total_paginas || ocupado} onClick={() => paginar(pagina + 1)}>Próxima</button></nav>}
      </section>
    </>}
  </section>;
}
