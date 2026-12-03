// Monta a frente e o verso de um cartão com o mesmo layout dos modelos do Anki
// (flashcards/scripts/03_pacote.py). Os campos vêm do TSV do próprio repositório.
import type { Cartao, Nota } from './baralhos';

const BASE = import.meta.env.BASE_URL.replace(/\/$/, '');
export const MIDIA = `${BASE}/midia`;

/** Troca [sound:x.mp3] por botão de áudio e aponta <img src> para a pasta de mídia. */
export function midia(html: string): string {
  return html
    .replace(/\[sound:([^\]]+)\]/g, (_, arq) =>
      `<button type="button" class="som" data-src="${MIDIA}/${arq}" aria-label="Ouvir">▶</button>`)
    .replace(/<img src="([^"]+)"/g, (_, arq) =>
      `<img src="${MIDIA}/${arq}" alt="" loading="lazy" onerror="this.remove()"`);
}

const CLOZE = /\{\{c(\d+)::(.*?)(?:::([^}]*))?\}\}/g;

/** Esconde as lacunas; com `casa`, só a lacuna cN (as outras aparecem como texto, como no Anki). */
function cloze(texto: string, revelar: boolean, casa?: number): string {
  return texto.replace(CLOZE, (_, n, resp, dica) =>
    casa !== undefined && Number(n) !== casa ? resp
      : `<span class="cloze">${revelar ? resp : `[${dica ?? '...'}]`}</span>`);
}

function se(valor: string | undefined, html: string): string {
  return valor ? html : '';
}

function traducao(c: Record<string, string>): string {
  const marca = c.Imagem ? ' tem-imagem' : '';
  return `<div class="traducao${marca}">${c.Traducao}</div>` +
    `<details class="dica${marca}"><summary>Tradução</summary>${c.Traducao}</details>`;
}

function revisar(c: Record<string, string>): string {
  return se(c.Revisar, `<div class="revisar">${c.Revisar}</div>`);
}

export function frente(nota: Nota, _cartao: Cartao): string {
  const c = nota.campos;
  switch (nota.tipo) {
    case 'radical': return `<div class="hanzi">${c.Radical}</div>`;
    case 'gramatica': return `<div class="frase">${cloze(c.Texto, false)}</div>`;
    case 'fonetico': return `<div class="hanzi">${c.Fonetico}</div><div class="pergunta">Que som este componente sugere?</div>`;
    case 'grade': return `<table class="grade">${cloze(c.Texto, false, _cartao.ord + 1)}</table>` +
      '<div class="pergunta">Que caractere fecha a casa?</div>';
    default: return `<div class="hanzi">${c.Hanzi}</div>`;
  }
}

export function verso(nota: Nota, cartao: Cartao): string {
  const c = nota.campos;
  let html = '';
  switch (nota.tipo) {
    case 'palavra':
      html = `<div class="img">${c.Imagem}</div><div class="pinyin">${c.Pinyin}</div>${traducao(c)}` +
        `<div class="audio">${c.Audio}</div>` +
        se(c.Exemplo, `<div class="bloco"><div class="ex-hz">${c.Exemplo}</div>` +
          `<div class="ex-py">${c.ExemploPinyin}</div><div>${c.ExemploTraducao}</div></div>`) +
        `<div class="bloco">${c.Caracteres}<div class="meta">${c.Classe} · tons ${c.Tons}` +
        se(c.Tradicional, ` · tradicional ${c.Tradicional}`) + se(c.NivelHSK3, ` · HSK 3.0 nível ${c.NivelHSK3}`) +
        ` · frequência em palavras nº ${c.Frequencia}</div></div>`;
      break;
    case 'caractere': {
      const topo = `<div class="img">${c.Imagem}</div><div class="pinyin">${c.Pinyin}</div>${traducao(c)}` +
        `<div class="audio">${c.Audio}</div>`;
      html = cartao.ord === 0
        ? topo + `<div class="bloco"><b>Radical:</b> ${c.Radical}` +
          se(c.Semantico, `<br><b>Componente de sentido:</b> ${c.Semantico}`) + `<br><b>Tipo:</b> ${c.Tipo}` +
          `<br><b>Composição:</b> ${c.Decomposicao} · ${c.Tracos} traços</div>` +
          `<div class="bloco"><b>Palavras:</b> ${c.Palavras}<div class="meta">frequência em palavras nº ${c.Frequencia}</div></div>`
        : topo + `<div class="bloco"><b>Componente fonético:</b> ${c.Fonetico || `nenhum (${c.Tipo})`}` +
          `<br><b>Radical:</b> ${c.Radical}</div><div class="bloco"><b>Palavras:</b> ${c.Palavras}</div>`;
      break;
    }
    case 'radical':
      html = `<div class="img">${c.Imagem}</div><div class="pinyin">${c.Nome}${se(c.Pinyin, ` · ${c.Pinyin}`)}</div>` +
        traducao(c) + `<div class="audio">${c.Audio}</div>` +
        `<div class="bloco"><b>Exemplos:</b> ${c.Exemplos}<div class="meta">${c.Caracteres} caracteres no HSK 1-6</div></div>`;
      break;
    case 'fonetico':
      html = `<div class="pinyin">${c.Pinyin}</div><div class="traducao">${c.Traducao}</div>` +
        `<div class="audio">${c.Audio}</div>` +
        `<div class="bloco"><b>${c.Classe}:</b> ${c.Explicacao}<div class="meta">${c.Taxas}</div></div>` +
        `<div class="bloco"><div class="familia">${c.Familia}</div><div class="meta">${c.Caracteres} caracteres no HSK 1-6 · ` +
        'verde: mesma sílaba; roxo: mesma rima; vermelho: rima diferente</div></div>';
      return midia(`<div class="hanzi">${c.Fonetico}</div><hr>` + html + revisar(c));
    case 'grade':
      return midia(`<table class="grade">${cloze(c.Texto, true, cartao.ord + 1)}</table><hr>` +
        `<div class="bloco"><b>Fonético ${c.Fonetico}</b> ${c.Pinyin} · ${c.Classe}` +
        `<div class="familia">${c.Familia}</div></div>` + revisar(c));
    case 'gramatica':
      return midia(`<div class="frase">${cloze(c.Texto, true)}</div><hr>` +
        `<div class="frase-py">${c.Pinyin}</div><div class="traducao">${c.Traducao}</div>` +
        `<div class="audio">${c.Audio}</div>` +
        `<div class="bloco"><b>Estrutura:</b> ${c.Estrutura}<br>${c.Explicacao}</div>` +
        se(c.Exemplo, `<div class="bloco"><div class="ex-hz">${c.Exemplo}</div>` +
          `<div class="ex-py">${c.ExemploPinyin}</div><div>${c.ExemploTraducao}</div></div>`) +
        `<div class="meta">${c.Funcao}</div>` + revisar(c));
  }
  return midia(frente(nota, cartao) + '<hr>' + html + revisar(c));
}

/** Texto usado na busca: campos principais, sem marcação. */
export function textoBusca(nota: Nota): string {
  const c = nota.campos;
  return [c.Hanzi, c.Radical, c.Fonetico, c.Texto, c.Pinyin, c.Traducao, c.Nome, c.Chave, ...nota.tags]
    .filter(Boolean).join(' ').replace(/<[^>]+>|\[sound:[^\]]+\]/g, ' ').toLowerCase()
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '');
}

/** Normaliza a consulta do mesmo jeito: "nǐ hǎo" e "ni hao" acham o mesmo cartão. */
export function normalizar(q: string): string {
  return q.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim();
}
