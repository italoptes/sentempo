import { Link } from 'react-router-dom';
import { BarraSuperior } from '../componentes/BarraSuperior';

export function EstudoAudiovisual() {
  return <div className="min-h-screen bg-fundo pagina-entrar">
    <BarraSuperior contexto="Estudo audiovisual" acao="Voltar ao início" destino="/inicio" />
    <main id="conteudo-principal" tabIndex={-1} className="mx-auto max-w-3xl space-y-8 px-4 py-8 sm:px-6 lg:py-12">
      <section className="space-y-5 rounded-2xl border border-borda-controle bg-branco p-6 sm:p-8" aria-labelledby="titulo-audiovisual">
        <p className="text-sm font-semibold text-texto-secundario">Pesquisa de percepção temporal</p>
        <h1 id="titulo-audiovisual" className="text-2xl font-semibold sm:text-3xl">Estudo de percepção temporal audiovisual</h1>
        <p className="leading-relaxed text-texto-secundario">Nesta pesquisa, você estima durações em diferentes condições de sons e imagens. Em cada tentativa, conhecerá o tempo-alvo e tocará em Finalizar quando acreditar que ele passou.</p>
        <dl className="grid gap-4 rounded-xl bg-fundo p-5 sm:grid-cols-3">
          <div><dt className="text-sm text-texto-secundario">Tentativas</dt><dd className="mt-1 text-lg font-semibold">36</dd></div>
          <div><dt className="text-sm text-texto-secundario">Blocos</dt><dd className="mt-1 text-lg font-semibold">3, com pausas</dd></div>
          <div><dt className="text-sm text-texto-secundario">Tempos-alvo</dt><dd className="mt-1 text-lg font-semibold">5, 10 e 15 s</dd></div>
        </dl>
        <p className="leading-relaxed text-texto-secundario">Você receberá as instruções e fará um teste de áudio antes de começar. Fones de ouvido são recomendados.</p>
        <div id="disponibilidade-audiovisual" className="space-y-2 rounded-xl border border-destaque-claro bg-destaque-claro/30 p-5">
          <h2 className="font-semibold">Estudo em preparação</h2>
          <p className="text-sm leading-relaxed">A participação ainda não está disponível. Enquanto isso, você pode acessar o estudo simples na tela inicial.</p>
        </div>
        <button type="button" disabled aria-describedby="disponibilidade-audiovisual" className="inline-flex min-h-12 items-center justify-center rounded-xl bg-destaque-claro px-6 py-3 font-semibold text-principal disabled:cursor-not-allowed">Participar do estudo — em breve</button>
      </section>
      <Link to="/inicio" className="inline-flex min-h-12 items-center font-semibold underline underline-offset-4">Voltar às experiências</Link>
    </main>
  </div>;
}
