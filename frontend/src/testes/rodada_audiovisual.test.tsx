import { act, cleanup, renderHook } from '@testing-library/react';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { usarRodadaAudiovisual } from '../ganchos/usarRodadaAudiovisual';
import { prepararAudioEstudo } from '../utilitarios/audio_estudo';
import { prepararImagemEstudo } from '../utilitarios/imagens_estudo';
import { consultarAudiovisual, salvarResultadoAudiovisual } from '../servicos/estudo_audiovisual';
import { criarSessaoAudiovisual } from './dados_audiovisuais';

vi.mock('../utilitarios/audio_estudo', () => ({ prepararAudioEstudo: vi.fn() }));
vi.mock('../utilitarios/imagens_estudo', () => ({ prepararImagemEstudo: vi.fn() }));
vi.mock('../servicos/estudo_audiovisual', () => ({ consultarAudiovisual: vi.fn(), salvarResultadoAudiovisual: vi.fn() }));
const sessao = criarSessaoAudiovisual();
const posicao = sessao.tentativas[3];
const iniciar = vi.fn(), parar = vi.fn();
let agora = 100;
beforeEach(() => {
  vi.useFakeTimers();
  agora = 100;
  vi.spyOn(performance, 'now').mockImplementation(() => agora);
  Object.defineProperty(document, 'hidden', { configurable: true, value: false });
  vi.mocked(prepararAudioEstudo).mockResolvedValue({ iniciar, parar });
  vi.mocked(prepararImagemEstudo).mockResolvedValue('/images/estudo-audiovisual/I460.jpg');
});
afterEach(() => { cleanup(); vi.useRealTimers(); vi.restoreAllMocks(); });
async function avancar() {
  await act(async () => { await vi.advanceTimersByTimeAsync(1000); });
  await act(async () => { await vi.advanceTimersByTimeAsync(20); });
}

it('aguarda a imagem antes de medir, inicia áudio no quadro ativo e salva uma vez', async () => {
  let resolver!: (endereco: string) => void;
  vi.mocked(prepararImagemEstudo).mockImplementationOnce(() => new Promise(r => { resolver = r; }));
  vi.mocked(salvarResultadoAudiovisual).mockResolvedValue(sessao);
  const { result } = renderHook(() => usarRodadaAudiovisual('p1', vi.fn()));
  let promessa!: Promise<void>;
  act(() => { promessa = result.current.iniciar(posicao, 0.5); });
  await avancar();
  expect(result.current.estado).toBe('preparando');
  expect(iniciar).not.toHaveBeenCalled();
  agora = 9000;
  await act(async () => { resolver('/images/estudo-audiovisual/I460.jpg'); await promessa; });
  await avancar();
  expect(result.current.estado).toBe('ativa');
  expect(iniciar).toHaveBeenCalledTimes(1);
  agora = 14123.456;
  await act(async () => { await Promise.all([result.current.finalizar(), result.current.finalizar()]); });
  expect(salvarResultadoAudiovisual).toHaveBeenCalledTimes(1);
  expect(salvarResultadoAudiovisual).toHaveBeenCalledWith('p1', posicao.id, expect.closeTo(5123.456, 6));
  expect(result.current.imagem).toBeNull();
  expect(parar).toHaveBeenCalled();
});

it('troca de aba interrompe sem salvar e permite recomeçar a mesma posição', async () => {
  const { result } = renderHook(() => usarRodadaAudiovisual('p1', vi.fn()));
  await act(() => result.current.iniciar(posicao, 0.5));
  await avancar();
  act(() => {
    Object.defineProperty(document, 'hidden', { configurable: true, value: true });
    document.dispatchEvent(new Event('visibilitychange'));
  });
  expect(result.current.estado).toBe('interrompida');
  expect(result.current.imagem).toBeNull();
  await act(() => result.current.finalizar());
  expect(salvarResultadoAudiovisual).not.toHaveBeenCalled();
  Object.defineProperty(document, 'hidden', { configurable: true, value: false });
  await act(() => result.current.iniciar(posicao, 0.5));
  await avancar();
  expect(result.current.estado).toBe('ativa');
  expect(prepararImagemEstudo).toHaveBeenLastCalledWith(posicao, expect.any(AbortSignal));
});

it('falha da imagem cancela também o áudio que termina de preparar depois', async () => {
  let resolverAudio!: (controle: { iniciar: () => void; parar: () => void }) => void;
  vi.mocked(prepararAudioEstudo).mockImplementationOnce(() => new Promise(r => { resolverAudio = r; }));
  vi.mocked(prepararImagemEstudo).mockRejectedValueOnce(new Error('Imagem indisponível'));
  const { result } = renderHook(() => usarRodadaAudiovisual('p1', vi.fn()));
  await act(() => result.current.iniciar(posicao, 0.5));
  expect(result.current.estado).toBe('interrompida');
  await act(async () => { resolverAudio({ iniciar, parar }); });
  expect(parar).toHaveBeenCalled();
  expect(iniciar).not.toHaveBeenCalled();
  expect(salvarResultadoAudiovisual).not.toHaveBeenCalled();
});

it('falha de áudio durante a medição interrompe sem enviar resultado parcial', async () => {
  const { result } = renderHook(() => usarRodadaAudiovisual('p1', vi.fn()));
  await act(() => result.current.iniciar(posicao, 0.5));
  await avancar();
  act(() => vi.mocked(prepararAudioEstudo).mock.calls[0][2]('Áudio suspenso'));
  await act(() => result.current.finalizar());
  expect(result.current.estado).toBe('interrompida');
  expect(salvarResultadoAudiovisual).not.toHaveBeenCalled();
});

it('confirma salvamento perdido sem reenviar o resultado', async () => {
  const atualizar = vi.fn();
  const confirmada = { ...sessao, tentativas: [{ ...posicao, concluida: true }] };
  vi.mocked(salvarResultadoAudiovisual).mockRejectedValue(new Error('Sem confirmação'));
  vi.mocked(consultarAudiovisual).mockResolvedValue(confirmada);
  const { result } = renderHook(() => usarRodadaAudiovisual('p1', atualizar));
  await act(() => result.current.iniciar(posicao, 0.5));
  await avancar();
  agora = 5100;
  await act(() => result.current.finalizar());
  expect(result.current.estado).toBe('pronta');
  expect(atualizar).toHaveBeenCalledWith(confirmada);
  expect(salvarResultadoAudiovisual).toHaveBeenCalledTimes(1);
});

it('bloqueia nova tentativa enquanto a confirmação não puder ser consultada', async () => {
  vi.mocked(salvarResultadoAudiovisual).mockRejectedValue(new Error('Sem confirmação'));
  vi.mocked(consultarAudiovisual).mockRejectedValue(new Error('Sem conexão'));
  const { result } = renderHook(() => usarRodadaAudiovisual('p1', vi.fn()));
  await act(() => result.current.iniciar(posicao, 0.5));
  await avancar();
  agora = 5100;
  await act(() => result.current.finalizar());
  expect(result.current.estado).toBe('confirmacao');
  await act(() => result.current.iniciar(posicao, 0.5));
  expect(prepararAudioEstudo).toHaveBeenCalledTimes(1);
  vi.mocked(consultarAudiovisual).mockResolvedValue(sessao);
  await act(() => result.current.verificarConfirmacao());
  expect(result.current.estado).toBe('interrompida');
});

it('sair durante a preparação aborta a imagem e libera áudio pendente', async () => {
  let resolverAudio!: (controle: { iniciar: () => void; parar: () => void }) => void;
  vi.mocked(prepararAudioEstudo).mockImplementationOnce(() => new Promise(r => { resolverAudio = r; }));
  const { result, unmount } = renderHook(() => usarRodadaAudiovisual('p1', vi.fn()));
  let promessa!: Promise<void>;
  act(() => { promessa = result.current.iniciar(posicao, 0.5); });
  const sinal = vi.mocked(prepararImagemEstudo).mock.calls[0][1];
  unmount();
  expect(sinal.aborted).toBe(true);
  await act(async () => { resolverAudio({ iniciar, parar }); await promessa; });
  expect(parar).toHaveBeenCalled();
  expect(iniciar).not.toHaveBeenCalled();
});
