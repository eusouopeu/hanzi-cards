// Dica (tooltip) global, montada em Base.astro com <div id="dica" role="tooltip">.
// - Marcas dos gráficos (data-dica): seguem o ponteiro e aparecem também no foco pelo teclado.
// - Botões e links só de ícone com title: o title vira dica (data-dica-icone), ao passar o mouse, no foco
//   e ao manter pressionado no celular (padrão único: ícone sem rótulo tem nome visível).
const dica = document.getElementById('dica');
if (dica) {
  const soIcone = (el: Element) => !el.textContent?.trim();
  for (const el of document.querySelectorAll<HTMLElement>('button[title], a[title]')) {
    if (!soIcone(el)) continue;
    el.dataset.dica = el.title;
    el.dataset.dicaIcone = '';
    el.removeAttribute('title');
  }
  const mostrar = (el: HTMLElement, x: number, y: number) => {
    dica.textContent = el.dataset.dica ?? '';
    dica.classList.add('on');
    const w = dica.offsetWidth, h = dica.offsetHeight;
    dica.style.left = `${Math.min(Math.max(8, x - w / 2), innerWidth - w - 8)}px`;
    dica.style.top = `${y - h - 12 < 8 ? y + 16 : y - h - 12}px`;
  };
  const noTopo = (el: HTMLElement) => { const r = el.getBoundingClientRect(); mostrar(el, r.left + r.width / 2, r.top); };
  const esconder = () => dica.classList.remove('on');
  const alvo = (e: Event) => (e.target as HTMLElement).closest<HTMLElement>('[data-dica]');
  document.addEventListener('pointerover', (e) => {
    const el = alvo(e);
    if (!el) return esconder();
    if (e.pointerType === 'touch' && 'dicaIcone' in el.dataset) return;
    if ('dicaIcone' in el.dataset) noTopo(el); else mostrar(el, e.clientX, e.clientY);
  });
  document.addEventListener('pointermove', (e) => {
    const el = alvo(e);
    if (el && !('dicaIcone' in el.dataset)) mostrar(el, e.clientX, e.clientY);
  });
  // Manter pressionado (toque): mostra a dica do botão-ícone por um instante.
  let espera = 0, some = 0;
  document.addEventListener('pointerdown', (e) => {
    const el = alvo(e);
    if (e.pointerType !== 'touch' || !el || !('dicaIcone' in el.dataset)) return;
    clearTimeout(espera);
    espera = window.setTimeout(() => { noTopo(el); clearTimeout(some); some = window.setTimeout(esconder, 1500); }, 450);
  });
  for (const t of ['pointerup', 'pointercancel']) document.addEventListener(t, () => clearTimeout(espera));
  document.addEventListener('focusin', (e) => {
    const el = alvo(e);
    if (!el || !(e.target as HTMLElement).matches(':focus-visible')) return esconder();
    noTopo(el);
  });
  document.addEventListener('focusout', esconder);
  addEventListener('scroll', esconder, { passive: true });
}
