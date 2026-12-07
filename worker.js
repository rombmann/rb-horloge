// Signature RB-26 — Romain Bachmann
// Assemble à la volée une montre animée (balancier + trotteuse) qui démarre
// à la seconde exacte où le mail est ouvert, puis tourne DUREE minutes (heure suisse).

// Version figée des images (empêche Cloudflare de servir d'anciennes copies)
const DEPOT = "https://raw.githubusercontent.com/rombmann/rb-horloge/f8d4b42e22ba13343d3653fb7059ac52f866edf8/live";
const DUREE = 2; // minutes d'animation après l'ouverture

const pad = (n) => String(n).padStart(2, "0");
const CACHE = { cf: { cacheTtl: 604800, cacheEverything: true } };

async function bin(chemin) {
  const r = await fetch(DEPOT + chemin, CACHE);
  if (!r.ok) throw new Error("introuvable : " + chemin);
  return new Uint8Array(await r.arrayBuffer());
}
const json = (chemin) => fetch(DEPOT + chemin, CACHE).then((r) => r.json());

function heureSuisse() {
  const p = Object.fromEntries(
    new Intl.DateTimeFormat("fr-CH", {
      timeZone: "Europe/Zurich", hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23",
    }).formatToParts(new Date()).map((x) => [x.type, x.value])
  );
  return { h: parseInt(p.hour, 10) % 24, m: parseInt(p.minute, 10), s: parseInt(p.second, 10) };
}

// copie d'un bloc d'image GIF avec une autre durée d'affichage (en centièmes de seconde)
function avecDelai(bloc, cs) {
  const c = bloc.slice();
  c[4] = cs & 255;
  c[5] = cs >> 8;
  return c;
}

function coller(morceaux) {
  morceaux.push(new Uint8Array([0x3b]));
  const out = new Uint8Array(morceaux.reduce((a, b) => a + b.length, 0));
  let o = 0;
  for (const b of morceaux) { out.set(b, o); o += b.length; }
  return out;
}

function minutes(h, m) {
  const l = [];
  for (let k = 0; k <= DUREE; k++) {
    const t = h * 60 + m + k;
    l.push([Math.floor(t / 60) % 24, t % 60]);
  }
  return l;
}

async function montre() {
  const { h, m, s } = heureSuisse();
  const [tete, mv, mvIdx, sec, secIdx] = await Promise.all([
    bin("/m_head.bin"), bin("/m_mv.bin"), json("/m_mv.json"), bin("/m_sec.bin"), json("/m_sec.json"),
  ]);
  const P = mvIdx.P, D = mvIdx.delay;
  const conflits = new Set(mvIdx.conflits);
  const liste = minutes(h, m).map(([H, M]) => pad(H % 12) + pad(M));
  const bases = await Promise.all(liste.map((n) => bin(`/m/${n}.bin`)));
  const transitions = await Promise.all(liste.map((n) => (conflits.has(n) ? bin(`/b/${n}.bin`) : null)));

  const C = (sec_, p) => { const [o, l] = mvIdx.offs[sec_ * P + p]; return mv.subarray(o, o + l); };
  const A = secIdx.map(([o, l]) => avecDelai(sec.subarray(o, o + l), D - 2));

  const morceaux = [tete];
  liste.forEach((nom, k) => {
    morceaux.push(bases[k]);
    let B = null;
    if (transitions[k]) {
      B = []; let o = 0;
      for (const l of mvIdx.b[nom]) { B.push(transitions[k].subarray(o, o + l)); o += l; }
    }
    const debut = k === 0 ? s : 0;
    const fin = k === DUREE ? s : 59;
    for (let i = debut; i <= fin; i++) {
      const derniere = k === DUREE && i === fin;
      for (let p = 0; p < (derniere ? 1 : P); p++) {
        if (B) { morceaux.push(B[p]); morceaux.push(A[i]); }
        else morceaux.push(C(i, p));
      }
    }
  });
  return coller(morceaux);
}

async function chiffres() {
  const { h, m, s } = heureSuisse();
  const [tete, sec, secIdx] = await Promise.all([bin("/d_head.bin"), bin("/d_sec.bin"), json("/d_sec.json")]);
  const liste = minutes(h, m);
  const bases = await Promise.all(liste.map(([H, M]) => bin(`/d/${pad(H)}${pad(M)}.bin`)));
  const morceaux = [tete];
  liste.forEach((_, k) => {
    morceaux.push(bases[k]);
    const debut = k === 0 ? s : 0;
    const fin = k === DUREE ? s : 59;
    for (let i = debut; i <= fin; i++) { const [o, l] = secIdx[i]; morceaux.push(sec.subarray(o, o + l)); }
  });
  return coller(morceaux);
}

export default {
  async fetch(request) {
    const url = new URL(request.url);
    let corps;
    try {
      if (url.pathname.startsWith("/m")) corps = await montre();
      else if (url.pathname.startsWith("/d")) corps = await chiffres();
      else return new Response("Signature RB-26 – Romain Bachmann", { headers: { "Content-Type": "text/plain; charset=utf-8" } });
    } catch (e) {
      return new Response(String(e), { status: 502 });
    }
    return new Response(corps, {
      headers: {
        "Content-Type": "image/gif",
        "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
        Pragma: "no-cache",
        Expires: "0",
      },
    });
  },
};
