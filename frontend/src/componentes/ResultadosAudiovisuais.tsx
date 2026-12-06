import type { SessaoAudiovisual } from '../servicos/estudo_audiovisual';
import { rotularCondicaoEstudo } from '../servicos/estudo';

const visuais = { SEM_IMAGEM: 'Sem imagem', BAIXA: 'Baixa ativação', MEDIA: 'Média ativação', ALTA: 'Alta ativação' };
const numero = (valor: number | null, casas = 2) => valor === null ? '—' : valor.toLocaleString('pt-BR', { minimumFractionDigits: casas, maximumFractionDigits: casas });

export function ResultadosAudiovisuais({ sessao }: { sessao: SessaoAudiovisual }) {
  if (sessao.situacao !== 'CONCLUIDA' || !sessao.concluida_em) return null;
  return <section aria-labelledby="titulo-resultados-audiovisuais" className="space-y-5">
    <h2 id="titulo-resultados-audiovisuais" className="text-2xl font-semibold">As {sessao.total} tentativas foram concluídas</h2>
    <p>Obrigado por participar do estudo audiovisual. Abaixo estão suas estimativas, organizadas na ordem em que foram realizadas.</p>
    <div className="overflow-x-auto rounded-xl border border-borda-controle bg-branco" role="region" aria-label="Tabela de resultados audiovisuais" tabIndex={0}>
      <table className="w-full text-left text-sm">
        <caption className="sr-only">Estimativas e erros das tentativas do estudo audiovisual, em segundos e porcentagem.</caption>
        <thead className="bg-destaque-claro/40"><tr>{['Tentativa', 'Som', 'Imagem', 'Alvo', 'Estimativa', 'Erro relativo', 'Erro absoluto relativo'].map(t => <th key={t} scope="col" className="whitespace-nowrap p-3">{t}</th>)}</tr></thead>
        <tbody>{sessao.tentativas.map(t => <tr key={t.id} className="border-t border-destaque-claro">
          <th scope="row" className="p-3">{t.ordem}</th>
          <td className="whitespace-nowrap p-3">{rotularCondicaoEstudo(t.condicao_sonora)}</td>
          <td className="whitespace-nowrap p-3">{visuais[t.condicao_visual]}</td>
          <td className="whitespace-nowrap p-3">{t.tempo_alvo_ms / 1000} s</td>
          <td className="whitespace-nowrap p-3">{numero(t.resultado_ms === null ? null : t.resultado_ms / 1000)} s</td>
          <td className="whitespace-nowrap p-3">{numero(t.erro_relativo_percentual)}%</td>
          <td className="whitespace-nowrap p-3">{numero(t.erro_absoluto_relativo_percentual)}%</td>
        </tr>)}</tbody>
      </table>
    </div>
    <p className="text-sm leading-relaxed text-texto-secundario">Erro relativo negativo indica que você finalizou antes do alvo; positivo, depois. O erro absoluto relativo mostra a distância até o alvo, sem considerar a direção. Estes resultados não medem diretamente atenção, ansiedade ou ativação emocional.</p>
  </section>;
}
