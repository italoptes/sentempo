import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { enderecoImagemEstudo, prepararImagemEstudo } from '../utilitarios/imagens_estudo';
import { criarSessaoAudiovisual } from './dados_audiovisuais';

const posicao = criarSessaoAudiovisual().tentativas[3];
const imagensCriadas: ImagemTeste[] = [];
const ultima = () => imagensCriadas[imagensCriadas.length - 1];
class ImagemTeste {
  src = '';
  onload: (() => void) | null = null;
  onerror: (() => void) | null = null;
  naturalWidth = 500;
  naturalHeight = 400;
  decode = vi.fn().mockResolvedValue(undefined);
  removeAttribute = vi.fn();
  constructor() { imagensCriadas.push(this); }
}
beforeEach(() => { vi.stubGlobal('Image', ImagemTeste); });
afterEach(() => { vi.unstubAllGlobals(); vi.useRealTimers(); });

it('carrega e decodifica somente a imagem planejada antes de liberá-la', async () => {
  const promessa = prepararImagemEstudo(posicao, new AbortController().signal);
  expect(ultima().src).toBe('/images/estudo-audiovisual/I662.jpg');
  expect(ultima().decode).not.toHaveBeenCalled();
  ultima().onload?.();
  expect(await promessa).toBe('/images/estudo-audiovisual/I662.jpg');
  expect(ultima().decode).toHaveBeenCalledOnce();
});

it('não carrega foto na condição sem imagem e rejeita imagens fora da categoria', async () => {
  expect(await prepararImagemEstudo({ ...posicao, condicao_visual: 'SEM_IMAGEM', imagem_id: null }, new AbortController().signal)).toBeNull();
  expect(() => enderecoImagemEstudo({ ...posicao, imagem_id: 'I460' })).toThrow();
  expect(() => enderecoImagemEstudo({ ...posicao, imagem_id: '../outra' })).toThrow();
  expect(() => enderecoImagemEstudo({ ...posicao, condicao_visual: 'SEM_IMAGEM' })).toThrow();
});

it('falha de carregamento ou decodificação impede liberar a imagem', async () => {
  const erroRede = prepararImagemEstudo(posicao, new AbortController().signal);
  ultima().onerror?.();
  await expect(erroRede).rejects.toThrow('carregar a imagem');
  const erroDecode = prepararImagemEstudo(posicao, new AbortController().signal);
  ultima().decode.mockRejectedValue(new Error('Inválida'));
  ultima().onload?.();
  await expect(erroDecode).rejects.toThrow('preparar a imagem');
});

it('cancela carregamento na saída e rejeita imagem sem dimensões', async () => {
  const controle = new AbortController();
  const cancelada = prepararImagemEstudo(posicao, controle.signal);
  controle.abort();
  await expect(cancelada).rejects.toThrow('interrompida');
  expect(ultima().onload).toBeNull();
  const vazia = prepararImagemEstudo(posicao, new AbortController().signal);
  ultima().naturalWidth = 0;
  ultima().onload?.();
  await expect(vazia).rejects.toThrow('exibida');
});

it('encerra uma preparação cuja imagem não responde', async () => {
  vi.useFakeTimers();
  const pendente = prepararImagemEstudo(posicao, new AbortController().signal);
  const rejeicao = expect(pendente).rejects.toThrow('não carregou');
  await vi.advanceTimersByTimeAsync(15000);
  await rejeicao;
  expect(ultima().onload).toBeNull();
});
