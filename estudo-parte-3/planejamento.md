# Sentempo — planejamento do estudo, parte 3

**Última atualização: 6 de dezembro de 2026. Status: fluxo do participante, administração e exportação audiovisual implementados. Aguardando revisão e piloto; coleta oficial não iniciada.**

Trabalho acompanhado na [issue #5](https://github.com/italoptes/sentempo/issues/5), na branch local `codex/5-estudo-parte-3`.

Este é o documento de referência da terceira parte do estudo. **Toda alteração no planejamento deve atualizar as seções afetadas e o histórico ao final**, na mesma entrega da mudança. Decisões pendentes não devem ser tratadas como regras aprovadas. Depois do início da coleta, mudanças de protocolo precisam ser identificadas por versão, sem modificar retrospectivamente as sessões já realizadas.

## O que queremos investigar

A proposta parte da sugestão do professor de acrescentar imagens às condições de silêncio, bip lento e bip rápido. A pergunta é: **a presença e o nível de ativação emocional das imagens alteram o tempo produzido pelo participante? Essa diferença depende da condição sonora?**

A tarefa permanece a do Sentempo: a pessoa conhece um tempo-alvo, inicia a tentativa e toca em **Finalizar** quando acredita que esse tempo passou. É uma tarefa de produção temporal. O estudo compara respostas; não pressupõe que uma categoria fará o tempo parecer maior ou menor.

## Desenho escolhido

Cada participante realiza todas as combinações de quatro condições visuais, três sonoras e três tempos-alvo. São **36 tentativas, uma por combinação**, sem repetições adicionais.

| Condição visual | Silêncio | Bip lento — 60 BPM | Bip rápido — 120 BPM | Total |
|---|---|---|---|---:|
| Sem imagem | 5, 10 e 15 s | 5, 10 e 15 s | 5, 10 e 15 s | 9 |
| Baixa ativação | 5, 10 e 15 s | 5, 10 e 15 s | 5, 10 e 15 s | 9 |
| Média ativação | 5, 10 e 15 s | 5, 10 e 15 s | 5, 10 e 15 s | 9 |
| Alta ativação | 5, 10 e 15 s | 5, 10 e 15 s | 5, 10 e 15 s | 9 |
| **Total** | **12** | **12** | **12** | **36** |

Mantemos os alvos de **5, 10 e 15 segundos**. A retirada dos 15 segundos foi apenas uma ideia e não faz parte do planejamento atual. A soma dos tempos-alvo é de seis minutos; a sessão completa inclui preparação, respostas e pausas e terá sua duração medida no piloto.

Não usaremos vídeos, animações, imagens pulsantes ou categorias de agradável versus desagradável como fatores adicionais. Baixa, média e alta se referem à **ativação emocional**, não à velocidade de uma animação.

## Imagens e distribuição

Selecionamos nove fotografias estáticas do **OASIS**, três por nível de ativação. A seleção busca separar as médias de ativação mantendo a agradabilidade próxima entre os grupos. Os nomes dos grupos são definidos para o Sentempo, não classificações oficiais do banco.

As imagens, suas notas, justificativas, fontes e limitações estão em [imagens-escolhidas/escolha-das-imagens.md](imagens-escolhidas/escolha-das-imagens.md). Esse documento concentra a documentação dos estímulos para evitar duplicar a tabela aqui.

Cada categoria visual aparece em nove tentativas; cada uma de suas três imagens aparece **três vezes por participante**. A distribuição será equilibrada entre sons e alvos ao longo dos participantes. Não faremos sorteio livre de fotos a cada tentativa: o plano completo deve ser gerado e salvo antes da execução, permitindo retomada sem trocar estímulos ou ordem.

O gerador distribui as imagens de cada categoria de forma circular entre os três sons e os três alvos. Assim, cada foto aparece uma vez com cada som e uma vez com cada alvo. Há três rotações possíveis dessa distribuição, salvas com a ordem sonora na criação da sessão.

A versão `ESTUDO_AUDIOVISUAL_V1` tem um **contador exclusivo de novas sessões**, independente do estudo simples. Os primeiros seis participantes recebem as seis ordens sonoras com a primeira rotação de imagens; os seis seguintes, com a segunda; os próximos seis, com a terceira. O ciclo de 18 então se repete. Retomar ou consultar não consome outra alocação. O incremento e a gravação das 36 posições ocorrem na mesma transação: se a criação falhar, o incremento também é desfeito.

Uma única imagem permanece visível durante toda a tentativa, do início efetivo ao clique em Finalizar. Ela não muda nem avança conforme o tempo. Na condição sem imagem, a mesma região mantém o fundo padrão. Tamanho, posição e botão Finalizar devem permanecer consistentes.

As nove fotos são disponibilizadas também em `frontend/public/images/estudo-audiovisual/`, identificadas pelo ID OASIS e copiadas sem edição dos arquivos escolhidos. Antes de iniciar cada medição, a imagem é carregada e decodificada. Durante a tentativa, ocupa uma área de proporção 5:4, com até 500 px de largura, preservando o conteúdo inteiro. Essa área permanece reservada na condição sem imagem. Não há prévia das fotos nas instruções ou durante a preparação.

## Como será a participação

1. **Preparação:** explicação neutra, consentimento, identificação do dispositivo, uso declarado de fones e teste de áudio com volume confortável. Orientar a estimar sem contar segundos ou bipes, sem revelar resultados esperados. Conforme decisão do usuário, não haverá tentativa extra de treino.
2. **Execução:** três blocos sonoros de 12 tentativas. Cada bloco contém as quatro condições visuais nos três alvos. A ordem dos blocos será contrabalanceada entre participantes. Dentro de cada bloco, o sorteio **não permite três tentativas consecutivas com a mesma categoria visual ou com o mesmo tempo-alvo**. A regra inclui a categoria sem imagem e é aplicada separadamente em cada bloco, pois há pausa entre blocos.
3. **Pausas e perguntas:** oferecer descanso entre blocos. Mantidos os questionários atuais: confiança (1–7) após cada tentativa; agradabilidade e ansiedade (1–7) após cada bloco; estratégia e comentário opcional ao final. Todas as perguntas permitem não responder. A recusa é registrada como ausência de resposta com marco de preenchimento, nunca como zero. Não há perguntas adicionais por imagem.
4. **Encerramento:** disponibilizar os resultados numéricos apenas ao final da sessão, evitando ajustes das próximas respostas a partir dos erros anteriores.

A tela ativa não mostra cronômetro, contagem regressiva, barra de progresso temporal ou rótulos como “imagem calma” e “imagem estimulante”. Silêncio não reproduz áudio; os dois ritmos mantêm o mesmo bip, duração e volume, mudando apenas o intervalo: 1.000 ou 500 ms.

## Medição, resultados e preservação dos dados

A preparação e o carregamento das imagens ficam fora da medição. Após preparar os recursos, há uma espera de um segundo, sem contagem regressiva. Com a tela ativa montada, o início do áudio e a referência de `performance.now()` são acionados no próximo quadro de renderização. Isso coordena a execução no navegador, mas não constitui calibração física da latência entre som e tela. O piloto deve verificar o comportamento nos dispositivos de coleta. O servidor valida a duração enviada e calcula as métricas.

| Medida | Cálculo | Uso |
|---|---|---|
| Erro assinado | resultado − alvo | Indica se a pessoa finalizou antes ou depois do alvo. |
| Erro relativo assinado (%) | 100 × (resultado − alvo) / alvo | Compara a direção do erro entre alvos de durações diferentes. |
| Erro absoluto relativo (%) | 100 × abs(resultado − alvo) / alvo | Compara a distância até o alvo, sem considerar a direção. |

A proposta de análise usa o erro relativo assinado como medida principal e o absoluto relativo como secundária. Compararemos presença de imagem, níveis de ativação e sua relação com o som e o alvo. As respostas de uma mesma pessoa não serão tratadas como participantes independentes. O método estatístico e o tamanho da amostra ainda precisam ser definidos.

Esta coleta terá **uma nova versão de protocolo**, separada do [Estudo A atual](../docs/estudo-a.md). Não converteremos sessões antigas nem usaremos os resultados antigos como único controle sem imagem: cada participante da nova versão fará suas próprias condições com e sem imagem.

## Entrada e identificação das experiências

A tela inicial destaca, isoladamente, o **Estudo de percepção temporal audiovisual**. O cartão informa 36 tentativas, três blocos e pausas, sem antecipar as categorias emocionais das imagens. Abaixo de uma divisória, a seção **Outras experiências** reúne o **Estudo de percepção temporal simples** (Estudo A atual) e o **Modo livre**.

Os estudos terão progresso e conclusão independentes. O modo livre continua sendo desbloqueado pela conclusão do estudo simples e de seus questionários, conforme a regra atual; a parte 3 não substitui essa exigência.

O cartão audiovisual abre `/estudo-audiovisual` e permite participar, continuar ou consultar a participação concluída conforme a sessão real. Uma visita à página não cria sessão: a criação exige consentimento, declaração sobre fones e confirmação de que o teste de áudio foi ouvido em volume confortável. O estudo simples permanece em `/estudo-a`.

O plano persistido identifica versão, participante, condição sonora, condição visual, ID OASIS, alvo, bloco e ordem. A exportação usa participante pseudonimizado e inclui os resultados confirmados. Troca de aba, saída ou falha relevante de imagem ou áudio cancela a medição sem enviar resultado parcial; a retomada preserva a posição planejada. A nova versão é identificada por `ESTUDO_AUDIOVISUAL_V1`.

Se a confirmação de salvamento for perdida, a interface consulta o servidor antes de permitir recomeçar. Uma tentativa já confirmada não é reenviada. Questionários e pausas pendentes reaparecem na retomada. Após o questionário final, a interface exibe uma tabela das 36 estimativas com condição sonora, condição visual, alvo e erros relativos, sem anunciar desbloqueio do modo livre.

A API usa tabelas próprias para sessões, tentativas e respostas dos blocos. O servidor só aceita o resultado da próxima posição, após as perguntas pendentes e a liberação do bloco. Salvar novamente ou enviar uma posição de outra sessão é rejeitado. Duração e métricas são reveladas apenas após o questionário final, inclusive quando pulado. Confiança, agradabilidade e ansiedade são autorrelatos sobre a tarefa ou o bloco; não medem diretamente a ativação provocada por cada foto.

## Administração e base de análise

A nova aba **Estudo audiovisual** foi adicionada ao painel autenticado, mantendo as abas Pesquisa e Modo livre e seus relatórios. Ela segue o padrão atual: **análise principal apenas de sessões completas** e **acompanhamento de todas as tentativas confirmadas**, incluindo parciais, em tabela separada e identificada. A escolha final foi manter esse comportamento existente, sem criar um critério novo para o audiovisual.

As tabelas cruzam som, condição visual e alvo nas 36 combinações, com quantidade de observações, participantes e médias dos erros assinados e absolutos, em ms e percentuais. O filtro de som afeta as tabelas; a paginação afeta apenas a lista de sessões, não as médias. Combinações sem dados têm média ausente, não zero. Ao abrir uma sessão, é possível consultar os resultados parciais, IDs das imagens, configuração, respostas e perguntas pendentes. Não foram adicionadas ações de exclusão ou reinício da pesquisa.

Rotas exclusivas, com autenticação administrativa:

- `GET /api/administracao/estudo-audiovisual?pagina=1&tamanho=10`: resumo, análise, acompanhamento e sessões paginadas da versão atual.
- `GET /api/administracao/estudo-audiovisual/exportacao.csv`: uma linha por tentativa confirmada, incluindo sessões em andamento e identificando seu estado.

O CSV usa UTF-8 com BOM, separador `;`, ponto decimal, três casas em ms e seis nos erros percentuais. Inclui UUID do participante, versão, sessão, sequência, rotação, bloco, ordem, som, condição visual, ID OASIS, alvo, resultados, contexto e questionários. Não inclui nome ou código de acesso. Campos vazios representam ausência: os marcos de resposta distinguem pergunta pendente de recusa. Agradabilidade e ansiedade são respostas do bloco, repetidas nas linhas correspondentes; não devem ser contadas como respostas independentes por tentativa. Comentários são protegidos contra interpretação como fórmula na exportação, sem alterar o texto armazenado.

## O que falta antes da coleta oficial

- Confirmar com o professor o protocolo e a análise, incluindo público, amostra e critérios de inclusão e exclusão.
- Revisar com o professor as instruções implementadas e o consentimento; os questionários existentes foram mantidos e não haverá treino adicional.
- Validar o fluxo completo e o CSV com a equipe antes do piloto.
- Fazer um piloto para verificar duração, cansaço, funcionamento técnico e percepção das imagens pelo público. Identificar seus dados separadamente da coleta oficial.

A seleção das imagens está definida, mas não comprova que elas produzirão os mesmos estados emocionais em todas as pessoas. Conteúdo, cor e complexidade também variam; diferenças entre grupos não demonstrarão, sozinhas, um efeito exclusivo da ativação. Com uma tentativa por combinação e apenas três imagens por categoria, a avaliação da consistência individual e a generalização para outras imagens também são limitadas.

## Implementação — primeira rodada

- [Gerador e catálogo](../backend/app/servicos/plano_estudo_visual.py): nove IDs OASIS, suas categorias e nomes de arquivo; geração das 36 posições com imagem definida e validação de categoria, alvo, som e bloco.
- [Testes](../backend/testes/teste_plano_estudo_visual.py): matriz completa, distribuição das imagens, seis ordens sonoras, três rotações, restrições de sequência em 200 sorteios, existência dos arquivos e rejeição de parâmetros inválidos.
- Verificação executada: `cd backend` e `python3 -m unittest testes.teste_plano_estudo_visual -v` — sete testes aprovados. A suíte existente com pytest não foi executada nesta rodada; pytest não está instalado no Python disponível.

O gerador recebe a ordem sonora e a rotação explicitamente; ainda não cria sessões, grava resultados ou apresenta imagens ao participante. A integração deve salvar seu retorno uma única vez e recuperar esse mesmo plano nas retomadas. Nenhuma migração nem alteração do fluxo do Estudo A foi aplicada nesta rodada.

## Implementação — segunda rodada

Reorganizada a tela inicial com o audiovisual em destaque e as outras duas experiências abaixo da divisória. Criada a página de apresentação audiovisual, acessível a participantes identificados. Atualizados o nome do estudo simples e os textos que explicam o desbloqueio do modo livre. A coleta audiovisual permanece indisponível até a integração com o banco e a API.

Verificação desta rodada: 45 testes do frontend aprovados, lint e build concluídos. Navegação e apresentação conferidas em Chrome, com dados fictícios, nas larguras de 1.440 e 390 pixels, sem rolagem horizontal.

## Implementação — terceira rodada

Criadas persistência e API próprias do audiovisual, com o contador aprovado e as 36 posições salvas uma única vez. Implementados resultados, questionários, pausas e encerramento. O estudo simples e o desbloqueio do modo livre continuam independentes. A tela audiovisual ainda apresenta o aviso de preparação.

Prefixo: `/api/participantes/{participante_id}/estudo-audiovisual`.

| Operação | Comportamento |
|---|---|
| `GET` | Consulta a sessão e seu estado, ou retorna `null` se ainda não existe. |
| `POST` | Cria ou retoma após consentimento, áudio testado, dispositivo, uso de fones e volume; não permite escolher a alocação pelo cliente. |
| `POST /tentativas/{tentativa_id}` | Recebe somente `resultado_ms`; o servidor calcula e armazena os erros em ms e os percentuais assinado e absoluto. |
| `POST /questionario` | Registra respostas ou recusa nas etapas TENTATIVA, BLOCO e FINAL. |
| `POST /continuar` | Libera o bloco seguinte após o questionário e a pausa escolhida pelo participante. |

A migração `0006_estudo_audiovisual` adiciona três tabelas e inicializa o contador da nova versão. Não converte dados anteriores. Seu downgrade é recusado se houver sessões audiovisuais, para impedir perda da coleta. A migração foi verificada em PostgreSQL descartável, não aplicada ao banco real.

Verificação: suíte completa do backend aprovada em SQLite e PostgreSQL isolados. Inclui ciclo de 18 alocações, retomada, fluxo das 36 tentativas, recusas, métricas, concorrência, restrições do banco e migração preservando sessões anteriores. Os testes de concorrência e migração exigem PostgreSQL e são pulados na execução SQLite.

## Implementação — quarta rodada

Integrados consentimento, teste de áudio, tentativas com e sem foto, questionários, pausas, retomada e resultados ao frontend. O cartão inicial acompanha o progresso audiovisual sem usar a conclusão do estudo simples. Falhas na preparação ou exibição da foto impedem salvar a tentativa; clique duplo em Finalizar não duplica o envio. Recursos de imagem e áudio são liberados ao interromper ou sair.

Verificação: 64 testes do frontend aprovados, além de lint e build. O carregamento e a decodificação das imagens, interrupções e recuperação de confirmação são cobertos por testes próprios. Uma participação completa de 36 tentativas foi conferida no Chrome com API real e PostgreSQL descartável, incluindo interrupção, recarga da página, perguntas, pausas e encerramento. Nas larguras de 1.440 e 390 px, o botão Finalizar manteve a posição com e sem imagem. As cópias das nove fotos foram verificadas contra os originais selecionados. Essa conferência com perfil fictício não é piloto científico nem altera a base da pesquisa.

## Implementação — quinta rodada

Adicionada a aba administrativa audiovisual, com estatísticas, acompanhamento parcial, detalhes de sessões, paginação e exportação CSV. Os componentes e serviços antigos foram preservados; o painel principal recebeu apenas a nova aba e o encaminhamento de sua exportação. Nenhuma alteração de estrutura do banco foi necessária nesta rodada.

Verificação: 68 testes do frontend aprovados, lint e build concluídos; suíte completa do backend aprovada em SQLite e 89 testes aprovados em PostgreSQL descartável. Os testes verificam que dados audiovisuais não alteram os relatórios e CSV antigos e que resultados parciais continuam ocultos na API pública do participante. A conferência no Chrome, em desktop e celular, usou 12 sessões fictícias para validar detalhes completos e parciais, filtro, paginação, navegação entre as três abas e download real do CSV autenticado.

## Histórico de decisões

| Data | Decisão |
|---|---|
| 06/12/2026 | Consolidado o planejamento discutido: imagens estáticas OASIS, três níveis de ativação e controle sem imagem, cruzados com três condições sonoras. |
| 06/12/2026 | Corrigido o registro anterior: a retirada dos 15 s foi apenas uma ideia, não uma decisão. Mantidos 5, 10 e 15 s, com 36 tentativas em três blocos de 12 e três apresentações de cada imagem por participante. |
| 06/12/2026 | Documentada a seleção das nove imagens; detalhes preservados em `imagens-escolhidas/escolha-das-imagens.md`. Definida a manutenção deste documento a cada alteração de planejamento. |
| 06/12/2026 | Criadas a issue #5 e a branch local. Escolhida pelo usuário a restrição de não apresentar três categorias visuais ou três tempos-alvo iguais consecutivos dentro do bloco. Implementados e testados o catálogo e o gerador, ainda sem integração com a coleta. |
| 06/12/2026 | Aprovados o nome “Estudo de percepção temporal audiovisual”, seu destaque na tela inicial e a seção “Outras experiências” com o estudo simples e o modo livre. Mantido o desbloqueio do jogo pela conclusão do estudo simples. Implementada a apresentação, com participação ainda indisponível. |
| 06/12/2026 | Aprovados o contador exclusivo do audiovisual e o ciclo de 18 alocações. Mantidos os questionários atuais após revisão. Implementados persistência, API, resultados e etapas da sessão, com migração aditiva e testes em SQLite e PostgreSQL. |
| 06/12/2026 | Aprovada a participação sem tentativa extra de treino. Integrado o fluxo audiovisual completo do participante, com preparação das fotos antes da medição, recuperação de interrupções e resultados somente no encerramento. |
| 06/12/2026 | Implementado o painel audiovisual em nova aba, seguindo a orientação final de manter o padrão existente: análise de completas, acompanhamento incluindo parciais, detalhes e CSV próprio. Preservados os painéis anteriores. |
