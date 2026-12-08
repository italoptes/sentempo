# Frontend — Sentempo

Interface em React, TypeScript, Vite e Tailwind CSS. O áudio usa Tone.js.

## Executar e verificar

Na pasta `frontend`, com Node.js 22 e a API local em execução:

```bash
npm ci
npm run dev
```

O Vite usa a porta 5173. O arquivo `.env.development` aponta a API para
`http://localhost:8000/api`; `VITE_URL_API` permite configurar outro endereço.
No build de produção, sem essa variável, as chamadas usam `/api`.

```bash
npm test
npm run lint
npm run build
```

## Fluxos da interface

| Rota | Função |
|---|---|
| `/` | Entrada e identificação do participante. |
| `/inicio` | Audiovisual em destaque; estudo simples e modo livre em “Outras experiências”. |
| `/estudo-audiovisual` | Consentimento próprio da V2, áudio, 9 tentativas com foto, questionários, pausas, retomada e resultados. Entrada livre, sem exigir o estudo simples. |
| `/estudo-a` | Estudo simples de 9 tentativas, independente do audiovisual. |
| `/modo-livre` | Jogo liberado após concluir o estudo simples e seus questionários. |
| `/administracao` | Acesso autenticado às abas Pesquisa, Modo livre e Estudo audiovisual, com exportações separadas. No audiovisual, o seletor distingue V2 atual (9) e V1 arquivada (36), sem continuação das antigas. |

As fotos selecionadas são mantidas em `public/images/estudo-audiovisual/`,
nomeadas pelo ID OASIS. A imagem é preparada antes da medição, sem ser mostrada
antecipadamente. Falha de imagem ou áudio e saída da tela interrompem a tentativa.
O salvamento exige confirmação online; não há fila de coleta offline.

As regras científicas e a matriz das tentativas estão no
[planejamento audiovisual](../estudo-parte-3/planejamento.md). As imagens e suas
justificativas estão na [documentação da seleção](../estudo-parte-3/imagens-escolhidas/escolha-das-imagens.md).
O protocolo simples permanece em [docs/estudo-a.md](../docs/estudo-a.md).
