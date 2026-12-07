# Sentempo — planejamento do estudo, parte 3

**Atualizado em 7 de dezembro de 2026.** A revisão para nove tentativas está aprovada e planejada abaixo, mas **ainda não foi implementada**. O código continua no protocolo de 36 tentativas, implementado na branch `codex/5-estudo-parte-3` e acompanhado na [issue #5](https://github.com/italoptes/sentempo/issues/5). Revisão da equipe e piloto ainda pendentes; os testes técnicos não iniciaram a coleta oficial.

Este é o documento de referência do estudo audiovisual. **Toda mudança de planejamento deve atualizar as seções afetadas e o histórico na mesma entrega.** Após o início da coleta, alterações de protocolo precisam de identificação por versão, sem modificar retrospectivamente sessões realizadas.

## Revisão aprovada: nove tentativas com imagens de alta ativação

Após o feedback do professor, a terceira etapa deixa de comparar níveis de ativação e retira a condição sem imagem. Todas as tentativas terão uma foto do grupo de alta ativação selecionado para o Sentempo. Os alvos de **5, 10 e 15 segundos permanecem**.

| Som do bloco | Alvo de 5 s | Alvo de 10 s | Alvo de 15 s | Total |
|---|---|---|---|---:|
| Silêncio | 1 tentativa com foto | 1 tentativa com foto | 1 tentativa com foto | 3 |
| Bip lento — 60 BPM | 1 tentativa com foto | 1 tentativa com foto | 1 tentativa com foto | 3 |
| Bip rápido — 120 BPM | 1 tentativa com foto | 1 tentativa com foto | 1 tentativa com foto | 3 |
| **Total** | **3** | **3** | **3** | **9** |

São **três blocos de três tentativas**, organizados pelo som. Em silêncio há imagem sem bip; nos demais blocos, imagem e bip juntos. Não haverá uma rodada adicional sem imagem.

### Fotos, ordem e questionários

- Permanecem ativas as fotos **I704 (Sailing 1), I662 (Research 1) e I476 (Lightning 3)**. As outras seis ficam documentadas como seleção histórica da primeira versão.
- Cada foto aparece três vezes: uma vez por som e uma vez por alvo. Permanecem as seis ordens sonoras e três rotações das imagens, com contador próprio da nova versão e ciclo de 18 alocações.
- Os três alvos são sorteados dentro de cada bloco, sem repetição. A restrição de três categorias visuais iguais seguidas deixa de se aplicar: agora todas são de alta ativação.
- Mantêm-se preparação, teste de áudio, ausência de treino, confiança após cada tentativa, agradabilidade e ansiedade após cada bloco, pausas e questionário final. Todas as perguntas continuam permitindo não responder.

### Acesso e referência sem imagem

**A entrada continua livre:** concluir o estudo simples não será requisito para iniciar o audiovisual. A referência sem imagem será o **ESTUDO_A_V2**, que usa os mesmos três sons e alvos; o protocolo histórico com pulsos aleatórios não será usado como equivalente.

Quando uma pessoa tiver concluído as duas etapas, será possível relacionar seus resultados por participante, som e alvo. O painel deve informar quantas pessoas têm essa referência e quantas não têm. Resultados sem referência continuam acessíveis, mas não entram como pares nessa comparação. As duas etapas não serão fundidas em uma mesma média.

**Ideia registrada para uma revisão futura, não adotada agora:** exigir a conclusão do estudo simples antes do audiovisual facilitaria obter medidas das duas etapas para cada pessoa. Essa exigência também fixaria a ordem das experiências e precisaria ser considerada no planejamento. Comparar coletas em momentos diferentes não isola, por si só, o efeito da imagem; aprendizagem, ordem e contexto precisam ser considerados na análise. Alta ativação nas notas OASIS é um critério de seleção, não garantia de influência no tempo produzido.

### Plano de alterações no sistema

| Área | Alteração necessária |
|---|---|
| Banco | Criar migração posterior à `0006`, preservando as sessões de 36 tentativas. Adaptar a restrição atual de 12 posições por bloco para suportar os planos de 12 e de 3, conforme a versão. Identificar a nova coleta como `ESTUDO_AUDIOVISUAL_V2`, exigir imagem de alta ativação no novo plano e iniciar seu contador independente. |
| Sessões e API | Criar e retomar apenas a nova versão na entrada. Identificar a versão/sessão nas operações para que uma página antiga não crie ou altere a coleta nova com consentimento desatualizado. Arquivar a V1 para consulta, bloqueando sua continuação sem apagar resultados, perguntas ou planos. Sessões antigas incompletas não serão marcadas como concluídas. |
| Gerador | Produzir nove posições, três por bloco, apenas com as três fotos ativas. Manter equilíbrio entre imagens, sons e alvos; adequar sorteio e limites de bloco. |
| Formulário e execução | Atualizar apresentação, consentimento, instruções, totais e progresso. Solicitar consentimento próprio da V2, aplicar perguntas e pausas nas posições 3, 6 e 9 e manter a medição e a recuperação de falhas. A explicação ao participante permanece neutra, sem sugerir a reação esperada às fotos. |
| Administração | Manter a aba audiovisual, distinguindo V2 atual e V1 arquivada. Exibir nove combinações na nova versão, preservar consulta histórica e acompanhamento de parciais e manter médias principais restritas às completas. Identificar participantes com e sem referência concluída no ESTUDO_A_V2. Os painéis antigos permanecem preservados. |
| CSV | Separar a exportação por versão, com identificação clara no arquivo. Preservar IDs, condições, fotos, resultados e questionários históricos; permitir relacionar a nova coleta ao controle pelo UUID do participante, sem nomes ou códigos de acesso. |
| Documentação | Atualizar matriz, fotos ativas, apresentação dos modos, execução e instruções administrativas. Conservar a especificação anterior como histórico, sem apresentar testes antigos como validação da V2. |

**Ordem de implementação:** banco e configuração por versão → gerador e API → fluxo do participante → administração e CSV → validação e documentação final.

A validação deve cobrir nove tentativas com fotos equilibradas, blocos de três, ciclo de 18 alocações, retomada e questionários, proteção contra páginas antigas, preservação das sessões V1 completas e parciais, separação das estatísticas e exportações e acesso livre com ou sem controle correspondente. Também serão repetidos os testes de regressão dos modos anteriores e o fluxo completo no navegador. Nenhuma migração será aplicada à base real apenas para planejar essa revisão.

## Histórico técnico: versão de 36 tentativas

**As seções abaixo descrevem exclusivamente a V1 já implementada.** Servem como referência para os registros antigos e não substituem o planejamento da V2 acima. As validações registradas ao final também pertencem à V1.

## Pergunta e tarefa

Investigamos se a presença e o nível de ativação emocional das imagens alteram o tempo produzido pelo participante e se essa diferença depende do som.

A pessoa conhece o tempo-alvo, inicia a tentativa e toca em **Finalizar** quando acredita que esse tempo passou. É uma tarefa de **produção temporal**. O estudo não pressupõe que determinada imagem fará a pessoa finalizar mais cedo ou mais tarde.

## Como as 36 tentativas são formadas

Para **cada tempo-alvo — 5, 10 e 15 segundos —**, a pessoa faz estas 12 combinações:

| Condição visual | Silêncio | Bip lento — 60 BPM | Bip rápido — 120 BPM |
|---|---|---|---|
| Sem imagem | 1 tentativa | 1 tentativa | 1 tentativa |
| Imagem de baixa ativação | 1 tentativa | 1 tentativa | 1 tentativa |
| Imagem de média ativação | 1 tentativa | 1 tentativa | 1 tentativa |
| Imagem de alta ativação | 1 tentativa | 1 tentativa | 1 tentativa |

**4 condições visuais × 3 sonoras = 12 combinações por tempo-alvo.**

**12 combinações × 3 tempos = 36 tentativas por participante.**

Por exemplo, para o alvo de **10 segundos**, há uma tentativa de silêncio sem foto, uma de silêncio com foto de baixa ativação e assim por diante, até completar as 12 células. Essa mesma matriz vale para 5 e 15 segundos. A tabela representa a distribuição, **não a ordem de execução**.

Assim, testamos imagem sozinha (**silêncio + foto**), som sozinho (**bip + sem foto**), som e imagem juntos (**bip + foto**) e a referência sem os dois estímulos (**silêncio + sem foto**). Não existe uma etapa separada só de imagens.

### Organização em blocos

A apresentação é organizada **pelo som**, em três blocos:

| Bloco sonoro | Alvo de 5 s | Alvo de 10 s | Alvo de 15 s | Total |
|---|---|---|---|---:|
| Silêncio | 4 condições visuais | 4 condições visuais | 4 condições visuais | 12 tentativas |
| Bip lento | 4 condições visuais | 4 condições visuais | 4 condições visuais | 12 tentativas |
| Bip rápido | 4 condições visuais | 4 condições visuais | 4 condições visuais | 12 tentativas |
| **Total** | **12 tentativas** | **12 tentativas** | **12 tentativas** | **36 tentativas** |

- A ordem dos três blocos varia entre participantes.
- Dentro de cada bloco, as 12 tentativas são sorteadas, misturando alvos e condições visuais.
- O sorteio impede três categorias visuais iguais seguidas ou três tempos-alvo iguais seguidos. A regra inclui a condição sem imagem e vale dentro de cada bloco.
- Há uma tentativa por combinação de som, condição visual e alvo, sem repetições adicionais.

Os **15 segundos permanecem**; sua retirada foi apenas uma ideia. A soma dos tempos-alvo é de seis minutos, mas isso **não estima a duração da sessão**: preparação, respostas, pausas e diferenças nas estimativas também consomem tempo. A duração será medida no piloto.

## Fotos e distribuição entre participantes

Usamos nove fotografias estáticas do **OASIS**, três por nível de ativação. Banco, avaliações, arquivos, justificativas e tabela da seleção estão em [escolha das imagens](imagens-escolhidas/escolha-das-imagens.md). Os grupos baixa, média e alta são definidos para o Sentempo a partir das notas do banco; não são classificações oficiais prontas.

Cada categoria com foto aparece em **nove tentativas**. Suas três imagens aparecem **três vezes cada**: uma vez com cada som e uma vez com cada alvo. Repetir a fotografia não acrescenta tentativas à matriz. O gerador distribui as fotos de forma circular, com três rotações possíveis, em vez de sortear livremente uma imagem a cada tentativa.

O contador exclusivo de `ESTUDO_AUDIOVISUAL_V1` distribui as alocações:

| Novas sessões | Distribuição |
|---|---|
| 1 a 6 | Seis ordens sonoras, primeira rotação das imagens |
| 7 a 12 | Seis ordens sonoras, segunda rotação |
| 13 a 18 | Seis ordens sonoras, terceira rotação |
| A partir da 19ª | O ciclo de 18 se repete |

O contador só avança ao criar uma nova sessão audiovisual. Consultar e retomar não consomem alocação; falha na transação desfaz também o incremento. Ordem e fotos das 36 posições são salvas uma única vez.

As fotos servidas em `frontend/public/images/estudo-audiovisual/` são cópias sem edição dos arquivos selecionados, nomeadas pelo ID OASIS. Não usamos vídeos, fotos pulsantes ou animações como estímulos.

## O que o participante faz

1. **Preparação:** lê uma explicação neutra, consente, informa dispositivo e uso de fones, ajusta o volume e confirma ter ouvido o teste de áudio. Fones são recomendados. Não há tentativa extra de treino. A orientação é estimar sem contar segundos ou bipes.
2. **Tentativa:** vê o alvo antes de iniciar. A imagem é carregada e decodificada sem prévia; após preparar os recursos, há uma espera de um segundo. Na medição, aparece uma única foto estática ou o fundo padrão, até o clique em Finalizar.
3. **Perguntas:** confiança de 1 a 7 após cada tentativa; agradabilidade e ansiedade de 1 a 7 após cada bloco; estratégia e comentário opcional ao final. Todas permitem não responder. Recusa é ausência de resposta com marco de preenchimento, nunca zero.
4. **Pausas:** entre blocos, descansa o quanto quiser e escolhe Continuar. Não há avanço automático.
5. **Encerramento:** os resultados numéricos aparecem somente após o questionário final, inclusive se pulado.

A tela ativa não mostra alvo, progresso, relógio, contagem regressiva ou categoria emocional da foto. A área visual tem proporção 5:4 e largura de até 500 px, preserva a foto inteira e permanece reservada quando não há imagem. O botão Finalizar mantém a posição. Silêncio não reproduz áudio; os dois ritmos usam o mesmo bip e volume, com intervalos de 1.000 ou 500 ms.

## Medição, interrupção e resultados

Com a tela ativa montada, áudio e referência de `performance.now()` começam no próximo quadro de renderização. Preparação e carregamento não entram no resultado. Essa coordenação do navegador não é calibração física da latência entre tela e som; o piloto deve verificar os dispositivos utilizados.

O servidor valida a duração e calcula:

| Medida | Cálculo |
|---|---|
| Erro assinado em ms | resultado − alvo |
| Erro absoluto em ms | abs(resultado − alvo) |
| Erro relativo assinado (%) | 100 × (resultado − alvo) / alvo |
| Erro absoluto relativo (%) | 100 × abs(resultado − alvo) / alvo |

Erro negativo indica finalização antes do alvo; positivo, depois. A proposta usa erro relativo assinado como medida principal e absoluto relativo como secundária. O método inferencial e o tamanho da amostra ainda precisam ser definidos; várias respostas da mesma pessoa não são participantes independentes.

Troca de aba, saída ou falha relevante de áudio ou imagem interrompe a medição sem enviar resultado parcial. A retomada preserva a posição e as perguntas pendentes. Se a confirmação de salvamento se perder, a interface consulta o servidor antes de permitir recomeçar; um resultado confirmado não é reenviado. O servidor também rejeita duplicidade, posição de outra sessão ou avanço antes das perguntas e da pausa.

## Separação dos modos e administração

O audiovisual fica em destaque na tela inicial. Abaixo, em **Outras experiências**, permanecem o estudo simples e o modo livre. Os estudos têm sessões, progresso, consentimento e contadores próprios. Os dados anteriores são preservados; concluir o audiovisual não desbloqueia o jogo, que continua exigindo a conclusão do [estudo simples](../docs/estudo-a.md) e seus questionários.

Na administração, a aba **Estudo audiovisual** mantém o padrão existente:

- **Análise principal:** apenas sessões com 36 tentativas e questionário final encerrado.
- **Acompanhamento:** todas as tentativas confirmadas, inclusive de sessões parciais, em tabela separada e identificada.
- **Sessões:** plano, resultados parciais, IDs OASIS, contexto, respostas e perguntas pendentes. Sem novas ações de exclusão ou reinício.

As médias cruzam som, visual e alvo, com contagens de observações e participantes. O filtro sonoro afeta as tabelas; a paginação afeta apenas a lista de sessões. Média ausente é mostrada como “—”, não zero. Os relatórios anteriores permanecem separados.

O CSV exclusivo exporta uma linha por tentativa confirmada, identificando a versão e se a sessão está concluída ou em andamento. Inclui UUID do participante, sessão, sequência, rotação, bloco, ordem, condições, imagem, alvo, resultados, contexto e questionários; **não inclui nome nem código de acesso**.

Formato: UTF-8 com BOM, separador `;`, ponto decimal, três casas em ms e seis nos erros percentuais. Campos vazios e marcos de resposta distinguem pendência de recusa. Respostas dos blocos se repetem nas linhas correspondentes e não devem ser contadas como respostas independentes por tentativa. Comentários recebem proteção contra fórmulas na exportação, sem mudar o texto armazenado.

## Implementação e acesso técnico

O [gerador](../backend/app/servicos/plano_estudo_visual.py), o [serviço de sessões](../backend/app/servicos/estudo_audiovisual_servico.py), a [interface](../frontend/src/paginas/EstudoAudiovisual.tsx) e o [relatório administrativo](../backend/app/servicos/relatorio_audiovisual_servico.py) implementam as regras acima.

A migração `0006_estudo_audiovisual` cria tabelas próprias e o contador. Não converte dados antigos e recusa downgrade se houver sessões audiovisuais. Fora do Compose, executar `alembic upgrade head` antes da API; o Compose já executa as migrações na inicialização. Ver [execução do frontend](../frontend/README.md) e [produção](../PRODUCAO.md).

A interface usa `/estudo-audiovisual`. A API do participante tem prefixo `/api/participantes/{participante_id}/estudo-audiovisual`:

| Operação | Comportamento |
|---|---|
| `GET` | Consulta a sessão ou retorna `null` se não existe. |
| `POST` | Cria ou retoma após consentimento, áudio testado, dispositivo, fones e volume. |
| `POST /tentativas/{tentativa_id}` | Recebe `resultado_ms`; calcula e salva as métricas. |
| `POST /questionario` | Registra resposta ou recusa nas etapas TENTATIVA, BLOCO e FINAL. |
| `POST /continuar` | Libera o próximo bloco após perguntas e pausa. |

Rotas administrativas, ambas protegidas por autenticação:

- `GET /api/administracao/estudo-audiovisual?pagina=1&tamanho=10`.
- `GET /api/administracao/estudo-audiovisual/exportacao.csv`.

## Validação e pendências

**Validação técnica registrada:** 68 testes do frontend, lint e build aprovados; suíte do backend aprovada em SQLite e 89 testes em PostgreSQL isolado. No Chrome foram conferidos as 36 tentativas, interrupção, retomada, posição do botão, abas administrativas, parciais, paginação e CSV em desktop e celular. Fotos e cópias foram comparadas. Foram usados perfis fictícios e bancos descartáveis, não a base real nem um piloto científico.

Antes da coleta oficial, falta:

- Revisão do fluxo e do CSV pela equipe.
- Alinhamento com o professor sobre protocolo, consentimento, público, amostra e análise.
- Piloto separado dos dados oficiais para avaliar clareza, duração, cansaço, funcionamento e percepção das imagens.

As notas OASIS não garantem a mesma reação no nosso público. Agradabilidade próxima não comprova equivalência, e conteúdo, cor e complexidade também variam. Diferenças não podem ser atribuídas exclusivamente à ativação; confiança, agradabilidade e ansiedade são autorrelatos da tarefa ou do bloco, não medidas diretas da ativação de cada foto. Uma tentativa por combinação e três fotos por categoria limitam a avaliação de consistência e a generalização.

## Histórico de decisões

| Data | Decisão |
|---|---|
| 07/12/2026 | Aprovada revisão para nove tentativas, apenas com fotos de alta ativação, mantendo três sons e alvos de 5, 10 e 15 s. Implementação pendente. |
| 07/12/2026 | Aprovado arquivamento das sessões V1 para consulta, sem continuação; a entrada oferecerá a V2 com consentimento próprio. |
| 07/12/2026 | Definido ESTUDO_A_V2 como referência sem imagem. Mantida entrada livre; exigir estudo simples prévio fica registrado apenas como ideia futura. |
| 06/12/2026 | Fixados quatro visuais, três sons e alvos de 5, 10 e 15 s: 36 tentativas. Retirar 15 s foi apenas uma ideia. |
| 06/12/2026 | Selecionadas nove fotos OASIS; definido plano persistido, três blocos de 12 e restrição de três categorias ou alvos iguais consecutivos. |
| 06/12/2026 | Aprovados contador exclusivo e ciclo de 18 alocações; mantidos os questionários e descartado treino extra. |
| 06/12/2026 | Definidos audiovisual em destaque, outras experiências abaixo e desbloqueio do jogo pelo estudo simples. |
| 06/12/2026 | Implementados fluxo completo, painel e CSV; mantidos análise de completas e acompanhamento parcial no padrão anterior. |
| 06/12/2026 | Revisada a documentação contra o código, explicitando matriz por alvo e composição dos blocos; consolidados estado atual, validações e pendências. |
