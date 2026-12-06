import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import type { ParticipanteDetalhe } from '../tipos/participante';
import type { ModoLivreStatus } from '../servicos/modo_livre';
import { BarraSuperior } from '../componentes/BarraSuperior';
import { consultarAudiovisual } from '../servicos/estudo_audiovisual';
import type { SessaoAudiovisual } from '../servicos/estudo_audiovisual';

interface Props {
  participante: ParticipanteDetalhe;
  modoLivre: ModoLivreStatus | null;
  tutorialAberto: boolean;
  onFecharTutorial: () => void;
  onSair: () => void;
  onRecarregar: () => Promise<void>;
}

export function Inicio({ participante, modoLivre, onSair, onRecarregar }: Props) {
  useEffect(() => { void onRecarregar(); }, [onRecarregar]);
  const [consultaAudiovisual, definirAudiovisual] = useState<{ participanteId: string; sessao: SessaoAudiovisual | null } | null>(null);
  const audiovisual = consultaAudiovisual?.participanteId === participante.id ? consultaAudiovisual.sessao : null;
  useEffect(() => {
    let presente = true;
    consultarAudiovisual(participante.id).then(sessao => { if (presente) definirAudiovisual({ participanteId: participante.id, sessao }); }).catch(() => {});
    return () => { presente = false; };
  }, [participante.id]);
  const liberado = modoLivre?.desbloqueado === true;
  const cartao = 'flex min-w-0 flex-col items-start gap-4 rounded-2xl border border-borda-controle bg-branco p-6 xl:p-8';
  const acao = 'inline-flex min-h-12 items-center justify-center rounded-xl px-6 py-3 bg-destaque text-principal font-semibold hover:bg-[#00a890] transition-colors lg:mt-auto';

  return (
    <div className="min-h-screen bg-fundo pagina-entrar">
      <BarraSuperior contexto="Estudos e modo livre" nome={participante.nome} acao="Sair do perfil" aoAcionar={onSair} />
      <main id="conteudo-principal" tabIndex={-1} className="mx-auto max-w-6xl space-y-10 px-4 py-8 lg:px-8 lg:py-12">
        <section aria-labelledby="titulo-estudo-audiovisual" className="space-y-6 rounded-3xl border border-destaque/40 bg-principal p-6 text-branco sm:p-8 lg:p-12">
          <div className="flex flex-wrap items-center gap-3 text-sm font-medium">
            <p className="text-destaque-claro">Estudo em destaque</p>
            {audiovisual && <span className="rounded-full border border-destaque-claro/40 px-3 py-1 text-destaque-claro">{audiovisual.situacao === 'CONCLUIDA' ? 'Participação concluída' : `${audiovisual.concluidas} de ${audiovisual.total} tentativas concluídas`}</span>}
          </div>
          <h1 id="titulo-estudo-audiovisual" className="max-w-3xl text-3xl font-semibold leading-tight sm:text-4xl">Estudo de percepção temporal audiovisual</h1>
          <p className="max-w-2xl leading-relaxed text-destaque-claro">Estime durações em diferentes condições de sons e imagens.</p>
          <ul aria-label="Como será o estudo audiovisual" className="flex flex-wrap gap-x-6 gap-y-2 text-sm text-destaque-claro">
            <li>36 tentativas</li>
            <li>3 blocos</li>
            <li>Pausas entre blocos</li>
          </ul>
          <Link to="/estudo-audiovisual" className={acao}>{audiovisual?.situacao === 'CONCLUIDA' ? 'Ver minha participação no audiovisual' : audiovisual ? 'Continuar estudo audiovisual' : 'Participar do estudo audiovisual'}</Link>
        </section>

        <section aria-labelledby="titulo-outras-experiencias" className="space-y-6 border-t border-borda-controle pt-8">
          <div className="space-y-2">
            <h2 id="titulo-outras-experiencias" className="text-xl font-semibold">Outras experiências</h2>
            <p className="text-texto-secundario">Participe do estudo simples ou acesse os desafios do modo livre.</p>
          </div>
          <div className="grid gap-6 lg:grid-cols-2">
            <section aria-labelledby="titulo-estudo-a" className={cartao}>
              <p className="text-sm font-semibold text-texto-secundario">{liberado ? 'Pesquisa concluída' : 'Participe da pesquisa'}</p>
              <h3 id="titulo-estudo-a" className="text-xl font-semibold lg:text-2xl">Estudo de percepção temporal simples</h3>
              <p className="text-texto-secundario leading-relaxed">Estime durações em silêncio e com diferentes ritmos sonoros. São 9 tentativas, com pausas entre três blocos. Você poderá retomar de onde parou.</p>
              <Link to="/estudo-a" className={acao}>{liberado ? 'Ver minha participação' : 'Participar ou retomar estudo'}</Link>
            </section>

            <section aria-labelledby="titulo-modo-livre" className={cartao}>
              <p className="inline-flex items-center gap-2 rounded-full bg-destaque-claro/50 px-3 py-1 text-sm font-semibold" role="status">
                <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" className="h-4 w-4 shrink-0">
                  {liberado ? <path d="m5 12 4 4L19 6" /> : <><rect x="5" y="10" width="14" height="11" rx="2" /><path d="M8 10V7a4 4 0 0 1 8 0v3M12 14v3" /></>}
                </svg>
                {modoLivre === null ? 'Verificando desbloqueio…' : liberado ? 'Desbloqueado · diversão liberada' : 'Bloqueado · conclua a pesquisa para jogar'}
              </p>
              <h3 id="titulo-modo-livre" className="text-xl font-semibold lg:text-2xl">Modo livre</h3>
              <p className="text-texto-secundario leading-relaxed max-w-3xl lg:text-sm lg:leading-6">Brinque com o tempo! Jogue o modo clássico com 5, 10 e 15 segundos ou crie seus próprios desafios no modo livre. Chame os amigos e jogue quantas vezes quiser. Esta área é fora do estudo, apenas para brincar.</p>
              {!liberado && <p id="bloqueio-modo-livre" className="rounded-xl bg-fundo p-4 text-sm leading-relaxed lg:p-3 lg:leading-5">Conclua o estudo de percepção temporal simples e a etapa final do questionário para desbloquear. Depois, é só chamar os amigos e brincar!</p>}
              {liberado ? (
                <Link to="/modo-livre" className={acao}>Jogar modo livre</Link>
              ) : (
                <div className="lg:mt-auto">
                  <button type="button" disabled aria-describedby="bloqueio-modo-livre" className="inline-flex min-h-12 items-center justify-center rounded-xl bg-destaque-claro px-6 py-3 text-principal font-semibold disabled:cursor-not-allowed">Jogar modo livre — bloqueado</button>
                </div>
              )}
            </section>
          </div>
        </section>
      </main>
    </div>
  );
}
