# Sentempo — planejamento do estudo, parte 3

**Atualizado em 7 de dezembro de 2026.** A revisão para nove tentativas está **implementada como `ESTUDO_AUDIOVISUAL_V2`**. A versão anterior de 36 tentativas permanece arquivada para consulta. O trabalho está registrado na branch `codex/5-estudo-parte-3` e acompanhado na [issue #5](https://github.com/italoptes/sentempo/issues/5). Revisão da equipe e piloto ainda pendentes; os testes técnicos não iniciaram a coleta oficial.

Este é o documento de referência do estudo audiovisual. **Toda mudança de planejamento deve atualizar as seções afetadas e o histórico na mesma entrega.** Após o início da coleta, alterações de protocolo precisam de identificação por versão, sem modificar retrospectivamente sessões realizadas.

## Protocolo atual: nove tentativas com imagens de alta ativação

Após o feedback do professor, a terceira etapa deixa de comparar níveis de ativação e retira a condição sem imagem. Todas as tentativas têm uma foto do grupo de alta ativação selecionado para o Sentempo. Os alvos de **5, 10 e 15 segundos permanecem**.

| Som do bloco | Alvo de 5 s | Alvo de 10 s | Alvo de 15 s | Total |
|---|---|---|---|---:|
| Silêncio | 1 tentativa com foto | 1 tentativa com foto | 1 tentativa com foto | 3 |
| Bip lento — 60 BPM | 1 tentativa com foto | 1 tentativa com foto | 1 tentativa com foto | 3 |
| Bip rápido — 120 BPM | 1 tentativa com foto | 1 tentativa com foto | 1 tentativa com foto | 3 |
| **Total** | **3** | **3** | **3** | **9** |

São **três blocos de três tentativas**, organizados pelo som. Em silêncio há imagem sem bip; nos demais blocos, imagem e bip juntos. Não há uma rodada adicional sem imagem.

### Fotos, ordem e questionários

- Permanecem ativas as fotos **I704 (Sailing 1), I662 (Research 1) e I476 (Lightning 3)**. As outras seis ficam documentadas como seleção histórica da primeira versão.
- Cada foto aparece três vezes: uma vez por som e uma vez por alvo. Permanecem as seis ordens sonoras e três rotações das imagens, com contador próprio da nova versão e ciclo de 18 alocações.
- Os três alvos são sorteados dentro de cada bloco, sem repetição. A restrição de três categorias visuais iguais seguidas deixa de se aplicar: agora todas são de alta ativação.
- Mantêm-se preparação, teste de áudio, ausência de treino, confiança após cada tentativa, agradabilidade e ansiedade após cada bloco, pausas e questionário final. Todas as perguntas continuam permitindo não responder.

### Acesso e referência sem imagem

**A entrada continua livre:** concluir o estudo simples não é requisito para iniciar o audiovisual. A referência sem imagem é o **ESTUDO_A_V2**, que usa os mesmos três sons e alvos; o protocolo histórico com pulsos aleatórios não será usado como equivalente.

Quando uma pessoa tiver concluído as duas etapas, será possível relacionar seus resultados por participante, som e alvo. O painel informa quantas pessoas têm essa referência e quantas não têm. Resultados sem referência continuam acessíveis, mas não entram como pares nessa comparação. As duas etapas não são fundidas em uma mesma média.

**Ideia registrada para uma revisão futura, não adotada agora:** exigir a conclusão do estudo simples antes do audiovisual facilitaria obter medidas das duas etapas para cada pessoa. Essa exigência também fixaria a ordem das experiências e precisaria ser considerada no planejamento. Comparar coletas em momentos diferentes não isola, por si só, o efeito da imagem; aprendizagem, ordem e contexto precisam ser considerados na análise. Alta ativação nas notas OASIS é um critério de seleção, não garantia de influência no tempo produzido.

### Estrutura implementada e acesso técnico da V2

- **Plano:** `backend/app/servicos/plano_estudo_visual.py` concentra as versões, os visuais, os limites dos blocos e a distribuição circular. O serviço de sessões persiste as nove posições uma vez e retoma esse mesmo plano.
- **Banco:** a migração `0007_audiovisual_nove`, posterior à `0006`, identifica a versão de cada tentativa e vincula-a à versão da sessão por chave estrangeira composta. As restrições aceitam blocos de 12 na V1 e de 3 na V2; na V2 exigem foto de alta ativação. O contador V1 é preservado e o V2 começa em zero. O downgrade é recusado se já houver sessão V2.
- **Participação:** a rota de tela continua `/estudo-audiovisual`. A consulta da API retorna apenas a V2; uma participação V1 não dispensa o novo consentimento. Todas as operações `POST` exigem o cabeçalho `X-Protocolo-Audiovisual: ESTUDO_AUDIOVISUAL_V2`. Sem ele, ou com V1, a API responde 409 e pede atualização da página. IDs de tentativas antigas não são aceitos na sessão nova. A entrada não consulta a conclusão do estudo simples como requisito.
- **Administração:** painel e CSV aceitam `versao=ESTUDO_AUDIOVISUAL_V2` (padrão) ou `versao=ESTUDO_AUDIOVISUAL_V1`. O seletor na aba audiovisual controla consulta e exportação. A análise principal usa sessões concluídas; o acompanhamento mantém todas as tentativas confirmadas da versão selecionada. A lista identifica V1 arquivada, completa ou incompleta.
- **Controle:** o painel mostra participantes com referência concluída, sem referência concluída e com ambas as etapas concluídas. O CSV acrescenta `arquivada`, `controle_versao` e `controle_sessao_id`; campos de controle ficam vazios quando não há ESTUDO_A_V2 concluído. A associação é por UUID do participante. Para análise pareada, selecionar ambas as etapas concluídas e relacionar também som e alvo; a tela não calcula automaticamente um efeito nem mistura as médias dos estudos.

A implantação deve executar `alembic upgrade head` antes da API atualizada, como já faz o Compose. A migração foi validada em banco descartável; **não foi aplicada à base real nesta entrega**. Ver [produção](../PRODUCAO.md).

### Validação da revisão

Backend: 95 testes aprovados em PostgreSQL isolado, incluindo migração real de sessões V1 completas e parciais, proteção contra perda no downgrade, restrições por versão, geração equilibrada, ciclo de 18 alocações, concorrência, fluxo de nove tentativas e relatórios separados. SQLite: 88 testes aprovados e sete específicos de PostgreSQL ignorados. Frontend: 69 testes aprovados, lint e build. A seleção e a exportação da versão arquivada têm cobertura própria. No Chrome, foi conferido o fluxo completo de nove tentativas com imagens reais, perguntas, pausas, interrupção e retomada, além do seletor de versões, CSV e painel em tela de celular, sem erros de JavaScript. Os testes técnicos usam perfis fictícios e não constituem coleta ou piloto científico.

## Tarefa, medição e resultados

A tarefa continua sendo de **produção temporal**: a pessoa conhece o alvo, inicia a tentativa e toca em Finalizar quando acredita que esse tempo passou. A foto permanece estática durante a medição; não usamos vídeos. A imagem é preparada antes, sem ser mostrada antecipadamente. A tela ativa oculta alvo, progresso, relógio e categoria emocional. O botão Finalizar mantém a posição.

Áudio e referência de `performance.now()` começam no próximo quadro de renderização após a preparação. Isso não constitui calibração física da latência de tela e som. O servidor calcula os erros assinado e absoluto em ms e suas versões relativas ao alvo. Erro negativo significa finalizar antes; positivo, depois. A proposta mantém erro relativo assinado como medida principal e absoluto relativo como secundária; método inferencial e amostra ainda precisam ser definidos.

Troca de aba, saída ou falha de áudio/imagem interrompe a medição sem salvar resultado parcial. A retomada preserva a posição e as perguntas pendentes. Se a confirmação de salvamento se perder, a interface consulta o servidor antes de permitir nova tentativa. Os resultados numéricos só aparecem ao participante após o encerramento do questionário final, inclusive se pulado.

Concluir o audiovisual não desbloqueia o modo livre: esse requisito continua vinculado ao estudo simples e seus questionários. Os estudos mantêm sessões e consentimentos próprios.

## Revisão da equipe e piloto

Antes da coleta oficial, revisar fluxo e CSV com a equipe e alinhar com o professor consentimento, público, amostra e análise. Fazer um piloto separado dos dados oficiais para avaliar clareza, duração, cansaço, funcionamento e percepção das fotos.

As notas OASIS não garantem a mesma reação no nosso público. Conteúdo, cor e complexidade variam; diferenças não podem ser atribuídas exclusivamente à ativação. Confiança, agradabilidade e ansiedade são autorrelatos da tarefa ou do bloco, não medidas diretas da ativação de cada foto. Uma tentativa por combinação e três fotos limitam a generalização.

## Consulta ao protocolo anterior

A matriz de 36 tentativas, a seleção original de nove fotos e as validações da V1 estão no [histórico do protocolo audiovisual V1](historico-protocolo-v1.md). Os registros continuam no banco, sem conversão para nove tentativas.

## Histórico de decisões

| Data | Decisão |
|---|---|
| 07/12/2026 | Implementados migração 0007, API e plano V2, formulário de nove tentativas, seletor administrativo por versão e CSV com referência ESTUDO_A_V2; preservada a V1 arquivada. |
| 07/12/2026 | Aprovada revisão para nove tentativas, apenas com fotos de alta ativação, mantendo três sons e alvos de 5, 10 e 15 s. Implementada como ESTUDO_AUDIOVISUAL_V2 nesta entrega. |
| 07/12/2026 | Aprovado arquivamento das sessões V1 para consulta, sem continuação; a entrada oferece a V2 com consentimento próprio. |
| 07/12/2026 | Definido ESTUDO_A_V2 como referência sem imagem. Mantida entrada livre; exigir estudo simples prévio fica registrado apenas como ideia futura. |
| 06/12/2026 | Fixados quatro visuais, três sons e alvos de 5, 10 e 15 s: 36 tentativas. Retirar 15 s foi apenas uma ideia. |
| 06/12/2026 | Selecionadas nove fotos OASIS; definido plano persistido, três blocos de 12 e restrição de três categorias ou alvos iguais consecutivos. |
| 06/12/2026 | Aprovados contador exclusivo e ciclo de 18 alocações; mantidos os questionários e descartado treino extra. |
| 06/12/2026 | Definidos audiovisual em destaque, outras experiências abaixo e desbloqueio do jogo pelo estudo simples. |
| 06/12/2026 | Implementados fluxo completo, painel e CSV; mantidos análise de completas e acompanhamento parcial no padrão anterior. |
| 06/12/2026 | Revisada a documentação contra o código, explicitando matriz por alvo e composição dos blocos; consolidados estado atual, validações e pendências. |
