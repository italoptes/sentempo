import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { EstudoAudiovisual } from '../paginas/EstudoAudiovisual';
import { Inicio } from '../paginas/Inicio';
import { consultarAudiovisual, continuarAudiovisual, criarAudiovisual, responderQuestionarioAudiovisual, salvarResultadoAudiovisual } from '../servicos/estudo_audiovisual';
import { prepararAudioEstudo } from '../utilitarios/audio_estudo';
import { prepararImagemEstudo } from '../utilitarios/imagens_estudo';
import { criarSessaoAudiovisual } from './dados_audiovisuais';

vi.mock('../servicos/estudo_audiovisual', () => ({ consultarAudiovisual: vi.fn(), continuarAudiovisual: vi.fn(), criarAudiovisual: vi.fn(), responderQuestionarioAudiovisual: vi.fn(), salvarResultadoAudiovisual: vi.fn() }));
vi.mock('../utilitarios/audio_estudo', () => ({ prepararAudioEstudo: vi.fn() }));
vi.mock('../utilitarios/imagens_estudo', () => ({ prepararImagemEstudo: vi.fn() }));
beforeEach(() => {
  Object.defineProperty(document, 'hidden', { configurable: true, value: false });
  vi.mocked(prepararAudioEstudo).mockResolvedValue({ iniciar: vi.fn(), parar: vi.fn() });
  vi.mocked(prepararImagemEstudo).mockImplementation(async p => p.imagem_id ? `/images/estudo-audiovisual/${p.imagem_id}.jpg` : null);
});
afterEach(cleanup);
function montar() { return render(<MemoryRouter><EstudoAudiovisual participanteId="p1" /></MemoryRouter>); }

it('exige consentimento, fones declarados e áudio confirmado; consulta criação incerta antes de repetir', async () => {
  vi.mocked(consultarAudiovisual).mockResolvedValueOnce(null).mockResolvedValue(criarSessaoAudiovisual());
  vi.mocked(criarAudiovisual).mockRejectedValue(new Error('Resposta perdida'));
  montar();
  const participar = await screen.findByRole('button', { name: 'Iniciar participação' });
  expect((participar as HTMLButtonElement).disabled).toBe(true);
  expect(criarAudiovisual).not.toHaveBeenCalled();
  fireEvent.click(screen.getByLabelText('Li a explicação e concordo em participar.'));
  fireEvent.change(screen.getByLabelText('Está usando fones de ouvido?'), { target: { value: 'nao' } });
  fireEvent.click(screen.getByRole('button', { name: 'Testar áudio' }));
  fireEvent.click(await screen.findByLabelText('Ouvi os bipes em volume confortável.', {}, { timeout: 4000 }));
  fireEvent.click(participar);
  await screen.findByText(/Não foi possível confirmar a sessão/);
  expect((participar as HTMLButtonElement).disabled).toBe(true);
  expect(criarAudiovisual).toHaveBeenCalledWith('p1', { consentimento: true, audio_testado: true, dispositivo: 'COMPUTADOR', usa_fones: false, volume: 0.5 });
  fireEvent.click(screen.getByRole('button', { name: 'Consultar sessão' }));
  expect(await screen.findByText('Bloco 1 de 3 · tentativa 1 de 12')).toBeTruthy();
  expect(criarAudiovisual).toHaveBeenCalledTimes(1);
});

it('mantém alvo e fotografia ocultos durante preparação; mostra a imagem só na medição', async () => {
  const sessao = criarSessaoAudiovisual();
  sessao.proxima = sessao.tentativas[3];
  vi.mocked(consultarAudiovisual).mockResolvedValue(sessao);
  vi.mocked(salvarResultadoAudiovisual).mockResolvedValue({ ...sessao, concluidas: 4, situacao: 'QUESTIONARIO_TENTATIVA', questionario_pendente: { tipo: 'TENTATIVA', tentativa_id: 'av-4' } });
  montar();
  expect(await screen.findByRole('heading', { name: 'Estime 5 segundos' })).toBeTruthy();
  expect(screen.queryByRole('img')).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: 'Iniciar tentativa' }));
  expect(await screen.findByText('Prepare-se. A tentativa vai começar.')).toBeTruthy();
  expect(screen.queryByRole('img')).toBeNull();
  const finalizar = await screen.findByRole('button', { name: 'Finalizar' }, { timeout: 3000 });
  expect(screen.getByRole('img', { name: 'Imagem apresentada nesta tentativa' }).getAttribute('src')).toBe('/images/estudo-audiovisual/I460.jpg');
  expect(screen.queryByText('Estime 5 segundos')).toBeNull();
  expect(screen.queryByText(/de 36 tentativas/)).toBeNull();
  expect(screen.queryByRole('progressbar')).toBeNull();
  expect(screen.queryByText('Baixa ativação')).toBeNull();
  await waitFor(() => expect(vi.mocked(prepararAudioEstudo).mock.results.length).toBeGreaterThan(0));
  await new Promise(r => setTimeout(r, 30));
  fireEvent.click(finalizar);
  expect(await screen.findByText('Quão confiante você está de que finalizou próximo do tempo-alvo?')).toBeTruthy();
  expect(screen.queryByRole('img')).toBeNull();
  expect(screen.queryByRole('table')).toBeNull();
  expect(salvarResultadoAudiovisual).toHaveBeenCalledWith('p1', 'av-4', expect.any(Number));
});

it('falha da imagem exibida interrompe sem salvar e oferece a mesma tentativa', async () => {
  const sessao = criarSessaoAudiovisual();
  sessao.proxima = sessao.tentativas[3];
  vi.mocked(consultarAudiovisual).mockResolvedValue(sessao);
  montar();
  fireEvent.click(await screen.findByRole('button', { name: 'Iniciar tentativa' }));
  const imagem = await screen.findByRole('img', { name: 'Imagem apresentada nesta tentativa' }, { timeout: 3000 });
  fireEvent.error(imagem);
  expect(await screen.findByRole('heading', { name: 'Tentativa interrompida' })).toBeTruthy();
  expect(screen.getByRole('button', { name: 'Recomeçar' })).toBeTruthy();
  expect(salvarResultadoAudiovisual).not.toHaveBeenCalled();
});

it('retoma pergunta pendente e envia recusa para a API audiovisual', async () => {
  const sessao = criarSessaoAudiovisual();
  vi.mocked(consultarAudiovisual).mockResolvedValue({ ...sessao, situacao: 'QUESTIONARIO_TENTATIVA', questionario_pendente: { tipo: 'TENTATIVA', tentativa_id: 'av-1' } });
  vi.mocked(responderQuestionarioAudiovisual).mockResolvedValue({ ...sessao, proxima: sessao.tentativas[1], concluidas: 1 });
  montar();
  fireEvent.click(await screen.findByLabelText('Prefiro não responder'));
  expect(screen.queryByRole('button', { name: 'Iniciar tentativa' })).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: 'Continuar' }));
  expect(await screen.findByText('Bloco 1 de 3 · tentativa 2 de 12')).toBeTruthy();
  expect(responderQuestionarioAudiovisual).toHaveBeenCalledWith('p1', { tipo: 'TENTATIVA', tentativa_id: 'av-1', confianca: null });
});

it('pausa só avança por ação e resultados finais não anunciam desbloqueio do jogo', async () => {
  const sessao = criarSessaoAudiovisual();
  const intervalo = { ...sessao, situacao: 'INTERVALO' as const, concluidas: 12, proxima: sessao.tentativas[12] };
  vi.mocked(consultarAudiovisual).mockResolvedValue(intervalo);
  vi.mocked(continuarAudiovisual).mockResolvedValue({ ...intervalo, situacao: 'EM_ANDAMENTO', bloco_liberado: 2 });
  const vista = montar();
  expect(await screen.findByRole('heading', { name: 'Bloco 1 concluído' })).toBeTruthy();
  expect(continuarAudiovisual).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole('button', { name: 'Continuar' }));
  expect(await screen.findByText('Bloco 2 de 3 · tentativa 1 de 12')).toBeTruthy();
  expect(continuarAudiovisual).toHaveBeenCalledWith('p1');
  vista.unmount();
  vi.mocked(consultarAudiovisual).mockResolvedValue({ ...sessao, situacao: 'CONCLUIDA', concluidas: 36, proxima: null, concluida_em: '2026-12-06T12:30:00Z' });
  montar();
  expect(await screen.findByRole('heading', { name: 'As 36 tentativas foram concluídas' })).toBeTruthy();
  expect(screen.getByRole('table')).toBeTruthy();
  expect(screen.queryByText('Modo livre desbloqueado!')).toBeNull();
  expect(screen.queryByRole('link', { name: 'Jogar modo livre' })).toBeNull();
});

it('erro de consulta não abre consentimento nem cria nova participação', async () => {
  vi.mocked(consultarAudiovisual).mockRejectedValue(new Error('Sem rede'));
  montar();
  expect(await screen.findByRole('alert')).toBeTruthy();
  expect(screen.queryByRole('button', { name: 'Iniciar participação' })).toBeNull();
  expect(criarAudiovisual).not.toHaveBeenCalled();
});

it('início oferece continuar a sessão audiovisual sem depender do estudo simples', async () => {
  vi.mocked(consultarAudiovisual).mockResolvedValue({ ...criarSessaoAudiovisual(), concluidas: 7 });
  render(<MemoryRouter><Inicio participante={{ id: 'p1', nome: 'Ana', codigo: '0042', novo_participante: false, progresso: { concluidas: 0, total: 9 }, combinacoes: [], tentativas: [], tentativas_livres: [] }} modoLivre={{ desbloqueado: false, tempos: [] }} tutorialAberto={false} onFecharTutorial={vi.fn()} onSair={vi.fn()} onRecarregar={vi.fn().mockResolvedValue(undefined)} /></MemoryRouter>);
  expect(await screen.findByRole('link', { name: 'Continuar estudo audiovisual' })).toBeTruthy();
  expect(screen.getByText('7 de 36 tentativas concluídas')).toBeTruthy();
  expect((screen.getByRole('button', { name: 'Jogar modo livre — bloqueado' }) as HTMLButtonElement).disabled).toBe(true);
});
