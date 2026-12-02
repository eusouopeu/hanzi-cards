// Repetição espaçada no navegador: agendador FSRS (ts-fsrs) e progresso em localStorage.
// O histórico fica só neste navegador; exportar e importar em JSON é a cópia de segurança.
import { DefaultScheduler, Rating } from 'ts-fsrs';
import type { Baralho, Cartao } from './baralhos';

export const CHAVE = 'xzw:srs:v1';
const VERSAO = 1;

export type Nota = 1 | 2 | 3 | 4; // Again, Hard, Good, Easy
export const NOTAS: { nota: Nota; rotulo: string; tecla: string }[] = [
  { nota: 1, rotulo: 'De novo', tecla: '1' },
  { nota: 2, rotulo: 'Difícil', tecla: '2' },
  { nota: 3, rotulo: 'Bom', tecla: '3' },
  { nota: 4, rotulo: 'Fácil', tecla: '4' },
];

type CartaoFsrs = Record<string, unknown> & { dueAt: Date | string; lastReviewAt: Date | string | null; scheduleStatus: string };

export interface Ajustes {
  novosPorDia: number;
}

export interface Progresso {
  versao: number;
  ajustes: Ajustes;
  /** id do cartão do site ("palavra:爱:0") -> estado FSRS. */
  cartoes: Record<string, CartaoFsrs>;
  /** Revisões feitas: cartão, nota, momento (ms). Guardadas para estatística e otimização futura. */
  revisoes: [string, Nota, number][];
}

const AJUSTES_PADRAO: Ajustes = { novosPorDia: 20 };

export function vazio(): Progresso {
  return { versao: VERSAO, ajustes: { ...AJUSTES_PADRAO }, cartoes: {}, revisoes: [] };
}

export function validar(dado: unknown): Progresso {
  const p = dado as Progresso;
  if (!p || p.versao !== VERSAO || typeof p.cartoes !== 'object' || !Array.isArray(p.revisoes)) {
    throw new Error('Arquivo de progresso inválido ou de outra versão.');
  }
  return { ...p, ajustes: { ...AJUSTES_PADRAO, ...p.ajustes } };
}

export function carregar(): Progresso {
  try {
    const bruto = localStorage.getItem(CHAVE);
    return bruto ? validar(JSON.parse(bruto)) : vazio();
  } catch {
    return vazio();
  }
}

export function salvar(p: Progresso) {
  localStorage.setItem(CHAVE, JSON.stringify(p));
}

function reviver(c: CartaoFsrs): CartaoFsrs {
  return { ...c, dueAt: new Date(c.dueAt), lastReviewAt: c.lastReviewAt ? new Date(c.lastReviewAt) : null };
}

let agendador: Awaited<ReturnType<typeof DefaultScheduler>> | null = null;
export async function preparar() {
  agendador ??= await DefaultScheduler({
    desiredRetention: 0.9,
    enableShortTerm: true,
    learningSteps: ['1m', '10m'],
    relearningSteps: ['10m'],
    enableFuzz: true,
    maximumInterval: 36_500,
  });
  return agendador;
}

/** Início do dia local, para contar os cartões novos de hoje. */
function inicioDoDia(agora: number): number {
  const d = new Date(agora);
  d.setHours(0, 0, 0, 0);
  return d.getTime();
}

const ADIANTAR_MS = 20 * 60 * 1000; // como no Anki: aprendizado vence até 20 min antes se não houver outra coisa

export interface Fila {
  revisao: Cartao[];
  aprendendo: Cartao[];
  novos: Cartao[];
}

/** Monta a fila de um baralho com os níveis escolhidos no seletor.
 *  Irmãos (义 e 音 do mesmo caractere) não entram como novos no mesmo dia. */
export function montarFila(b: Baralho, p: Progresso, niveis: Set<number>, agora = Date.now()): Fila {
  const hoje = inicioDoDia(agora);
  const notasHoje = new Set<string>();
  const ids = new Set(b.cartoes.map((c) => c.id));
  let novosHoje = 0;
  const primeira = new Map<string, number>();
  for (const [id, , t] of p.revisoes) {
    if (!primeira.has(id)) primeira.set(id, t);
    if (t >= hoje && ids.has(id)) notasHoje.add(id.slice(0, id.lastIndexOf(':')));
  }
  for (const [id, t] of primeira) if (t >= hoje && ids.has(id)) novosHoje++;

  const fila: Fila = { revisao: [], aprendendo: [], novos: [] };
  const vagas = Math.max(0, p.ajustes.novosPorDia - novosHoje);
  for (const c of b.cartoes) {
    const nivel = b.notas[c.nota].nivel;
    if (nivel !== null && !niveis.has(nivel)) continue;
    const estado = p.cartoes[c.id];
    if (!estado) {
      if (fila.novos.length < vagas && !notasHoje.has(c.nota)) {
        fila.novos.push(c);
        notasHoje.add(c.nota);
      }
      continue;
    }
    const due = new Date(estado.dueAt).getTime();
    if (estado.scheduleStatus === 'review') {
      if (due <= agora) fila.revisao.push(c);
    } else if (due <= agora + ADIANTAR_MS) {
      fila.aprendendo.push(c);
    }
  }
  const vence = (c: Cartao) => new Date(p.cartoes[c.id].dueAt).getTime();
  fila.revisao.sort((a, z) => vence(a) - vence(z));
  fila.aprendendo.sort((a, z) => vence(a) - vence(z));
  return fila;
}

/** Próximo cartão: aprendizado vencido, depois revisão e novo intercalados, depois aprendizado adiantado. */
export function proximo(f: Fila, p: Progresso, agora = Date.now()): Cartao | null {
  const vence = (c: Cartao) => new Date(p.cartoes[c.id].dueAt).getTime();
  const venceu = f.aprendendo.find((c) => vence(c) <= agora);
  if (venceu) return venceu;
  if (f.revisao.length && (!f.novos.length || f.revisao.length >= f.novos.length)) return f.revisao[0];
  if (f.novos.length) return f.novos[0];
  if (f.revisao.length) return f.revisao[0];
  return f.aprendendo[0] ?? null;
}

function intervalo(ms: number): string {
  const min = Math.round(ms / 60000);
  if (min < 60) return `${Math.max(1, min)} min`;
  const h = Math.round(min / 60);
  if (h < 24) return `${h} h`;
  const d = Math.round(h / 24);
  if (d < 31) return `${d} d`;
  const m = d / 30.4;
  if (m < 12) return `${m.toLocaleString('pt-BR', { maximumFractionDigits: 1 })} meses`;
  return `${(d / 365).toLocaleString('pt-BR', { maximumFractionDigits: 1 })} anos`;
}

/** Intervalo que cada botão daria, para mostrar acima dele. */
export async function previsao(id: string, p: Progresso, agora = new Date()): Promise<Record<Nota, string>> {
  const s = await preparar();
  const card = p.cartoes[id] ? reviver(p.cartoes[id]) : s.newCard({ now: agora });
  const out = {} as Record<Nota, string>;
  for (const r of s.preview({ card: card as never, now: agora })) {
    out[r.grade as Nota] = intervalo(new Date(r.card.dueAt).getTime() - agora.getTime());
  }
  return out;
}

export async function responder(c: Cartao, nota: Nota, p: Progresso, fila: Fila, agora = new Date()) {
  const s = await preparar();
  const antes = p.cartoes[c.id] ? reviver(p.cartoes[c.id]) : s.newCard({ now: agora });
  const grade = [Rating.Again, Rating.Hard, Rating.Good, Rating.Easy][nota - 1];
  const r = s.review({ card: antes as never, grade, now: agora });
  p.cartoes[c.id] = JSON.parse(JSON.stringify(r.card));
  p.revisoes.push([c.id, nota, agora.getTime()]);
  salvar(p);

  for (const lista of [fila.revisao, fila.aprendendo, fila.novos]) {
    const i = lista.findIndex((x) => x.id === c.id);
    if (i >= 0) lista.splice(i, 1);
  }
  const due = new Date(r.card.dueAt).getTime();
  if (r.card.scheduleStatus !== 'review' && due - agora.getTime() < 3600 * 1000) {
    fila.aprendendo.push(c);
    fila.aprendendo.sort((a, z) => new Date(p.cartoes[a.id].dueAt).getTime() - new Date(p.cartoes[z.id].dueAt).getTime());
  }
}

/** Contagens para o painel: quantos vencidos e novos disponíveis hoje. */
export function contar(b: Baralho, p: Progresso, niveis: Set<number>) {
  const f = montarFila(b, p, niveis);
  const doNivel = b.cartoes.filter((c) => { const n = b.notas[c.nota].nivel; return n === null || niveis.has(n); });
  const vistos = doNivel.filter((c) => p.cartoes[c.id]).length;
  return { revisao: f.revisao.length + f.aprendendo.length, novos: f.novos.length, vistos, total: doNivel.length };
}
