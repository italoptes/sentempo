import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { Administracao } from '../paginas/Administracao';
import { AdministracaoAudiovisual } from '../componentes/AdministracaoAudiovisual';
import { requisicao } from '../servicos/api';
import { baixarCSV } from '../servicos/administracao';
import { baixarCSVAudiovisual } from '../servicos/administracao_audiovisual';
import type { PainelAudiovisual } from '../servicos/administracao_audiovisual';
import { criarSessaoAudiovisual } from './dados_audiovisuais';

vi.mock('../servicos/api', async importar => ({ ...await importar<object>(), requisicao: vi.fn() }));
vi.mock('../servicos/administracao', async importar => ({ ...await importar<object>(), baixarCSV: vi.fn(), listarParticipantes: vi.fn() }));
vi.mock('../servicos/administracao_audiovisual', async importar => ({ ...await importar<object>(), baixarCSVAudiovisual: vi.fn().mockResolvedValue(undefined) }));
afterEach(() => { cleanup(); sessionStorage.clear(); vi.clearAllMocks(); });

function painel(): PainelAudiovisual {
  const sessao = criarSessaoAudiovisual();
  sessao.tentativas[0] = { ...sessao.tentativas[0], concluida: true, resultado_ms: 5123.456, erro_ms: 123.456,
    erro_absoluto_ms: 123.456, erro_relativo_percentual: 2.46912, erro_absoluto_relativo_percentual: 2.46912,
    questionario_respondido: true, confianca: null };
  return {
    versao_protocolo: 'ESTUDO_AUDIOVISUAL_V2', arquivada: false, tentativas_por_sessao: 9,
    controle: { versao_protocolo: 'ESTUDO_A_V2', com_referencia: 0, sem_referencia: 1, ambas_concluidas: 0 }, sessoes_total: 1, sessoes_completas: 0,
    sessoes_em_andamento: 1, tentativas_confirmadas: 1, pagina: 1, tamanho: 10, total_paginas: 1,
    analise: { criterio_inclusao: 'SESSOES_CONCLUIDAS', participantes: 0, estatisticas: [] },
    acompanhamento: { criterio_inclusao: 'TODAS_TENTATIVAS_CONFIRMADAS', estatisticas: [{
      condicao_sonora: 'SEM_ESTIMULO', condicao_visual: 'SEM_IMAGEM', tempo_alvo_ms: 5000,
      quantidade: 1, participantes: 1, erro_medio_ms: 123.456, erro_absoluto_medio_ms: 123.456,
      erro_relativo_medio_percentual: 2.46912, erro_absoluto_relativo_medio_percentual: 2.46912,
    }] },
    sessoes: [{ ...sessao, concluidas: 1, codigo_participante: 'p1', nome_participante: 'Ana Audiovisual', controle_concluido: false,
      situacao: 'EM_ANDAMENTO', respostas_blocos: [{ bloco: 1, agradabilidade: null, ansiedade: 2 }] }],
  };
}

it('acrescenta a aba sem consultar ou exportar o audiovisual nas abas antigas', async () => {
  sessionStorage.setItem('sentempo_admin_token', 'token-teste');
  vi.mocked(requisicao).mockImplementation(async caminho => caminho.includes('estudo-audiovisual') ? painel() : {
    versao_protocolo: 'ESTUDO_A_V2', sessoes_total: 0, sessoes_completas: 0, tentativas_concluidas: 0,
    pagina: 1, total_paginas: 0, sessoes: [], estatisticas: [],
  });
  render(<Administracao />);
  await screen.findByText('Nenhuma tentativa confirmada no Estudo A.');
  expect(screen.getAllByRole('tab')).toHaveLength(3);
  expect(vi.mocked(requisicao).mock.calls.some(([url]) => url.includes('estudo-audiovisual'))).toBe(false);
  fireEvent.click(screen.getByRole('tab', { name: 'Estudo audiovisual' }));
  await screen.findByText('Nenhuma sessão audiovisual completa para análise.');
  expect(requisicao).toHaveBeenCalledWith('/administracao/estudo-audiovisual?pagina=1&tamanho=10&versao=ESTUDO_AUDIOVISUAL_V2', { token: 'token-teste' });
  fireEvent.click(screen.getByRole('button', { name: 'Exportar CSV' }));
  await waitFor(() => expect(baixarCSVAudiovisual).toHaveBeenCalledWith('token-teste', 'ESTUDO_AUDIOVISUAL_V2'));
  expect(baixarCSV).not.toHaveBeenCalled();
  fireEvent.keyDown(screen.getByRole('tab', { name: 'Estudo audiovisual' }), { key: 'Home' });
  expect(await screen.findByText('Nenhuma tentativa confirmada no Estudo A.')).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: 'Exportar CSV' }));
  await waitFor(() => expect(baixarCSV).toHaveBeenCalledWith('token-teste', 'ESTUDO_A'));
});

it('mostra parciais no acompanhamento e distingue recusa de pergunta pendente', async () => {
  vi.mocked(requisicao).mockResolvedValue(painel());
  render(<AdministracaoAudiovisual token="token-teste" />);
  await screen.findByText('Nenhuma sessão audiovisual completa para análise.');
  fireEvent.click(screen.getByText('Acompanhamento de todas as tentativas confirmadas'));
  expect(screen.getByRole('region', { name: 'Acompanhamento audiovisual — inclui sessões parciais' })).toBeTruthy();
  fireEvent.click(screen.getByText('Participante Ana Audiovisual'));
  const bloco = screen.getByRole('region', { name: 'Bloco audiovisual 1' });
  expect(within(bloco).getByText('5,12 s')).toBeTruthy();
  expect(within(bloco).getAllByText('Não respondeu').length).toBeGreaterThan(0);
  expect(within(bloco).getAllByText('Pendente').length).toBeGreaterThan(0);
  expect(within(bloco).getByText(/Ansiedade do bloco: 2\/7/)).toBeTruthy();
  expect(screen.getAllByText('I704')).toHaveLength(3);
});

it('pagina sessões sem perder o critério de análise e permite repetir consulta com erro', async () => {
  const dados = { ...painel(), total_paginas: 2 };
  vi.mocked(requisicao).mockResolvedValueOnce(dados).mockRejectedValueOnce(new Error('Offline')).mockResolvedValueOnce({ ...dados, pagina: 2 });
  render(<AdministracaoAudiovisual token="token-teste" />);
  fireEvent.click(await screen.findByRole('button', { name: 'Próxima' }));
  expect(await screen.findByRole('alert')).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: 'Tentar novamente' }));
  expect(await screen.findByText('Página 2 de 2')).toBeTruthy();
  expect(requisicao).toHaveBeenLastCalledWith('/administracao/estudo-audiovisual?pagina=2&tamanho=10&versao=ESTUDO_AUDIOVISUAL_V2', { token: 'token-teste' });
  expect(screen.queryByRole('alert')).toBeNull();
});

it('falha de exportação mantém a aba audiovisual e informa o erro', async () => {
  sessionStorage.setItem('sentempo_admin_token', 'token-teste');
  vi.mocked(requisicao).mockImplementation(async caminho => caminho.includes('estudo-audiovisual') ? painel() : {
    versao_protocolo: 'ESTUDO_A_V2', sessoes_total: 0, sessoes_completas: 0, tentativas_concluidas: 0, pagina: 1,
    total_paginas: 0, sessoes: [], estatisticas: [],
  });
  vi.mocked(baixarCSVAudiovisual).mockRejectedValueOnce(new Error('Não foi possível exportar o audiovisual'));
  render(<Administracao />);
  fireEvent.click(screen.getByRole('tab', { name: 'Estudo audiovisual' }));
  await screen.findByText('Nenhuma sessão audiovisual completa para análise.');
  fireEvent.click(screen.getByRole('button', { name: 'Exportar CSV' }));
  expect(await screen.findByRole('alert')).toHaveProperty('textContent', 'Não foi possível exportar o audiovisual');
  expect(screen.getByRole('tab', { name: 'Estudo audiovisual' }).getAttribute('aria-selected')).toBe('true');
});

it('consulta e exporta o histórico selecionado sem misturar com a versão atual', async () => {
  sessionStorage.setItem('sentempo_admin_token', 'token-teste');
  vi.mocked(requisicao).mockImplementation(async caminho => {
    if (!caminho.includes('estudo-audiovisual')) return { versao_protocolo: 'ESTUDO_A_V2', sessoes_total: 0, sessoes_completas: 0, tentativas_concluidas: 0, pagina: 1, total_paginas: 0, sessoes: [], estatisticas: [] };
    const dados = painel();
    return caminho.includes('versao=ESTUDO_AUDIOVISUAL_V1')
      ? { ...dados, versao_protocolo: 'ESTUDO_AUDIOVISUAL_V1', arquivada: true, tentativas_por_sessao: 36,
          sessoes: dados.sessoes.map(s => ({ ...s, arquivada: true })) }
      : dados;
  });
  render(<Administracao />);
  fireEvent.click(screen.getByRole('tab', { name: 'Estudo audiovisual' }));
  await screen.findByText(/Versão ESTUDO_AUDIOVISUAL_V2/);
  fireEvent.change(screen.getByLabelText('Versão do estudo audiovisual'), { target: { value: 'ESTUDO_AUDIOVISUAL_V1' } });
  expect(await screen.findByText(/Protocolo arquivado, disponível apenas para consulta/)).toBeTruthy();
  expect(screen.getByText(/Versão ESTUDO_AUDIOVISUAL_V1 · 36 tentativas/)).toBeTruthy();
  expect(screen.getByText('Arquivadas incompletas')).toBeTruthy();
  expect(screen.getByText('Arquivada · incompleta')).toBeTruthy();
  expect(screen.queryByRole('region', { name: 'Referência do estudo simples' })).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: 'Exportar CSV' }));
  await waitFor(() => expect(baixarCSVAudiovisual).toHaveBeenCalledWith('token-teste', 'ESTUDO_AUDIOVISUAL_V1'));
  fireEvent.change(screen.getByLabelText('Versão do estudo audiovisual'), { target: { value: 'ESTUDO_AUDIOVISUAL_V2' } });
  expect(await screen.findByRole('region', { name: 'Referência do estudo simples' })).toBeTruthy();
  expect(screen.queryByText('Arquivadas incompletas')).toBeNull();
});
