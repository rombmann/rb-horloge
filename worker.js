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
const DEPOT_GC = "https://raw.githubusercontent.com/rombmann/rb-horloge/3ab5dd83b78bda0d7080800f86e705220b4faa20/gc";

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

// ---------------------------------------------------------------------------------------------
// « Le mécanisme qui apprend à marcher » (signature séparée de Romain Bachmann)
// Calcul principal : GitHub Actions (marcheur/cloud.py, toutes les 10 min). Le Worker sert de mémoire.
//   PUT  /marcheur.gif|png      GitHub Actions envoie l'animation et le panneau (Authorization: Bearer <secret>)
//   GET  /marcheur.gif|png      la signature affiche les dernières images (redirection anti-cache)
//   GET/PUT /marcheur/etat      état complet de l'évolution — protégé par le secret
//   GET  /marcheur/votes        totaux des critères choisis (lus chaque nuit pour la nouvelle espèce)
//   GET  /marcheur/contributions  jambes envoyées par les lecteurs (lues par GitHub Actions) — secret
//   GET  /marcheur/public       population actuelle, sans rien de secret (lue par la page du lecteur)
//   GET  /contribuer?c=pas|plat|compact   page où l'ordinateur du LECTEUR calcule en direct
//   POST /marcheur/contribution la page envoie la meilleure jambe trouvée ; le Worker la vérifie,
//                               la classe et la met en file pour le prochain calcul
//   GET  /v/<critère>           anciens liens -> redirigés vers /contribuer
// Stockage : KV « MARCHEUR ». Secret : MARCHEUR_SECRET. Facultatif : GITHUB_TOKEN (jeton GitHub limité
// au dépôt, droit « Actions : écriture ») pour lancer le calcul tout de suite après une contribution.
// Aucune donnée personnelle n'est enregistrée : ni adresse IP, ni nom, seulement la jambe et le critère.
// ---------------------------------------------------------------------------------------------
const CHOIX = { pas: "un pas plus long", plat: "un pied plus plat au sol", compact: "un mécanisme plus compact" };
const IDX = { pas: 0, plat: 1, compact: 2 };
const SANS_CACHE = { "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0", Pragma: "no-cache", Expires: "0" };
const PLAFOND_JOUR = 150;     // contributions enregistrées par 24 h au plus (quota gratuit d'écritures KV)

// ===== simulation partagée Worker + page du lecteur : port fidèle de marcheur/evolution.py =====
// (la même fonction est envoyée telle quelle au navigateur du lecteur : un seul code, deux usages)
function simulation() {
  const M = 15, N = 72, W = 36, LIM = Math.cos(8 * Math.PI / 180);
  const BORNES = [[20, 60], [-20, 20]].concat(Array.from({ length: 10 }, () => [20, 90]));
  const SENS = { B: 1, D: -1, E: 1, F: -1, P: -1 };
  function inter(p1, r1, p2, r2, s, o) {          // intersection de deux cercles + angle de transmission
    const dx = p2[0] - p1[0], dy = p2[1] - p1[1], d2 = dx * dx + dy * dy, d = Math.sqrt(Math.max(d2, 1e-12));
    const a = (r1 * r1 - r2 * r2 + d2) / (2 * d), h2 = r1 * r1 - a * a, h = Math.sqrt(Math.max(h2, 0));
    const ca = (r1 * r1 + r2 * r2 - d2) / (2 * r1 * r2);
    if (!(h2 > 0) || !(Math.abs(ca) < LIM)) o.ok = false;
    const mx = p1[0] + a * dx / d, my = p1[1] + a * dy / d;
    return [mx - s * h * dy / d, my + s * h * dx / d];
  }
  function points(g, t) {                          // g = [a l b c d e f g h i j k]
    const o = { ok: true }, O = [0, 0], C = [M * Math.cos(t), M * Math.sin(t)], A = [-g[0], -g[1]];
    const B = inter(A, g[2], C, g[10], SENS.B, o), D = inter(A, g[3], C, g[11], SENS.D, o);
    const E = inter(A, g[4], B, g[5], SENS.E, o), F = inter(E, g[6], D, g[7], SENS.F, o);
    const P = inter(F, g[8], D, g[9], SENS.P, o);
    return { O, A, B, C, D, E, F, P, ok: o.ok };
  }
  function mesures(g) {
    const px = [], py = [];
    let nok = 0, ymin = Infinity, ymax = -Infinity;
    for (let n = 0; n < N; n++) {
      const p = points(g, 2 * Math.PI * n / N);
      if (p.ok) nok++;
      px.push(p.P[0]); py.push(p.P[1]);
      for (const k of "ABCDEFP") { ymin = Math.min(ymin, p[k][1]); ymax = Math.max(ymax, p[k][1]); }
    }
    let debut = 0, mieux = Infinity;              // phase d'appui : la demi-révolution la plus basse
    for (let s = 0; s < N; s++) { let m = 0; for (let w = 0; w < W; w++) m += py[(s + w) % N]; if (m < mieux) { mieux = m; debut = s; } }
    const xa = [], ya = [];
    for (let w = 0; w < W; w++) { xa.push(px[(debut + w) % N]); ya.push(py[(debut + w) % N]); }
    const yamax = Math.max(...ya), planeite = yamax - Math.min(...ya);
    const dxs = xa.slice(1).map((x, i) => x - xa[i]);
    const net = Math.abs(xa[W - 1] - xa[0]), total = dxs.reduce((s, v) => s + Math.abs(v), 0) + 1e-9;
    const moy = dxs.reduce((s, v) => s + v, 0) / dxs.length;
    const ecart = Math.sqrt(dxs.reduce((s, v) => s + (v - moy) ** 2, 0) / dxs.length);
    const regul = ecart / (dxs.reduce((s, v) => s + Math.abs(v), 0) / dxs.length + 1e-9);
    let vmax = -Infinity, vmin = Infinity;
    for (let n = 0; n < N; n++) {
      const marge = ((n - debut) % N + N) % N;
      if (marge >= W + 3 && marge < N - 3) { vmax = Math.max(vmax, py[n]); vmin = Math.min(vmin, py[n]); }
    }
    return { valide: nok === N, ok_frac: nok / N, pas: net * (net / total), planeite, levee: vmax - yamax,
             penetration: Math.max(0, yamax - vmin), regul, hauteur: ymax - ymin };
  }
  function note(m, v) {
    if (!m.valide) return -1 + m.ok_frac;
    const s = Math.pow(m.pas, 1 + v[0]) * Math.exp(-0.25 * (1 + 3 * v[1]) * m.planeite) * Math.exp(-0.5 * m.penetration)
      * Math.min(1, Math.max(m.levee, 0) / 12) * Math.exp(-0.5 * m.regul) * Math.pow(100 / Math.max(m.hauteur, 1), 2 * v[2]);
    return Number.isFinite(s) ? s : 0;
  }
  const hasard = () => BORNES.map(([lo, hi]) => lo + Math.random() * (hi - lo));
  const gauss = () => Math.sqrt(-2 * Math.log(1 - Math.random())) * Math.cos(2 * Math.PI * Math.random());
  function generation(pop, notes) {               // mêmes opérateurs que evolution.py
    const P = pop.length, ordre = [...notes.keys()].sort((a, b) => notes[b] - notes[a]);
    const nouv = [pop[ordre[0]].slice(), pop[ordre[1]].slice()];
    const tournoi = () => { let b = -1; for (let k = 0; k < 3; k++) { const c = Math.floor(Math.random() * P); if (b < 0 || notes[c] > notes[b]) b = c; } return pop[b]; };
    while (nouv.length < P) {
      const p1 = tournoi(), p2 = tournoi();
      nouv.push(p1.map((x, i) => {
        let y = x + (Math.random() * 1.6 - 0.3) * (p2[i] - x);
        if (Math.random() < 0.15) y += gauss() * 0.04 * (BORNES[i][1] - BORNES[i][0]);
        return Math.min(BORNES[i][1], Math.max(BORNES[i][0], y));
      }));
    }
    for (let k = 0; k < Math.max(1, Math.floor(P / 20)); k++) nouv[P - 1 - k] = hasard();
    return nouv;
  }
  return { M, BORNES, points, mesures, note, generation };
}
const SIM = simulation();

const repJson = (obj, status = 200) => new Response(JSON.stringify(obj), { status, headers: { "Content-Type": "application/json; charset=utf-8", ...SANS_CACHE } });

async function marcheur(request, env, url, ctx) {
  const chemin = url.pathname;
  const autorise = () => env.MARCHEUR_SECRET && request.headers.get("Authorization") === "Bearer " + env.MARCHEUR_SECRET;

  // images : animation (GIF, sans texte) et panneau des mesures (PNG net, double résolution)
  const IMG = { "/marcheur.gif": ["gif", "image/gif", [0x47, 0x49, 0x46, 0x38]], "/marcheur.png": ["png", "image/png", [0x89, 0x50, 0x4e, 0x47]] };
  if (IMG[chemin]) {
    const [cle, type, signature] = IMG[chemin];
    if (request.method === "PUT") {
      if (!autorise()) return new Response("refusé", { status: 401 });
      const corps = await request.arrayBuffer();
      const tete = new Uint8Array(corps, 0, Math.min(4, corps.byteLength));
      if (corps.byteLength > 2_000_000 || !signature.every((o, i) => tete[i] === o))
        return new Response("image invalide", { status: 400 });
      await env.MARCHEUR.put(cle, corps, { metadata: { date: Date.now() } });
      return new Response("ok");
    }
    if (!url.searchParams.has("t")) {
      const cible = new URL(url);
      cible.searchParams.set("t", Date.now().toString(36) + Math.random().toString(36).slice(2, 6));
      return new Response(null, { status: 302, headers: { Location: cible.toString(), ...SANS_CACHE } });
    }
    const img = await env.MARCHEUR.get(cle, "arrayBuffer");
    if (!img) return new Response("pas encore d'image", { status: 404 });
    return new Response(img, { headers: { "Content-Type": type, ...SANS_CACHE } });
  }

  if (chemin === "/marcheur/etat") {
    if (!autorise()) return new Response("refusé", { status: 401 });
    if (request.method === "PUT") {
      const texte = await request.text();
      if (texte.length > 1_000_000) return new Response("trop grand", { status: 413 });
      try { JSON.parse(texte); } catch { return new Response("JSON invalide", { status: 400 }); }
      await env.MARCHEUR.put("etat", texte);
      return new Response("ok");
    }
    const etat = await env.MARCHEUR.get("etat");
    if (!etat) return new Response("aucun état", { status: 404 });
    return new Response(etat, { headers: { "Content-Type": "application/json", ...SANS_CACHE } });
  }

  if (chemin === "/marcheur/votes") return repJson((await env.MARCHEUR.get("votes", "json")) || {});

  if (chemin === "/marcheur/contributions") {
    if (!autorise()) return new Response("refusé", { status: 401 });
    return repJson((await env.MARCHEUR.get("contribs", "json")) || { dernier_id: 0, liste: [] });
  }

  if (chemin === "/marcheur/public") {
    const etat = await env.MARCHEUR.get("etat", "json");
    if (!etat) return repJson({ erreur: "pas encore d'évolution" }, 404);
    const ev = etat.evolution;
    return repJson({
      espece: etat.espece, generation: ev.generation, votes: ev.votes, maj: etat.derniere,
      pop: ev.pop.map((g) => g.map((x) => Math.round(x * 1e4) / 1e4)),
      contrib_traite: etat.contrib_traite || 0, champion_contrib: etat.champion_contrib || null,
      contributions_jour: (etat.contrib_jour && etat.contrib_jour.n) || 0,
    });
  }

  if (chemin === "/marcheur/contribution" && request.method === "POST") {
    const c = await request.json().catch(() => null);
    const g = c && c.genes;
    if (!c || !(c.critere in CHOIX) || !Array.isArray(g) || g.length !== 12 ||
        !g.every((x, i) => Number.isFinite(x) && x >= SIM.BORNES[i][0] - 1e-6 && x <= SIM.BORNES[i][1] + 1e-6))
      return repJson({ erreur: "contribution illisible" }, 400);
    const m = SIM.mesures(g);
    if (!m.valide) return repJson({ erreur: "ce mécanisme ne fait pas un tour complet" }, 400);
    const etat = await env.MARCHEUR.get("etat", "json");
    if (!etat) return repJson({ erreur: "pas encore d'évolution" }, 503);
    const v = etat.evolution.votes;
    const n = SIM.note(m, v);
    const notes = etat.evolution.pop.map((x) => SIM.note(SIM.mesures(x), v));
    const rang = 1 + notes.filter((x) => x > n).length;
    const contribs = (await env.MARCHEUR.get("contribs", "json")) || { dernier_id: 0, liste: [], lances: [] };
    const maintenant = Date.now();
    const recentes = contribs.liste.filter((x) => maintenant - x.t < 86_400_000).length;
    let id = null;
    if (recentes < PLAFOND_JOUR) {
      id = contribs.dernier_id + 1;
      contribs.dernier_id = id;
      contribs.liste = contribs.liste.concat([{ id, t: maintenant, critere: c.critere, note: n,
        genes: g.map((x) => Math.round(x * 1e4) / 1e4) }]).slice(-80);
      // lancer tout de suite le calcul sur GitHub : au plus 1 fois / 2 min et 40 fois / 24 h
      // (chaque calcul écrit 3 fois dans KV ; quota gratuit : 1000 écritures par jour)
      const lances = (contribs.lances || []).filter((t) => maintenant - t < 86_400_000);
      if (env.GITHUB_TOKEN && lances.length < 40 && maintenant - (lances[lances.length - 1] || 0) > 120_000) {
        contribs.lances = lances.concat([maintenant]);
        const lancer = fetch("https://api.github.com/repos/rombmann/rb-horloge/actions/workflows/marcheur.yml/dispatches", {
          method: "POST", body: JSON.stringify({ ref: "main" }),
          headers: { Authorization: "Bearer " + env.GITHUB_TOKEN, Accept: "application/vnd.github+json", "User-Agent": "rb-horloge" },
        }).catch(() => null);
        if (ctx) ctx.waitUntil(lancer);
      }
      await env.MARCHEUR.put("contribs", JSON.stringify(contribs));
      const votes = (await env.MARCHEUR.get("votes", "json")) || {};
      votes[c.critere] = (votes[c.critere] || 0) + 1;
      await env.MARCHEUR.put("votes", JSON.stringify(votes));
    }
    return repJson({ id, note: n, rang, taille: notes.length, meilleure: Math.max(...notes), mesures: m,
                  immediat: Boolean(env.GITHUB_TOKEN), plafond: id === null });
  }

  const ancien = chemin.match(/^\/v\/(pas|plat|compact)$/);
  if (ancien) return new Response(null, { status: 302, headers: { Location: "/contribuer?c=" + ancien[1] } });

  if (chemin === "/contribuer") {
    const critere = url.searchParams.get("c") in CHOIX ? url.searchParams.get("c") : "pas";
    return new Response(pageContribuer(critere), { headers: { "Content-Type": "text/html; charset=utf-8", ...SANS_CACHE } });
  }
  return null;
}

// ===== page du lecteur : son navigateur calcule 120 générations en direct =====
function pageContribuer(critere) {
  return `<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Le mécanisme qui apprend à marcher – votre contribution</title>
<style>
 :root{--fond:#0d1015;--ligne:#3a424c;--clair:#e8ebef;--gris:#9aa5b1;--gris2:#7b8794;--vert:#6a9a4a;--vertc:#96c86e}
 *{box-sizing:border-box} body{margin:0;background:var(--fond);color:var(--clair);font:15px/1.5 Inter,"Segoe UI",Arial,sans-serif}
 main{max-width:760px;margin:0 auto;padding:28px 20px 40px}
 .eti{font-size:11px;letter-spacing:2.5px;color:var(--gris2);text-transform:uppercase}
 h1{font-size:26px;margin:4px 0 2px} .vert{color:var(--vertc)} p{color:var(--gris);margin:8px 0}
 .criteres{display:flex;gap:8px;margin:14px 0 18px;flex-wrap:wrap}
 .criteres a{border:1px solid var(--ligne);padding:6px 12px;color:var(--gris);text-decoration:none;font-size:13px;letter-spacing:1px}
 .criteres a.actif{border-color:var(--vert);border-left:4px solid var(--vert);color:var(--clair)}
 .scene{display:grid;grid-template-columns:1fr 220px;border:1px solid var(--ligne)}
 canvas{width:100%;height:auto;display:block;background:var(--fond)}
 .panneau{border-left:1px solid var(--ligne);padding:14px 16px}
 .ligne{display:flex;justify-content:space-between;border-top:1px solid #1c222a;padding:5px 0;font-size:14px}
 .ligne span:first-child{font-size:10.5px;letter-spacing:1.5px;color:var(--gris2);text-transform:uppercase;padding-top:2px}
 .gros{font-size:30px;font-weight:700;line-height:1.1}
 .barre{height:4px;background:#1c222a;margin:10px 0 4px} .barre div{height:100%;width:0;background:var(--vert);transition:width .2s}
 .resultat{border:1px solid var(--vert);border-left:4px solid var(--vert);padding:12px 16px;margin-top:18px;display:none}
 .resultat b{color:var(--vertc)} .etapes{margin:8px 0 0;padding-left:18px;color:var(--gris)} .etapes li.ok{color:var(--clair)}
 .etapes li.ok::marker{color:var(--vertc)} button{background:var(--vert);color:var(--fond);border:0;padding:9px 18px;font-weight:700;font-size:14px;cursor:pointer;margin-top:10px}
 .direct{margin-top:22px} .direct img{display:block;max-width:100%;height:auto}
 .direct .imgs{display:flex;border:1px solid var(--ligne);width:fit-content;max-width:100%}
 small{color:var(--gris2)} @media(max-width:640px){.scene{grid-template-columns:1fr}.panneau{border-left:0;border-top:1px solid var(--ligne)}}
</style></head><body><main>
<div class="eti">Le mécanisme qui apprend à marcher</div>
<h1>Votre ordinateur calcule <span class="vert">en direct</span></h1>
<p>Votre navigateur reprend la population actuelle de mécanismes et la fait évoluer pendant 120 générations, en favorisant <b id="nomCritere" style="color:var(--clair)"></b>. La meilleure jambe trouvée sera envoyée au serveur, vérifiée, puis ajoutée à la vraie population de la signature.</p>
<div class="criteres">${Object.entries(CHOIX).map(([k, t]) => `<a href="/contribuer?c=${k}" class="${k === critere ? "actif" : ""}">${t.replace(/^un /, "").toUpperCase()}</a>`).join("")}</div>
<div class="scene"><canvas id="c" width="1080" height="660"></canvas>
<div class="panneau"><div class="eti">Votre calcul</div><div class="gros"><span id="gen">0</span><small style="font-size:14px"> / 120</small></div><small>générations</small>
<div class="barre"><div id="barre"></div></div>
<div class="ligne"><span>Note</span><b id="note" class="vert">–</b></div>
<div class="ligne"><span>Pas</span><span id="pas">–</span></div>
<div class="ligne"><span>Pied au sol</span><span id="plat">–</span></div>
<div class="ligne"><span>Levée</span><span id="levee">–</span></div>
<div class="ligne"><span>Hauteur</span><span id="haut">–</span></div>
<div class="ligne"><span>Départ</span><span id="depart">–</span></div>
<canvas id="courbe" width="400" height="120" style="margin-top:10px;border:1px solid #3a424c"></canvas></div></div>
<div class="resultat" id="res"></div>
<div class="direct" id="direct" style="display:none"><div class="eti">La signature en ce moment</div>
<div class="imgs"><img id="imgA" width="370" height="250" alt=""><img id="imgB" width="230" height="250" alt=""></div>
<small>Mise à jour automatique. Aucune donnée personnelle n'est enregistrée : seulement la jambe trouvée et le critère choisi.</small></div>
</main>
<script>
const SIM = (${simulation.toString()})();
const CRITERE = ${JSON.stringify(critere)}, NOMS = ${JSON.stringify(CHOIX)}, IDX = ${JSON.stringify(IDX)};
document.getElementById("nomCritere").textContent = NOMS[CRITERE];
const $ = (id) => document.getElementById(id), fmt = (x, d = 1) => x.toFixed(d).replace(".", ",");
const TOTAL = 120, PERIODE = 110;
let pop, notes, poids, meilleur, mesM, histo = [], gen = 0, angle = 0, cadre = null, fini = false, monId = null;

function evaluer() {
  notes = pop.map((g) => SIM.note(SIM.mesures(g), poids));
  let i = 0; notes.forEach((n, k) => { if (n > notes[i]) i = k; });
  if (!meilleur || notes[i] !== histo[histo.length - 1]) cadre = null;
  meilleur = pop[i]; mesM = SIM.mesures(meilleur); histo.push(notes[i]);
  $("note").textContent = fmt(notes[i]); $("pas").textContent = fmt(mesM.pas) + " mm";
  $("plat").textContent = "± " + fmt(mesM.planeite / 2, 2) + " mm"; $("levee").textContent = fmt(mesM.levee) + " mm";
  $("haut").textContent = fmt(mesM.hauteur, 0) + " mm"; courbe();
}
function bornes() {                                   // cadrage de la jambe (et de sa jambe miroir)
  let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
  for (let n = 0; n < 36; n++) { const p = SIM.points(meilleur, n * Math.PI / 18);
    for (const k of "OABCDEFP") { x0 = Math.min(x0, p[k][0], -p[k][0]); x1 = Math.max(x1, p[k][0], -p[k][0]); y0 = Math.min(y0, p[k][1]); y1 = Math.max(y1, p[k][1]); } }
  const cv = $("c"), m = 50, e = Math.min((cv.width - 2 * m) / (x1 - x0), (cv.height - 2 * m - 30) / (y1 - y0));
  const traj = []; for (let n = 0; n <= 96; n++) traj.push(SIM.points(meilleur, n * Math.PI / 48).P);
  return { e, ox: cv.width / 2 - e * (x0 + x1) / 2, oy: m + e * y1, sol: y0, traj };
}
function dessiner() {
  const cv = $("c"), x = cv.getContext("2d");
  if (!cadre) cadre = bornes();
  const { e, ox, oy, sol, traj } = cadre, P = (p, s = 1) => [ox + e * p[0] * s, oy - e * p[1]];
  x.fillStyle = "#0d1015"; x.fillRect(0, 0, cv.width, cv.height);
  const ys = oy - e * sol + 10;
  x.strokeStyle = "#9aa5b1"; x.lineWidth = 2; x.beginPath(); x.moveTo(20, ys); x.lineTo(cv.width - 20, ys); x.stroke();
  const dec = ((mesM.pas / 36) * e * angle / (Math.PI / 36)) % 28;
  x.strokeStyle = "#3a424c"; for (let h = 20 - dec; h < cv.width - 20; h += 28) { if (h > 20) { x.beginPath(); x.moveTo(h, ys + 2); x.lineTo(h - 12, ys + 14); x.stroke(); } }
  const w = Math.max(7, 0.11 * e * SIM.M);
  const trait = (a, b, c, l) => { x.strokeStyle = c; x.lineWidth = l; x.lineCap = "round"; x.beginPath(); x.moveTo(...a); x.lineTo(...b); x.stroke(); };
  const rond = (p, r, c) => { x.fillStyle = c; x.beginPath(); x.arc(p[0], p[1], r, 0, 7); x.fill(); };
  for (const s of [-1, 1]) { x.strokeStyle = s < 0 ? "#28401f" : "#6a9a4a"; x.lineWidth = s < 0 ? 3 : 3.5; x.beginPath();
    traj.forEach((p, i) => { const q = P(p, s); i ? x.lineTo(...q) : x.moveTo(...q); }); x.stroke(); }
  const jambe = (t, s, fant) => {
    const p = SIM.points(meilleur, t), q = {}; for (const k in p) if (k !== "ok") q[k] = P(p[k], s);
    const ac = fant ? "#465260" : "#c6ced7", acf = fant ? "#2a323c" : "#5c6876", pl = fant ? "#1a2028" : "#2c3642", plb = fant ? "#343c46" : "#788696";
    for (const tri of [["A", "B", "E"], ["D", "F", "P"]]) { x.fillStyle = pl; x.beginPath(); x.moveTo(...q[tri[0]]); x.lineTo(...q[tri[1]]); x.lineTo(...q[tri[2]]); x.closePath(); x.fill();
      for (let i = 0; i < 3; i++) trait(q[tri[i]], q[tri[(i + 1) % 3]], plb, w * 1.6); }
    for (const [a, b] of [["C", "B"], ["C", "D"], ["A", "D"], ["E", "F"], ["D", "F"]]) { trait(q[a], q[b], acf, 2 * w + 3); trait(q[a], q[b], ac, 2 * w); }
    for (const k of "ABCDEF") { rond(q[k], w * 0.75, acf); rond(q[k], w * 0.33, "#0d1015"); }
    rond(q.P, w * 1.4, fant ? "#28401f" : "#6a9a4a");
    return q;
  };
  jambe(Math.PI - angle, -1, true);
  const q = jambe(angle, 1, false);
  x.strokeStyle = "#28401f"; x.lineWidth = 3; x.beginPath(); x.arc(q.O[0], q.O[1], e * SIM.M, 0, 7); x.stroke();
  trait(q.O, q.C, "#28401f", 2 * w + 3); trait(q.O, q.C, "#6a9a4a", 2 * w); rond(q.C, w * 0.75, "#28401f"); rond(q.O, w * 0.9, "#6a9a4a");
}
function courbe() {
  const cv = $("courbe"), x = cv.getContext("2d"), v = histo.filter((n) => n > 0);
  x.fillStyle = "#0d1015"; x.fillRect(0, 0, cv.width, cv.height);
  if (v.length < 2) return;
  const lo = Math.min(...v), hi = Math.max(...v), H = cv.height;
  x.beginPath(); v.forEach((n, i) => { const px = 6 + i / (TOTAL) * (cv.width - 12), py = H - 8 - (n - lo) / Math.max(hi - lo, 1e-9) * (H - 20); i ? x.lineTo(px, py) : x.moveTo(px, py); });
  x.strokeStyle = "#6a9a4a"; x.lineWidth = 4; x.stroke();
}
function boucle() { angle += Math.PI / 30; dessiner(); requestAnimationFrame(boucle); }
async function demarrer() {
  const r = await fetch("/marcheur/public"); const d = await r.json();
  poids = [0.2, 0.2, 0.2]; poids[IDX[CRITERE]] = 0.6;
  pop = d.pop; $("depart").textContent = "espèce " + d.espece + " · gén. " + d.generation;
  evaluer(); requestAnimationFrame(boucle);
  const pas = () => { pop = SIM.generation(pop, notes); evaluer(); gen++; $("gen").textContent = gen; $("barre").style.width = (100 * gen / TOTAL) + "%";
    if (gen < TOTAL) setTimeout(pas, PERIODE); else envoyer(); };
  setTimeout(pas, 600);
}
async function envoyer() {
  fini = true;
  const res = $("res"); res.style.display = "block"; res.innerHTML = "Envoi de votre meilleure jambe au serveur…";
  const r = await fetch("/marcheur/contribution", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ genes: meilleur, critere: CRITERE }) });
  const d = await r.json();
  if (!r.ok) { res.innerHTML = "Le serveur a refusé : " + d.erreur; return; }
  monId = d.id;
  const rangTxt = d.rang === 1 ? "<b>meilleure que toute la population actuelle !</b>" : "classée <b>n° " + d.rang + " sur " + d.taille + "</b> de la population actuelle";
  res.innerHTML = "<div class='eti'>Votre contribution</div><div style='font-size:18px;margin:4px 0'>Votre jambe : pas de <b>" + fmt(d.mesures.pas) + " mm</b>, " + rangTxt + "</div>"
    + (d.plafond ? "<p>Merci ! Le nombre maximal de contributions du jour est atteint : celle-ci n'est pas ajoutée.</p>" :
      "<ol class='etapes'><li class='ok'>Calculée par votre ordinateur (120 générations)</li><li class='ok'>Vérifiée et classée par le serveur</li><li id='e3'>Ajoutée à la population de la signature " + (d.immediat ? "(calcul lancé, environ 1 minute)" : "(au prochain calcul, dans 10 minutes au plus)") + "</li><li id='e4'>Visible dans la signature si elle devient le champion</li></ol>")
    + "<button onclick='location.reload()'>Recommencer un calcul</button>";
  $("direct").style.display = "block"; images();
  if (!d.plafond) suivre();
}
function images() { const t = Date.now().toString(36); $("imgA").src = "/marcheur.gif?t=" + t; $("imgB").src = "/marcheur.png?t=" + t; }
async function suivre() {
  const d = await (await fetch("/marcheur/public")).json();
  if (d.contrib_traite >= monId) {
    $("e3").className = "ok"; $("e3").textContent = "Ajoutée à la population de la signature (génération " + d.generation + ")";
    $("e4").className = d.champion_contrib === monId ? "ok" : "";
    $("e4").innerHTML = d.champion_contrib === monId ? "<b>Votre jambe est le champion actuel : c'est elle qui marche dans la signature !</b>" : "Elle participe à l'évolution : ses descendants peuvent devenir champions.";
    images(); setTimeout(suivre, 60000);
  } else setTimeout(suivre, 15000);
}
demarrer().catch((e) => { $("res").style.display = "block"; $("res").textContent = "Impossible de charger la population : " + e; });
</script></body></html>`;
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const chemin = url.pathname;
    if (env && env.MARCHEUR) {            // marcheur (inactif tant que le KV n'est pas lié)
      const r = await marcheur(request, env, url, ctx);
      if (r) return r;
    }
    // pieces animees : sans « t », on redirige vers une adresse unique (?t=...) pour que les proxys
    // d'images (Outlook / Microsoft) ne resservent pas un ancien GIF calé sur une heure passée
    const anime = /^\/(hm|tb|ss|mm|hh)\.gif$/.test(chemin) || chemin.startsWith("/c/");
    if (anime && !url.searchParams.has("t")) {
      const cible = new URL(url);
      cible.searchParams.set("t", Date.now().toString(36) + Math.random().toString(36).slice(2, 6));
      return new Response(null, {
        status: 302,
        headers: {
          Location: cible.toString(),
          "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
          Pragma: "no-cache",
          Expires: "0",
        },
      });
    }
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
