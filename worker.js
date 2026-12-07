// Signature RB-26 — Romain Bachmann
// Assemble à la volée une montre animée qui démarre à la seconde exacte
// où le mail est ouvert, puis tourne pendant DUREE minutes (heure suisse).

const DEPOT = "https://raw.githubusercontent.com/rombmann/rb-horloge/main/live";
const DUREE = 10; // minutes d'animation après l'ouverture

const pad = (n) => String(n).padStart(2, "0");

async function charger(chemin) {
  const r = await fetch(DEPOT + chemin, { cf: { cacheTtl: 604800, cacheEverything: true } });
  if (!r.ok) throw new Error("introuvable : " + chemin);
  return new Uint8Array(await r.arrayBuffer());
}

function heureSuisse() {
  const p = Object.fromEntries(
    new Intl.DateTimeFormat("fr-CH", {
      timeZone: "Europe/Zurich", hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23",
    }).formatToParts(new Date()).map((x) => [x.type, x.value])
  );
  return { h: parseInt(p.hour, 10) % 24, m: parseInt(p.minute, 10), s: parseInt(p.second, 10) };
}

async function assembler(prefixe, nomBase) {
  const { h, m, s } = heureSuisse();
  const [tete, secondes, index] = await Promise.all([
    charger(`/${prefixe}_head.bin`),
    charger(`/${prefixe}_sec.bin`),
    fetch(DEPOT + `/${prefixe}_sec.json`, { cf: { cacheTtl: 604800, cacheEverything: true } }).then((r) => r.json()),
  ]);
  // minutes nécessaires
  const noms = [];
  for (let k = 0; k <= DUREE; k++) {
    const t = h * 60 + m + k;
    noms.push(nomBase(Math.floor(t / 60) % 24, t % 60));
  }
  const bases = await Promise.all(noms.map((n) => charger(n)));
  const morceaux = [tete];
  const sec = (i) => secondes.subarray(index[i][0], index[i][0] + index[i][1]);
  for (let k = 0; k <= DUREE; k++) {
    morceaux.push(bases[k]);
    const debut = k === 0 ? s : 0;
    const fin = k === DUREE ? s : 59;
    for (let i = debut; i <= fin; i++) morceaux.push(sec(i));
  }
  morceaux.push(new Uint8Array([0x3b]));
  const total = morceaux.reduce((a, b) => a + b.length, 0);
  const out = new Uint8Array(total);
  let o = 0;
  for (const b of morceaux) { out.set(b, o); o += b.length; }
  return out;
}

export default {
  async fetch(request) {
    const url = new URL(request.url);
    let corps;
    try {
      if (url.pathname.startsWith("/m")) {
        corps = await assembler("m", (H, M) => `/m/${pad(H % 12)}${pad(M)}.bin`);
      } else if (url.pathname.startsWith("/d")) {
        corps = await assembler("d", (H, M) => `/d/${pad(H)}${pad(M)}.bin`);
      } else {
        return new Response("Signature RB-26 – Romain Bachmann", { headers: { "Content-Type": "text/plain; charset=utf-8" } });
      }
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
