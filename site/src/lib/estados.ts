// Estados de carregamento e erro das páginas que buscam JSON depois de abrir (padrão único, "Estados").
// Erro nunca é beco sem saída: diz o que houve e oferece tentar de novo.

/** Troca o conteúdo de `el` por uma mensagem de erro com o botão "Tentar de novo" (recarrega a página ou chama `tentar`). */
export function mostrarErro(el: HTMLElement, mensagem: string, tentar: () => void = () => location.reload()) {
  const caixa = document.createElement('div');
  caixa.className = 'estado-erro';
  caixa.setAttribute('role', 'alert');
  const p = document.createElement('p');
  p.textContent = mensagem;
  const b = document.createElement('button');
  b.type = 'button';
  b.className = 'botao';
  b.textContent = 'Tentar de novo';
  b.addEventListener('click', tentar);
  caixa.append(p, b);
  el.replaceChildren(caixa);
}

/** Mensagem de erro padrão para falha ao baixar dados. */
export const ERRO_CONEXAO = 'Não deu para carregar os dados. Confira a conexão e tente de novo.';
