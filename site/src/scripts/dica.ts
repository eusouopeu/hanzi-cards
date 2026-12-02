// Dica das marcas dos gráficos (data-dica): segue o ponteiro e aparece também no foco pelo teclado.
// A página precisa de <div id="dica" role="tooltip"></div>.
const dica = document.getElementById('dica');
if (dica) {
  const mostrar = (el: HTMLElement, x: number, y: number) => {
    dica.textContent = el.dataset.dica ?? '';
    dica.classList.add('on');
    const w = dica.offsetWidth, h = dica.offsetHeight;
    dica.style.left = `${Math.min(Math.max(8, x - w / 2), innerWidth - w - 8)}px`;
    dica.style.top = `${y - h - 12 < 8 ? y + 16 : y - h - 12}px`;
  };
  const esconder = () => dica.classList.remove('on');
  const alvo = (e: Event) => (e.target as HTMLElement).closest<HTMLElement>('[data-dica]');
  document.addEventListener('pointerover', (e) => { const el = alvo(e); if (el) mostrar(el, e.clientX, e.clientY); else esconder(); });
  document.addEventListener('pointermove', (e) => { const el = alvo(e); if (el) mostrar(el, e.clientX, e.clientY); });
  document.addEventListener('focusin', (e) => {
    const el = alvo(e);
    if (!el) return esconder();
    const r = el.getBoundingClientRect();
    mostrar(el, r.left + r.width / 2, r.top);
  });
  document.addEventListener('focusout', esconder);
  addEventListener('scroll', esconder, { passive: true });
}
