import { useCallback, useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { consultarAudiovisual, continuarAudiovisual, criarAudiovisual, responderQuestionarioAudiovisual } from '../servicos/estudo_audiovisual';
import type { ContextoEstudo, RespostaQuestionario } from '../servicos/estudo';
import type { SessaoAudiovisual } from '../servicos/estudo_audiovisual';
import { prepararAudioEstudo } from '../utilitarios/audio_estudo';
import type { AudioEstudo } from '../utilitarios/audio_estudo';
import { usarRodadaAudiovisual } from '../ganchos/usarRodadaAudiovisual';
import { IndicadorCarregamento } from '../componentes/IndicadorCarregamento';
import { QuestionarioEstudo } from '../componentes/QuestionarioEstudo';
import { ResultadosAudiovisuais } from '../componentes/ResultadosAudiovisuais';

const botao = 'min-h-12 rounded-xl bg-destaque text-principal font-semibold px-6 py-3 disabled:opacity-50 disabled:cursor-not-allowed';

export function EstudoAudiovisual({ participanteId }: { participanteId: string }) {
  const [sessao, definirSessao] = useState<SessaoAudiovisual | null>(null);
  const [carregando, definirCarregando] = useState(true);
  const [consultaConfirmada, definirConsultaConfirmada] = useState(false);
  const [erro, definirErro] = useState<string | null>(null);
  const [consentimento, definirConsentimento] = useState(false);
  const [dispositivo, definirDispositivo] = useState<ContextoEstudo['dispositivo']>('COMPUTADOR');
  const [fones, definirFones] = useState('');
  const [volume, definirVolume] = useState(0.5);
  const [audioOuvido, definirAudioOuvido] = useState(false);
  const [testando, definirTestando] = useState(false);
  const [reproduziu, definirReproduziu] = useState(false);
  const testeRef = useRef<AudioEstudo | null>(null);
  const versaoTeste = useRef(0);
  const timerTeste = useRef<ReturnType<typeof setTimeout> | null>(null);
  const [ocupado, definirOcupado] = useState(false);
  const [criacaoIncerta, definirCriacaoIncerta] = useState(false);
  const atualizar = useCallback((s: SessaoAudiovisual) => { definirSessao(s); definirErro(null); }, []);
  const rodada = usarRodadaAudiovisual(participanteId, atualizar);
  const tituloRef = useRef<HTMLHeadingElement>(null);

  const carregar = useCallback(async () => {
    definirCarregando(true);
    definirErro(null);
    try { definirSessao(await consultarAudiovisual(participanteId)); definirConsultaConfirmada(true); definirCriacaoIncerta(false); }
    catch { definirErro('Não foi possível consultar a sessão. Verifique sua conexão.'); }
    finally { definirCarregando(false); }
  }, [participanteId]);
  useEffect(() => {
    let presente = true;
    consultarAudiovisual(participanteId).then(s => { if (presente) { definirSessao(s); definirConsultaConfirmada(true); definirCarregando(false); } })
      .catch(() => { if (presente) { definirErro('Não foi possível consultar a sessão. Verifique sua conexão.'); definirCarregando(false); } });
    return () => { presente = false; };
  }, [participanteId]);
  useEffect(() => { tituloRef.current?.focus(); }, [rodada.estado, sessao?.proxima?.id, sessao?.situacao, sessao?.questionario_pendente?.tentativa_id]);

  const pararTeste = useCallback(() => {
    versaoTeste.current++;
    testeRef.current?.parar();
    testeRef.current = null;
    if (timerTeste.current !== null) clearTimeout(timerTeste.current);
    timerTeste.current = null;
  }, []);
  useEffect(() => {
    const ocultar = () => { if (document.hidden) { pararTeste(); definirTestando(false); definirReproduziu(false); definirAudioOuvido(false); } };
    document.addEventListener('visibilitychange', ocultar);
    return () => { pararTeste(); document.removeEventListener('visibilitychange', ocultar); };
  }, [pararTeste]);

  async function testarAudio() {
    pararTeste();
    const versao = versaoTeste.current;
    definirTestando(true);
    definirErro(null);
    definirReproduziu(false);
    definirAudioOuvido(false);
    try {
      const audio = await prepararAudioEstudo('LENTO', volume, motivo => {
        pararTeste(); definirTestando(false); definirErro(`O áudio foi interrompido. ${motivo ?? ''} Teste novamente.`);
      });
      if (versao !== versaoTeste.current) { audio.parar(); return; }
      testeRef.current = audio;
      audio.iniciar();
      if (versao !== versaoTeste.current) return;
      timerTeste.current = setTimeout(() => {
        pararTeste(); definirTestando(false); definirReproduziu(true);
      }, 2200);
    } catch {
      if (versao !== versaoTeste.current) return;
      definirTestando(false);
      definirErro('Não foi possível reproduzir o áudio. Verifique as permissões e teste novamente.');
    }
  }

  async function participar() {
    if (ocupado || criacaoIncerta || !consentimento || !audioOuvido || !fones || testando) return;
    definirOcupado(true);
    try { atualizar(await criarAudiovisual(participanteId, { consentimento: true, audio_testado: true, dispositivo, usa_fones: fones === 'sim', volume })); }
    catch { definirCriacaoIncerta(true); definirErro('Não foi possível confirmar a sessão. Consulte novamente antes de continuar.'); }
    finally { definirOcupado(false); }
  }
  async function continuar() {
    if (ocupado) return;
    definirOcupado(true);
    try { atualizar(await continuarAudiovisual(participanteId)); }
    catch { await carregar(); }
    finally { definirOcupado(false); }
  }
  async function responder(resposta: RespostaQuestionario) {
    if (ocupado) return;
    definirOcupado(true);
    try { atualizar(await responderQuestionarioAudiovisual(participanteId, resposta)); }
    catch {
      // Também trata resposta perdida/duas abas sem sobrescrever questionário salvo.
      try {
        const atual = await consultarAudiovisual(participanteId);
        if (atual) atualizar(atual);
        definirErro('Consulte a etapa atual. Se a pergunta continua visível, sua resposta não foi confirmada; tente novamente.');
      } catch { definirErro('Não foi possível confirmar as respostas. Verifique sua conexão e consulte a sessão.'); }
    } finally { definirOcupado(false); }
  }

  const ativa = rodada.estado === 'ativa';
  const totalBlocoAtual = sessao?.blocos.find(b => b.posicao === sessao.proxima?.bloco)?.total
    ?? (sessao ? sessao.total / sessao.ordem_condicoes.length : 12);
  const protegida = ['ativa', 'preparando', 'preparacao', 'salvando', 'confirmacao'].includes(rodada.estado);
  return (
    <div className={`min-h-screen ${ativa ? 'bg-principal text-branco' : 'bg-fundo text-principal'}`}>
      <main id="conteudo-principal" tabIndex={-1} className={`max-w-2xl mx-auto px-5 py-10 space-y-6 ${(!sessao && consultaConfirmada) || sessao?.situacao === 'CONCLUIDA' ? 'lg:max-w-6xl lg:px-8 lg:py-12' : ''}`}>
        {!protegida && <Link to="/inicio" className="inline-flex min-h-11 items-center underline">Voltar ao início</Link>}
        <h1 ref={tituloRef} tabIndex={-1} className="text-2xl font-semibold">
          {ativa ? 'Em andamento' : rodada.estado === 'interrompida' ? 'Tentativa interrompida' : 'Estudo de percepção temporal audiovisual'}
        </h1>
        {erro && !protegida && <p role="alert" className="rounded-xl border border-red-700 p-4">{erro} <button className="underline min-h-11" disabled={ocupado || carregando || testando} onClick={() => void carregar()}>Consultar sessão</button></p>}
        {carregando ? <IndicadorCarregamento mensagem="Consultando sessão..." /> : !consultaConfirmada ? null : !sessao ? (
          <section className="bg-branco rounded-2xl p-6 space-y-5 border border-destaque-claro lg:grid lg:grid-cols-2 lg:gap-10 lg:space-y-0 lg:p-10">
            <div className="space-y-5">
              <p>Você vai estimar intervalos de 5, 10 e 15 segundos, em condições de silêncio ou bipes e com ou sem fotografias estáticas. São 36 tentativas, organizadas em três blocos de 12, com pausas livres entre os blocos.</p>
              <p>Antes de cada tentativa, informaremos o tempo-alvo. Toque em Finalizar quando acreditar que esse intervalo terminou. Estime sem contar segundos nem usar os bipes como contagem.</p>
              <p>A participação é voluntária. Você pode interromper ou sair a qualquer momento. Guardaremos suas estimativas e respostas com um identificador, as condições apresentadas, a categoria de dispositivo, o uso declarado de fones e o volume configurado para análise acadêmica. As fotografias incluem cenas de natureza, ambientes e atividades. Este estudo é independente do estudo simples e não altera o acesso ao modo livre.</p>
              <label className="flex gap-3 items-start min-h-12"><input type="checkbox" checked={consentimento} onChange={e => definirConsentimento(e.target.checked)} className="mt-1 h-5 w-5" />Li a explicação e concordo em participar.</label>
            </div>
            <div className="space-y-5">
              <label className="block">Dispositivo usado
                <select value={dispositivo} onChange={e => definirDispositivo(e.target.value as ContextoEstudo['dispositivo'])} className="block w-full border border-borda-controle rounded-lg p-3 mt-2">
                  <option value="COMPUTADOR">Computador</option><option value="CELULAR">Celular</option><option value="TABLET">Tablet</option><option value="OUTRO">Outro</option>
                </select>
              </label>
              <label className="block">Está usando fones de ouvido?
                <select value={fones} onChange={e => definirFones(e.target.value)} className="block w-full border border-borda-controle rounded-lg p-3 mt-2"><option value="">Selecione</option><option value="sim">Sim</option><option value="nao">Não</option></select>
              </label>
              <p>Fones são recomendados. Ajuste também o volume do dispositivo para um nível confortável e mantenha-o durante a sessão.</p>
              <label className="block">Volume do teste e das tentativas
                <input aria-label="Volume do teste e das tentativas" type="range" min="0.1" max="1" step="0.05" value={volume} disabled={testando} onChange={e => { definirVolume(Number(e.target.value)); definirAudioOuvido(false); definirReproduziu(false); }} className="block w-full min-h-11" />
              </label>
              <button className={botao} disabled={testando} onClick={() => void testarAudio()}>{testando ? 'Reproduzindo teste...' : 'Testar áudio'}</button>
              {reproduziu && <label className="flex gap-3 min-h-12 items-center"><input type="checkbox" checked={audioOuvido} onChange={e => definirAudioOuvido(e.target.checked)} className="h-5 w-5" />Ouvi os bipes em volume confortável.</label>}
              <button className={`${botao} block w-full`} disabled={!consentimento || !fones || !audioOuvido || testando || ocupado || criacaoIncerta} onClick={() => void participar()}>Iniciar participação</button>
            </div>
          </section>
        ) : rodada.estado === 'preparando' || rodada.estado === 'salvando' ? (
          <p role="status">{rodada.estado === 'preparando' ? 'Preparando imagem e áudio...' : 'Confirmando salvamento...'}</p>
        ) : rodada.estado === 'preparacao' ? (
          <section className="min-h-[60vh] flex flex-col items-center justify-center gap-6" aria-label="Preparação da tentativa">
            <p className="text-lg font-medium">Prepare-se. A tentativa vai começar.</p>
            <IndicadorCarregamento mensagem="Iniciando..." />
          </section>
        ) : rodada.estado === 'confirmacao' ? (
          <section className="space-y-4"><p role="alert">{rodada.erro}</p><button className={botao} disabled={rodada.consultando} onClick={() => void rodada.verificarConfirmacao()}>Consultar confirmação</button></section>
        ) : rodada.estado === 'interrompida' ? (
          <section className="space-y-5"><p role="status">A tentativa foi interrompida. Vamos tentar novamente?</p>{rodada.erro && <p>{rodada.erro}</p>}<p>As tentativas concluídas foram preservadas.</p>
            <button className={botao} onClick={() => { if (sessao.proxima) void rodada.iniciar(sessao.proxima, sessao.volume); }}>Recomeçar</button>
          </section>
        ) : ativa ? (
          <section aria-label="Tentativa em andamento" className="flex flex-col items-center gap-6">
            <div aria-label="Área do estímulo visual" className="aspect-[5/4] w-full max-w-[500px] bg-principal">
              {rodada.imagem && <img src={rodada.imagem} alt="Imagem apresentada nesta tentativa" decoding="sync" loading="eager" draggable={false} className="h-full w-full object-contain" onError={() => rodada.interromper('A imagem não pôde ser exibida. Tente novamente.')} />}
            </div>
            <button type="button" className="w-full max-w-sm min-h-20 rounded-2xl bg-destaque text-principal text-2xl font-semibold" onClick={() => void rodada.finalizar()}>Finalizar</button>
          </section>
        ) : sessao.questionario_pendente ? (
          <QuestionarioEstudo key={`${sessao.questionario_pendente.tipo}-${sessao.questionario_pendente.tentativa_id ?? sessao.questionario_pendente.bloco ?? 'final'}`} pergunta={sessao.questionario_pendente} ocupado={ocupado} aoConfirmar={responder} />
        ) : sessao.situacao === 'CONCLUIDA' ? (
          <div className="space-y-7">
            <ResultadosAudiovisuais sessao={sessao} />
            <Link to="/inicio" className="inline-flex min-h-12 items-center rounded-xl bg-destaque px-6 py-3 font-semibold">Voltar às experiências</Link>
          </div>
        ) : sessao.situacao === 'INTERVALO' ? (
          <section className="space-y-5"><h2 className="text-xl font-semibold">Bloco {sessao.bloco_liberado} concluído</h2><p>Descanse o quanto quiser. Quando estiver pronto, continue para o próximo bloco.</p><p>{sessao.concluidas} de {sessao.total} tentativas concluídas.</p><button className={botao} disabled={ocupado} onClick={() => void continuar()}>Continuar</button></section>
        ) : sessao.proxima ? (
          <section className="bg-branco border border-destaque-claro rounded-2xl p-6 space-y-5">
            <p>Bloco {sessao.proxima.bloco} de 3 · tentativa {(sessao.proxima.ordem - 1) % totalBlocoAtual + 1} de {totalBlocoAtual}</p>
            <h2 className="text-2xl font-semibold">Estime {sessao.proxima.tempo_alvo_ms / 1000} segundos</h2>
            <p>Toque em Iniciar tentativa. Depois, toque em Finalizar quando acreditar que o tempo terminou. Estime sem contar segundos ou bipes.</p>
            <p>Mantenha esta tela aberta durante a tentativa. Uma interrupção permite recomeçar a mesma tentativa.</p>
            <button className={botao} onClick={() => void rodada.iniciar(sessao.proxima!, sessao.volume)}>Iniciar tentativa</button>
            <p className="text-sm text-texto-secundario">{sessao.concluidas} de {sessao.total} tentativas concluídas. Os resultados ficam disponíveis no encerramento.</p>
          </section>
        ) : null}
      </main>
    </div>
  );
}
