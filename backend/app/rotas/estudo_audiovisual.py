import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session

from app.banco.conexao import obter_sessao
from app.esquemas.estudo import RespostaQuestionario, ResultadoEstudo, SessaoCriacao
from app.esquemas.estudo_audiovisual import SessaoAudiovisualResposta
from app.servicos.estudo_audiovisual_servico import EstudoAudiovisualServico, VERSAO
from app.servicos.estudo_servico import ErroEstudo

roteador = APIRouter(prefix="/participantes/{participante_id}/estudo-audiovisual", tags=["estudo-audiovisual"])
Banco = Annotated[Session, Depends(obter_sessao)]


def exigir_protocolo_atual(x_protocolo_audiovisual: Annotated[str | None, Header()] = None):
    if x_protocolo_audiovisual != VERSAO:
        raise HTTPException(409, "Esta versão foi arquivada. Atualize a página e leia as instruções do novo estudo.")


@roteador.get("", response_model=SessaoAudiovisualResposta | None)
def consultar(participante_id: uuid.UUID, banco: Banco):
    sessao = EstudoAudiovisualServico(banco).obter(participante_id)
    return EstudoAudiovisualServico.resposta(sessao) if sessao else None


@roteador.post("", response_model=SessaoAudiovisualResposta, dependencies=[Depends(exigir_protocolo_atual)])
def criar(participante_id: uuid.UUID, dados: SessaoCriacao, banco: Banco):
    try:
        return EstudoAudiovisualServico.resposta(EstudoAudiovisualServico(banco).criar(participante_id, dados))
    except ErroEstudo as erro:
        raise HTTPException(erro.status, erro.mensagem) from erro


@roteador.post("/tentativas/{tentativa_id}", response_model=SessaoAudiovisualResposta, dependencies=[Depends(exigir_protocolo_atual)])
def salvar(participante_id: uuid.UUID, tentativa_id: uuid.UUID, dados: ResultadoEstudo, banco: Banco):
    try:
        return EstudoAudiovisualServico.resposta(EstudoAudiovisualServico(banco).salvar(participante_id, tentativa_id, dados))
    except ErroEstudo as erro:
        raise HTTPException(erro.status, erro.mensagem) from erro


@roteador.post("/continuar", response_model=SessaoAudiovisualResposta, dependencies=[Depends(exigir_protocolo_atual)])
def continuar(participante_id: uuid.UUID, banco: Banco):
    try:
        return EstudoAudiovisualServico.resposta(EstudoAudiovisualServico(banco).continuar(participante_id))
    except ErroEstudo as erro:
        raise HTTPException(erro.status, erro.mensagem) from erro


@roteador.post("/questionario", response_model=SessaoAudiovisualResposta, dependencies=[Depends(exigir_protocolo_atual)])
def responder(participante_id: uuid.UUID, dados: RespostaQuestionario, banco: Banco):
    try:
        return EstudoAudiovisualServico.resposta(EstudoAudiovisualServico(banco).responder(participante_id, dados))
    except ErroEstudo as erro:
        raise HTTPException(erro.status, erro.mensagem) from erro
