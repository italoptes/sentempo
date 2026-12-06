import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { consultarAudiovisual, salvarResultadoAudiovisual } from '../servicos/estudo_audiovisual';
import type { PosicaoAudiovisual, SessaoAudiovisual } from '../servicos/estudo_audiovisual';
import { prepararAudioEstudo } from '../utilitarios/audio_estudo';
import type { AudioEstudo } from '../utilitarios/audio_estudo';
import { prepararImagemEstudo } from '../utilitarios/imagens_estudo';
import type { EstadoEstudo } from './usarRodadaEstudo';
import { DURACAO_PREPARACAO_MS } from './usarRodadaEstudo';

export function usarRodadaAudiovisual(participanteId: string, aoAtualizar: (sessao: SessaoAudiovisual) => void) {
  const [estado, definirEstado] = useState<EstadoEstudo>('pronta');
  const [erro, definirErro] = useState<string | null>(null);
  const [consultando, definirConsultando] = useState(false);
  const [imagem, definirImagem] = useState<string | null>(null);
  const estadoRef = useRef<EstadoEstudo>('pronta');
  const operacao = useRef(0);
  const montado = useRef(true);
  const inicio = useRef<number | null>(null);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const quadro = useRef<number | null>(null);
  const audio = useRef<AudioEstudo | null>(null);
  const carregamento = useRef<AbortController | null>(null);
  const alvo = useRef<PosicaoAudiovisual | null>(null);
  const consultaEmAndamento = useRef(false);

  const mudar = useCallback((novo: EstadoEstudo) => {
    estadoRef.current = novo;
    if (montado.current) definirEstado(novo);
  }, []);
  const parar = useCallback(() => {
    operacao.current++;
    inicio.current = null;
    if (timer.current !== null) clearTimeout(timer.current);
    if (quadro.current !== null) cancelAnimationFrame(quadro.current);
    timer.current = null;
    quadro.current = null;
    carregamento.current?.abort();
    carregamento.current = null;
    audio.current?.parar();
    audio.current = null;
  }, []);
  const interromper = useCallback((motivo?: string) => {
    if (!['ativa', 'preparando', 'preparacao'].includes(estadoRef.current)) return;
    parar();
    if (montado.current) {
      definirImagem(null);
      definirErro(motivo ?? 'A medição foi interrompida. Nenhum resultado parcial foi enviado.');
    }
    mudar('interrompida');
  }, [mudar, parar]);

  useEffect(() => {
    montado.current = true;
    const visibilidade = () => { if (document.hidden) interromper(); };
    const sair = () => interromper();
    document.addEventListener('visibilitychange', visibilidade);
    window.addEventListener('pagehide', sair);
    return () => {
      montado.current = false;
      document.removeEventListener('visibilitychange', visibilidade);
      window.removeEventListener('pagehide', sair);
      parar();
    };
  }, [interromper, parar]);

  const iniciar = useCallback(async (posicao: PosicaoAudiovisual, volume: number) => {
    if (!['pronta', 'interrompida'].includes(estadoRef.current) || document.hidden) return;
    const numero = ++operacao.current;
    const controlador = new AbortController();
    carregamento.current = controlador;
    alvo.current = posicao;
    mudar('preparando');
    definirImagem(null);
    definirErro(null);
    try {
      // Tone.start é acionado no gesto do usuário, antes de aguardar a imagem.
      const promessaAudio = prepararAudioEstudo(posicao.condicao_sonora, volume, interromper).then(controle => {
        if (numero !== operacao.current || !montado.current) { controle.parar(); return; }
        audio.current = controle;
      });
      const [, endereco] = await Promise.all([promessaAudio, prepararImagemEstudo(posicao, controlador.signal)]);
      if (numero !== operacao.current || !montado.current) return;
      if (document.hidden) { interromper(); return; }
      definirImagem(endereco);
      mudar('preparacao');
      timer.current = setTimeout(() => {
        timer.current = null;
        if (numero !== operacao.current || !montado.current) return;
        if (document.hidden) { interromper(); return; }
        mudar('ativa');
      }, DURACAO_PREPARACAO_MS);
    } catch (falha) {
      if (numero !== operacao.current || !montado.current) return;
      interromper(falha instanceof Error ? falha.message : 'Não foi possível preparar a tentativa.');
    }
  }, [interromper, mudar]);

  useLayoutEffect(() => {
    if (estado !== 'ativa' || inicio.current !== null) return;
    // DOM da imagem já montado e conteúdo decodificado antes da medição.
    quadro.current = requestAnimationFrame(() => {
      quadro.current = null;
      if (estadoRef.current !== 'ativa' || document.hidden) { interromper(); return; }
      inicio.current = performance.now();
      try { audio.current?.iniciar(); }
      catch { interromper('Não foi possível iniciar o áudio. Tente novamente.'); }
    });
    return () => {
      if (quadro.current !== null) cancelAnimationFrame(quadro.current);
      quadro.current = null;
    };
  }, [estado, interromper]);

  const verificarConfirmacao = useCallback(async () => {
    if (!alvo.current || consultaEmAndamento.current) return;
    consultaEmAndamento.current = true;
    definirConsultando(true);
    try {
      const sessao = await consultarAudiovisual(participanteId);
      if (!montado.current) return;
      if (!sessao) throw new Error('Sessão indisponível');
      const tentativa = sessao.tentativas.find(t => t.id === alvo.current?.id);
      if (!tentativa) throw new Error('Tentativa ausente na confirmação');
      aoAtualizar(sessao);
      if (tentativa.concluida) {
        mudar('pronta');
        definirErro(null);
      } else {
        mudar('interrompida');
        definirErro('O servidor não confirmou um resultado para esta tentativa. Você pode recomeçá-la.');
      }
    } catch {
      if (montado.current) {
        mudar('confirmacao');
        definirErro('Não foi possível consultar a confirmação. Verifique sua conexão e consulte novamente.');
      }
    } finally {
      consultaEmAndamento.current = false;
      if (montado.current) definirConsultando(false);
    }
  }, [aoAtualizar, mudar, participanteId]);

  const finalizar = useCallback(async () => {
    if (estadoRef.current !== 'ativa' || inicio.current === null || !alvo.current) return;
    const resultado = performance.now() - inicio.current;
    const tentativaId = alvo.current.id;
    mudar('salvando');
    parar();
    definirImagem(null);
    try {
      const sessao = await salvarResultadoAudiovisual(participanteId, tentativaId, resultado);
      if (!montado.current) return;
      aoAtualizar(sessao);
      mudar('pronta');
    } catch {
      if (!montado.current) return;
      mudar('confirmacao');
      definirErro('O salvamento não foi confirmado. Consulte o servidor antes de continuar.');
      await verificarConfirmacao();
    }
  }, [aoAtualizar, mudar, parar, participanteId, verificarConfirmacao]);

  return { estado, imagem, erro, consultando, iniciar, finalizar, verificarConfirmacao, interromper };
}
