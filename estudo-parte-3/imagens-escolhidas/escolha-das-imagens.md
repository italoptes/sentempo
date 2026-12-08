# Imagens escolhidas para o Sentempo

**Revisão de 7 de dezembro de 2026:** a V2 usa apenas **I704 (Sailing 1), I662 (Research 1) e I476 (Lightning 3)**, do grupo de alta ativação selecionado para o Sentempo. As seis imagens de baixa e média ativação permanecem nesta pasta como histórico da V1, sem uso nas novas tentativas. A seleção original de nove imagens foi definida em 6 de dezembro de 2026. Os arquivos desta pasta são cópias dos originais, com nomes e conteúdo preservados.

## Por que usamos o OASIS

O **Open Affective Standardized Image Set (OASIS)** é um banco aberto de 900 fotografias de pessoas, animais, objetos e cenas, apresentado por Benedek Kurdi, Shayn Lozano e Mahzarin Banaji. Ele foi criado para oferecer estímulos visuais acompanhados de avaliações padronizadas para pesquisas sobre emoção e processos relacionados.

O trabalho original reuniu dados de 822 participantes em uma pesquisa online. As imagens foram avaliadas em escalas de 1 a 7 em duas dimensões:

- **Valência:** quanto a resposta à imagem é negativa ou positiva; aqui usamos também o termo *agradabilidade*.
- **Ativação emocional (*arousal*):** intensidade da resposta, de pouco ativadora a muito ativadora. Não é sinônimo de ansiedade nem de agradabilidade.

Escolhemos esse banco porque permite selecionar imagens a partir de avaliações documentadas, em vez de depender apenas da impressão da equipe. Os autores permitem seu uso em pesquisas online e presenciais. O OASIS, porém, **não é um estudo sobre percepção de tempo**: suas avaliações fundamentam a escolha dos estímulos, mas não demonstram que eles produzirão determinado efeito no Sentempo.

## Onde encontrar os materiais

- [Página oficial e acesso ao banco](https://www.benedekkurdi.com/oasis).
- [Artigo de referência — Kurdi, Lozano e Banaji (2017), *Behavior Research Methods*, 49, 457–470](https://doi.org/10.3758/s13428-016-0715-3).

O pacote completo pode ser obtido na página oficial. Nesta seleção, versionamos as nove imagens utilizadas; os materiais abaixo descrevem o conteúdo do pacote original:

| Material | O que contém |
|---|---|
| `Images/` | Fotografias originais; o nome do arquivo corresponde ao campo `Theme` da tabela. |
| `OASIS.csv` | Identificador, tema, categoria, origem e avaliações gerais de cada imagem. Para valência e ativação, informa média (`mean`), desvio-padrão (`SD`) e número de avaliações (`N`). É a fonte desta seleção. |
| `OASIS_bygender_CORRECTED_092617.csv` | Avaliações separadas por gênero, na versão corrigida. Não usamos esses recortes para formar os grupos. |
| `Aviso de correção` | Explica a troca de rótulos em seis colunas da versão antiga da tabela por gênero; a versão corrigida deve ser usada em consultas desse tipo. |
| `Kurdi_BRM_2017.pdf` e `OASIS_Inpress.pdf` | Artigo publicado e versão anterior à publicação, com método, análises e limitações do banco. |
| `Beauty ratings from Brielmann and Pelli (2019)/` | Avaliações adicionais de beleza e seu dicionário de dados. Beleza não é a variável usada nesta seleção. |

## Relação com o nosso estudo

Na versão atual, investigamos a presença de imagens na produção temporal, usando as fotos do grupo de alta ativação como estímulo escolhido. São **três sons × três alvos (5, 10 e 15 segundos) = nove tentativas**, todas com foto. A referência sem imagem é o estudo simples ESTUDO_A_V2. A [matriz e as regras atuais](../planejamento.md#protocolo-atual-nove-tentativas-com-imagens-de-alta-ativação) estão no planejamento. A V2 não compara níveis de ativação; as justificativas dos três grupos abaixo documentam a escolha original da V1 de 36 tentativas.

Uma imagem permanece estática durante cada tentativa com foto. Na V2, apenas o grupo de alta ativação participa das nove tentativas; suas três imagens aparecem três vezes cada, uma vez com cada som e uma vez com cada alvo. Isso não acrescenta repetições à matriz: cada combinação de som, categoria visual e alvo continua ocorrendo uma única vez. O plano é salvo previamente, com distribuição equilibrada; não há sorteio livre de fotos a cada tentativa.

Os nomes baixa, média e alta são **agrupamentos definidos para o Sentempo**, não classificações oficiais do OASIS. As imagens selecionadas têm médias de ativação separadas e médias de agradabilidade próximas:

| Grupo | Ativação média | Agradabilidade média |
|---|---:|---:|
| Baixa | 2,47 | 4,53 |
| Média | 3,62 | 4,67 |
| Alta | 4,54 | 4,56 |

Essa proximidade é descritiva, não uma comprovação de equivalência. A seleção está definida para o projeto, mas deve passar por um piloto: as notas do banco não garantem a mesma reação no nosso público. Conteúdo, cores, presença de pessoas e complexidade também variam entre fotos; os resultados não poderão ser atribuídos exclusivamente à ativação emocional.

## Imagens escolhidas e justificativas

Valores extraídos de `OASIS.csv`, arredondados para duas casas. As médias dos grupos foram calculadas com os valores completos. Os identificadores permitem localizar as linhas originais.

| Grupo | ID OASIS | Imagem | Ativação | Agradabilidade | Justificativa |
|---|---|---|---:|---:|---|
| Baixa (histórico V1) | I460 | [Lake 6 — cena à beira de lago](Lake%206.jpg) | 2,48 | 4,48 | Baixa ativação avaliada, com agradabilidade próxima à dos demais grupos. |
| Baixa (histórico V1) | I774 | [Snow 2 — neve](Snow%202.jpg) | 2,26 | 4,55 | Menor ativação do conjunto; acrescenta uma cena de conteúdo diferente ao grupo. |
| Baixa (histórico V1) | I803 | [Street 1 — rua](Street%201.jpg) | 2,66 | 4,55 | Mantém baixa ativação com uma cena urbana, evitando restringir o grupo à natureza. |
| Média (histórico V1) | I112 | [Camping 10 — barraca em ambiente gelado](Camping%2010.jpg) | 3,77 | 4,94 | Ativação intermediária e conteúdo distinto das outras duas imagens; é a mais agradável da seleção, diferença a observar no piloto. |
| Média (histórico V1) | I124 | [Car race 2 — corrida de carros](Car%20race%202.jpg) | 3,59 | 4,37 | Avaliação intermediária mesmo retratando ação; a escolha se apoia nas notas, não na associação intuitiva entre corrida e alta ativação. |
| Média (histórico V1) | I618 | [Performance 2 — evento com público](Performance%202.jpg) | 3,49 | 4,70 | Acrescenta uma cena coletiva com ativação intermediária e agradabilidade próxima às demais. |
| Alta (ativa V2) | I704 | [Sailing 1 — pessoas em veleiro](Sailing%201.jpg) | 4,46 | 4,59 | Ativação maior sem baixa agradabilidade; amplia o conteúdo do grupo além das descargas elétricas. |
| Alta (ativa V2) | I662 | [Research 1 — equipamento com descargas elétricas](Research%201.jpg) | 4,38 | 4,49 | Ativação acima das imagens intermediárias e agradabilidade próxima à média do conjunto. |
| Alta (ativa V2) | I476 | [Lightning 3 — raios](Lightning%203.jpg) | 4,79 | 4,59 | Maior ativação da seleção, mantendo agradabilidade semelhante à das outras imagens de alta ativação. |
