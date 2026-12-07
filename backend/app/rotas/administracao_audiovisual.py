from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.banco.conexao import obter_sessao
from app.nucleo.dependencias import exigir_administrador
from app.servicos.relatorio_audiovisual_servico import RelatorioAudiovisualServico

roteador = APIRouter(
    prefix="/administracao/estudo-audiovisual", tags=["administração audiovisual"],
    dependencies=[Depends(exigir_administrador)],
)
Banco = Annotated[Session, Depends(obter_sessao)]
Versao = Literal["ESTUDO_AUDIOVISUAL_V2", "ESTUDO_AUDIOVISUAL_V1"]


@roteador.get("")
def consultar_painel(
    banco: Banco,
    pagina: Annotated[int, Query(ge=1)] = 1,
    tamanho: Annotated[int, Query(ge=1, le=100)] = 10,
    versao: Versao = "ESTUDO_AUDIOVISUAL_V2",
) -> dict:
    return RelatorioAudiovisualServico(banco, versao).painel(pagina, tamanho)


@roteador.get("/exportacao.csv")
def exportar_csv(banco: Banco, versao: Versao = "ESTUDO_AUDIOVISUAL_V2") -> Response:
    return Response(
        content=RelatorioAudiovisualServico(banco, versao).gerar_csv().encode("utf-8"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="sentempo-{versao.lower().replace("_", "-")}.csv"'},
    )
