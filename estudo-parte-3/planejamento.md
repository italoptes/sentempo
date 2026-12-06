# Sentempo — planejamento do estudo, parte 3

**Última atualização: 6 de dezembro de 2026. Status: gerador do plano e apresentação na interface implementados; persistência e coleta da parte 3 ainda não ativadas.**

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

O gerador implementado distribui as imagens de cada categoria de forma circular entre os três sons e os três alvos. Assim, cada foto aparece uma vez com cada som e uma vez com cada alvo. Há três rotações possíveis dessa distribuição; a camada de sessões ainda deverá alocar e persistir a rotação e a ordem sonora entre participantes.

Uma única imagem permanece visível durante toda a tentativa, do início efetivo ao clique em Finalizar. Ela não muda nem avança conforme o tempo. Na condição sem imagem, a mesma região mantém o fundo padrão. Tamanho, posição e botão Finalizar devem permanecer consistentes.

## Como será a participação

1. **Preparação:** explicação neutra, consentimento, identificação do dispositivo, uso declarado de fones e teste de áudio com volume confortável. Orientar a estimar sem contar segundos ou bipes, sem revelar resultados esperados.
2. **Execução:** três blocos sonoros de 12 tentativas. Cada bloco contém as quatro condições visuais nos três alvos. A ordem dos blocos será contrabalanceada entre participantes. Dentro de cada bloco, o sorteio **não permite três tentativas consecutivas com a mesma categoria visual ou com o mesmo tempo-alvo**. A regra inclui a categoria sem imagem e é aplicada separadamente em cada bloco, pois há pausa entre blocos.
3. **Pausas e perguntas:** oferecer descanso entre blocos. O estudo atual já possui questionários de confiança, agradabilidade, ansiedade e estratégia; sua adaptação a esta versão ainda precisa ser fechada. Não acrescentar automaticamente perguntas a cada imagem.
4. **Encerramento:** disponibilizar os resultados numéricos apenas ao final da sessão, evitando ajustes das próximas respostas a partir dos erros anteriores.

A tela ativa não mostra cronômetro, contagem regressiva, barra de progresso temporal ou rótulos como “imagem calma” e “imagem estimulante”. Silêncio não reproduz áudio; os dois ritmos mantêm o mesmo bip, duração e volume, mudando apenas o intervalo: 1.000 ou 500 ms.

## Medição, resultados e preservação dos dados

A preparação e o carregamento das imagens ficam fora da medição. O cliente mede o intervalo com `performance.now()`; o servidor valida o resultado e calcula as métricas. A coordenação entre exibição, áudio e início da medição deve ser verificada no piloto técnico.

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

Nesta etapa, o cartão audiovisual abre `/estudo-audiovisual`, uma apresentação com aviso de preparação e botão de participação desabilitado. Após a integração da coleta, a entrada deverá permitir participar ou continuar conforme a sessão real do participante. O estudo simples permanece em `/estudo-a`.

O plano e a exportação devem identificar versão, participante pseudonimizado, condição sonora, condição visual, ID OASIS, alvo, bloco, ordem e resultado. Troca de aba, saída ou falha relevante cancela a tentativa sem salvar resultado parcial; a retomada preserva a posição planejada. O código da nova versão e os detalhes de persistência ainda serão definidos na implementação.

## O que falta antes da coleta oficial

- Fechar a alocação das ordens sonoras e rotações de imagens entre participantes e persistir o plano gerado. A restrição de ordem interna já foi escolhida e implementada.
- Confirmar com o professor o protocolo e a análise, incluindo público, amostra e critérios de inclusão e exclusão.
- Definir instruções, eventual familiarização e adaptação dos questionários, preservando a opção de não responder.
- Implementar plano, apresentação visual, retomada, administração e exportação da nova versão.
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

## Histórico de decisões

| Data | Decisão |
|---|---|
| 06/12/2026 | Consolidado o planejamento discutido: imagens estáticas OASIS, três níveis de ativação e controle sem imagem, cruzados com três condições sonoras. |
| 06/12/2026 | Corrigido o registro anterior: a retirada dos 15 s foi apenas uma ideia, não uma decisão. Mantidos 5, 10 e 15 s, com 36 tentativas em três blocos de 12 e três apresentações de cada imagem por participante. |
| 06/12/2026 | Documentada a seleção das nove imagens; detalhes preservados em `imagens-escolhidas/escolha-das-imagens.md`. Definida a manutenção deste documento a cada alteração de planejamento. |
| 06/12/2026 | Criadas a issue #5 e a branch local. Escolhida pelo usuário a restrição de não apresentar três categorias visuais ou três tempos-alvo iguais consecutivos dentro do bloco. Implementados e testados o catálogo e o gerador, ainda sem integração com a coleta. |
| 06/12/2026 | Aprovados o nome “Estudo de percepção temporal audiovisual”, seu destaque na tela inicial e a seção “Outras experiências” com o estudo simples e o modo livre. Mantido o desbloqueio do jogo pela conclusão do estudo simples. Implementada a apresentação, com participação ainda indisponível. |
