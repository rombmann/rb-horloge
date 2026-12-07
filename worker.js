// Signature RB-26 Grande Complication — Romain Bachmann
// Toutes les pièces mobiles sont des GIF en boucle infinie, calées par le serveur sur l'heure suisse.

// Version figée des images (empêche Cloudflare de servir d'anciennes copies)
const DEPOT_ANCIEN = "https://raw.githubusercontent.com/rombmann/rb-horloge/f8d4b42e22ba13343d3653fb7059ac52f866edf8/live";
const DUREE = 2; // (ancienne version, gardée pour les mails déjà envoyés)

const pad = (n) => String(n).padStart(2, "0");
const CACHE = { cf: { cacheTtl: 604800, cacheEverything: true } };

async function bin(chemin) {
  const r = await fetch(DEPOT_ANCIEN + chemin, CACHE);
  if (!r.ok) throw new Error("introuvable : " + chemin);
  return new Uint8Array(await r.arrayBuffer());
}
const json = (chemin) => fetch(DEPOT_ANCIEN + chemin, CACHE).then((r) => r.json());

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


// ======================= GRANDE COMPLICATION =======================
const DEPOT_GC = "https://raw.githubusercontent.com/rombmann/rb-horloge/9900f6ebe29fed2d7fab804c2f57f4aa6c08602e/gc";

async function gcBin(chemin) {
  const r = await fetch(DEPOT_GC + chemin, CACHE);
  if (!r.ok) throw new Error("introuvable : " + chemin);
  return new Uint8Array(await r.arrayBuffer());
}
const gcJson = (chemin) => fetch(DEPOT_GC + chemin, CACHE).then((r) => r.json());

function maintenant() {
  const now = new Date();
  const p = Object.fromEntries(
    new Intl.DateTimeFormat("fr-CH", {
      timeZone: "Europe/Zurich", year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23",
    }).formatToParts(now).map((x) => [x.type, x.value])
  );
  const t = {
    an: +p.year, mois: +p.month, jour: +p.day, h: +p.hour % 24, m: +p.minute, s: +p.second,
    ms: now.getTime() % 1000, utcH: now.getUTCHours(), now,
  };
  t.cs = Math.floor(t.ms / 10); // centièmes déjà écoulés dans la seconde
  return t;
}

const delai = (bloc, cs) => { const c = bloc.slice(); c[4] = cs & 255; c[5] = (cs >> 8) & 255; return c; };
const clamp = (cs) => Math.max(2, Math.round(cs));

// boucle « image clé + différences » (aiguilles 12 h, tourbillon 60 s)
async function boucleDelta(nom, n, unite, i0, premier, dernier) {
  const [tete, cle, d, idx] = await Promise.all([
    gcBin(`/${nom}/head.bin`), gcBin(`/${nom}/k/${i0}.bin`), gcBin(`/${nom}/d.bin`), gcJson(`/${nom}/d.json`),
  ]);
  const out = [tete, delai(cle, clamp(premier))];
  for (let k = 0; k < n; k++) {
    const [o, l] = idx[(i0 + k) % n];
    out.push(delai(d.subarray(o, o + l), k === n - 1 ? clamp(dernier) : unite));
  }
  return coller(out);
}

// boucle d'images pleines (chiffres), avec pauses longues découpées
async function boucleChiffres(nom, n, i0, premier, unite, dernier) {
  const [tete, noop, b, idx] = await Promise.all([
    gcBin("/dig/head.bin"), gcBin("/dig/noop.bin"), gcBin(`/dig/${nom}.bin`), gcJson(`/dig/${nom}.json`),
  ]);
  const out = [tete];
  const poser = (i, cs) => {
    const [o, l] = idx[i % n];
    let reste = clamp(cs), premierBloc = true;
    while (reste > 0) {
      const part = Math.min(reste, 60000);
      out.push(premierBloc ? delai(b.subarray(o, o + l), part) : delai(noop, part));
      premierBloc = false; reste -= part;
    }
  };
  poser(i0, premier);
  for (let k = 1; k < n; k++) poser(i0 + k, unite);
  poser(i0, dernier);
  return coller(out);
}

async function complication(nom, t) {
  const jourSemaine = (new Date(Date.UTC(t.an, t.mois - 1, t.jour)).getUTCDay() + 6) % 7;
  const lune = Math.floor(((((t.now.getTime() - Date.UTC(2000, 0, 6, 18, 14)) / 86400000) % 29.530588853) + 29.530588853) % 29.530588853 / 29.530588853 * 30) % 30;
  const decalage = (t.h - t.utcH + 24) % 24;
  const fichier = {
    day: `/day/${jourSemaine}.gif`,
    date: `/date/${t.jour}.gif`,
    month: `/month/${t.mois - 1}_${t.an % 4}.gif`,
    pr: `/pr/${t.h}.gif`,
    moon: `/moon/${lune}.gif`,
    sun: `/sun/${pad(t.mois)}${pad(t.jour)}_${decalage}.gif`,
  }[nom];
  if (!fichier) throw new Error("complication inconnue");
  return gcBin(fichier);
}

async function grandeComplication(chemin) {
  const t = maintenant();
  const { h, m, s, cs } = t;
  if (chemin === "/hm.gif") // aiguilles heures/minutes : boucle de 12 h, une image par minute
    return boucleDelta("hm", 720, 6000, (h % 12) * 60 + m, (60 - s) * 100 - cs, s * 100 + cs);
  if (chemin === "/tb.gif") { // tourbillon : 1 tour par minute, 2 positions par seconde
    const r = t.ms % 500;
    return boucleDelta("tb", 120, 50, s * 2 + (t.ms >= 500 ? 1 : 0), 50 - Math.floor(r / 10), Math.floor(r / 10));
  }
  if (chemin === "/ss.gif") return boucleChiffres("ss", 60, s, 100 - cs, 100, cs);
  if (chemin === "/mm.gif") return boucleChiffres("mm", 60, m, (60 - s) * 100 - cs, 6000, s * 100 + cs);
  if (chemin === "/hh.gif") return boucleChiffres("hh", 24, h, ((60 - m) * 60 - s) * 100 - cs, 360000, (m * 60 + s) * 100 + cs);
  if (chemin.startsWith("/c/")) return complication(chemin.slice(3).replace(".gif", ""), t);
  return null;
}

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const chemin = url.pathname;
    // tuiles fixes du cadran : peuvent rester en cache
    if (chemin.startsWith("/s/")) {
      const r = await fetch(DEPOT_GC + "/s/" + chemin.slice(3).replace(/[^a-z0-9.]/gi, ""), CACHE);
      if (!r.ok) return new Response("introuvable", { status: 404 });
      return new Response(r.body, { headers: { "Content-Type": "image/png", "Cache-Control": "public, max-age=86400" } });
    }
    let corps;
    try {
      corps = await grandeComplication(chemin);
      if (!corps) {
        if (chemin.startsWith("/m")) corps = await montre();        // ancienne signature
        else if (chemin.startsWith("/d")) corps = await chiffres(); // ancienne signature
        else return new Response("Signature RB-26 Grande Complication – Romain Bachmann", { headers: { "Content-Type": "text/plain; charset=utf-8" } });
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
