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
        if (ctx) ctx.waitUntil(lancerCalcul(env).catch(() => null));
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
    const critere = url.searchParams.get("c") in CHOIX ? url.searchParams.get("c") : null;
    return new Response(pageContribuer(critere), { headers: { "Content-Type": "text/html; charset=utf-8", ...SANS_CACHE } });
  }
  return null;
}

// ===== minuteur Cloudflare : lance le calcul sur GitHub Actions =====
// Déclencheur « Cron Trigger » du Worker : */10 * * * * (toutes les 10 min, très ponctuel, gratuit).
// Le Worker ne calcule rien lui-même (10 ms de processeur au plus) : il demande seulement à GitHub
// de lancer le workflow marcheur.yml (« workflow_dispatch »). Il faut le secret GITHUB_TOKEN :
// jeton GitHub « fine-grained », limité au dépôt rb-horloge, permission « Actions : Read and write ».
function lancerCalcul(env) {
  return fetch("https://api.github.com/repos/rombmann/rb-horloge/actions/workflows/marcheur.yml/dispatches", {
    method: "POST", body: JSON.stringify({ ref: "main" }),
    headers: { Authorization: "Bearer " + env.GITHUB_TOKEN, Accept: "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "rb-horloge" },
  });
}
async function minuteur(env) {
  if (!env.MARCHEUR) return "KV non lié";
  if (!env.GITHUB_TOKEN) return "secret GITHUB_TOKEN absent : rien n'est lancé";
  // si un calcul a eu lieu il y a moins de 8 min (contribution, bouton manuel, planification GitHub),
  // on n'en relance pas : protège le quota gratuit de 1000 écritures KV par jour
  const etat = await env.MARCHEUR.get("etat", "json");
  if (etat && Date.now() - etat.derniere * 1000 < 8 * 60_000) return "calcul récent : rien à faire";
  const r = await lancerCalcul(env);
  return r.status === 204 ? "calcul lancé sur GitHub" : "GitHub a répondu " + r.status + " : " + (await r.text()).slice(0, 200);
}

// ===== page du lecteur : en 3 écrans (choisir, regarder la course, voir le résultat) =====
// L'ordinateur du lecteur entraîne le robot (120 générations, ≈ 15 s) ; la course compare en direct
// le robot de la signature et celui du lecteur, à la même échelle et à la même vitesse de moteur.
const OBJECTIFS = {
  pas: { titre: "Faire de plus grands pas", court: "Longueur du pas", unite: "mm", plus: true,
         bravo: (p) => "votre robot fait des pas " + p + " % plus grands" },
  plat: { titre: "Marcher sans secousses", court: "Secousses", unite: "mm", plus: false,
          bravo: (p) => "votre robot marche avec " + p + " % de secousses en moins" },
  compact: { titre: "Être plus petit", court: "Taille", unite: "mm", plus: false,
             bravo: (p) => "votre robot est " + p + " % plus petit" },
};

function pageContribuer(critere) {
  const icone = {
    pas: `<svg viewBox="0 0 64 40" width="64" height="40"><g fill="#96c86e"><ellipse cx="12" cy="26" rx="5" ry="8"/><ellipse cx="52" cy="14" rx="5" ry="8"/></g><path d="M20 20h22m-6-5 6 5-6 5" stroke="#e8ebef" stroke-width="2.5" fill="none" stroke-linecap="round"/></svg>`,
    plat: `<svg viewBox="0 0 64 40" width="64" height="40"><path d="M4 14q7-10 14 0t14 0 14 0 14 0" stroke="#5c6876" stroke-width="2.5" fill="none"/><path d="M4 30h56" stroke="#96c86e" stroke-width="3" stroke-linecap="round"/></svg>`,
    compact: `<svg viewBox="0 0 64 40" width="64" height="40"><rect x="6" y="4" width="20" height="32" rx="2" fill="none" stroke="#5c6876" stroke-width="2.5"/><rect x="38" y="18" width="20" height="18" rx="2" fill="#96c86e"/></svg>`,
  };
  const cartes = Object.entries(OBJECTIFS).map(([k, o]) =>
    `<button class="carte${k === critere ? " choisie" : ""}" data-c="${k}">${icone[k]}<span>${o.titre}</span></button>`).join("");
  return `<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Aidez le robot à mieux marcher</title>
<style>
 :root{--fond:#0d1015;--ligne:#3a424c;--clair:#e8ebef;--gris:#9aa5b1;--gris2:#7b8794;--vert:#6a9a4a;--vertc:#96c86e}
 *{box-sizing:border-box} body{margin:0;background:var(--fond);color:var(--clair);font:16px/1.55 Inter,"Segoe UI",Arial,sans-serif}
 main{max-width:760px;margin:0 auto;padding:30px 20px 48px}
 .eti{font-size:11px;letter-spacing:2.5px;color:var(--gris2);text-transform:uppercase}
 h1{font-size:28px;line-height:1.2;margin:6px 0 10px} h2{font-size:20px;margin:26px 0 12px} p{color:var(--gris);margin:8px 0}
 .vert{color:var(--vertc)} b{color:var(--clair)}
 .cartes{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
 .carte{background:#141920;border:1px solid var(--ligne);color:var(--clair);font:inherit;font-weight:600;padding:18px 10px 16px;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:10px;text-align:center;transition:border-color .15s,background .15s}
 .carte:hover,.carte.choisie{border-color:var(--vert);background:#18211a}
 .ecran{display:none} .ecran.actif{display:block}
 canvas{width:100%;height:auto;display:block;border:1px solid var(--ligne)}
 .barre{height:8px;background:#1c222a;margin:14px 0 6px;border-radius:4px;overflow:hidden} .barre div{height:100%;width:0;background:var(--vert);transition:width .2s}
 .duel{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:14px}
 .duel div{border:1px solid var(--ligne);padding:10px 14px} .duel small{display:block;color:var(--gris2);font-size:12px;letter-spacing:1px;text-transform:uppercase}
 .duel strong{font-size:26px} .duel .lui strong{color:var(--vertc)}
 .verdict{border:1px solid var(--vert);border-left:5px solid var(--vert);padding:16px 18px;margin-top:6px;font-size:19px;line-height:1.4}
 .etapes{list-style:none;padding:0;margin:14px 0} .etapes li{display:flex;gap:12px;align-items:flex-start;padding:9px 0;border-bottom:1px solid #1c222a;color:var(--gris)}
 .etapes li i{flex:0 0 26px;height:26px;border-radius:50%;border:2px solid var(--ligne);font-style:normal;font-size:14px;display:flex;align-items:center;justify-content:center}
 .etapes li.ok{color:var(--clair)} .etapes li.ok i{background:var(--vert);border-color:var(--vert);color:var(--fond)}
 .etapes li.attente i{border-color:var(--vert);border-top-color:transparent;animation:tourne 1s linear infinite} @keyframes tourne{to{transform:rotate(360deg)}}
 button.action{background:var(--vert);color:var(--fond);border:0;padding:11px 20px;font:inherit;font-weight:700;cursor:pointer;margin-top:8px}
 .imgs{display:flex;border:1px solid var(--ligne);width:fit-content;max-width:100%;margin-top:8px} .imgs img{display:block;max-width:100%;height:auto}
 details{margin-top:26px;color:var(--gris2);font-size:14px} summary{cursor:pointer} td{padding:2px 14px 2px 0}
 small.note{color:var(--gris2);display:block;margin-top:10px}
 @media(max-width:600px){.cartes{grid-template-columns:1fr}.carte{flex-direction:row;justify-content:flex-start;text-align:left}h1{font-size:24px}}
</style></head><body><main>

<section class="ecran actif" id="e1">
 <div class="eti">Le robot qui apprend à marcher</div>
 <h1>Aidez le robot à <span class="vert">mieux marcher</span></h1>
 <p>Chaque jour, un ordinateur invente une jambe de robot au hasard, puis l'améliore petit à petit en essayant des variantes et en gardant les meilleures, comme l'évolution dans la nature.</p>
 <p>Vous pouvez l'aider&nbsp;: <b>votre ordinateur va l'entraîner pendant 15 secondes</b>. Si votre robot marche mieux, c'est lui qui apparaîtra dans la signature.</p>
 <h2>Que doit-il apprendre&nbsp;?</h2>
 <div class="cartes">${cartes}</div>
 <small class="note">Cliquez sur un choix pour lancer l'entraînement. Rien n'est installé, aucune donnée personnelle n'est enregistrée.</small>
</section>

<section class="ecran" id="e2">
 <div class="eti" id="sousTitre"></div>
 <h1 id="titreCourse">Entraînement en cours…</h1>
 <p id="texteCourse">En haut, le robot actuel de la signature. En bas, le vôtre : il change à chaque fois que votre ordinateur trouve mieux. Les deux moteurs tournent à la même vitesse.</p>
 <canvas id="c" width="1080" height="700"></canvas>
 <div class="barre"><div id="barre"></div></div>
 <small id="essais" style="color:var(--gris2)"></small>
 <div class="duel"><div><small id="lab1"></small><strong id="val1">–</strong></div><div class="lui"><small id="lab2"></small><strong id="val2">–</strong></div></div>
 <div id="resultat" style="display:none">
  <h2>Résultat</h2>
  <div class="verdict" id="verdict"></div>
  <ul class="etapes">
   <li class="ok"><i>✓</i><span>Votre ordinateur a entraîné le robot</span></li>
   <li id="s2" class="attente"><i></i><span>Le serveur vérifie le résultat…</span></li>
   <li id="s3"><i></i><span>Ajout au robot de la signature (dans quelques minutes)</span></li>
   <li id="s4"><i></i><span>Est-il devenu le meilleur&nbsp;?</span></li>
  </ul>
  <button class="action" onclick="location.href=location.pathname">Recommencer</button>
  <div id="direct" style="display:none"><h2>La signature en ce moment</h2>
   <div class="imgs"><img id="imgA" width="370" height="250" alt=""><img id="imgB" width="230" height="250" alt=""></div>
   <small class="note">Cette image se met à jour toute seule. Elle peut avoir une minute de retard.</small></div>
 </div>
 <details><summary>Détails techniques</summary><table id="tech"></table>
  <p>Algorithme génétique&nbsp;: 60 jambes à 8 barres (type Theo Jansen), 12 longueurs chacune. Le calcul a lieu dans votre navigateur&nbsp;; le serveur (Cloudflare Workers) refait la vérification, puis GitHub Actions ajoute la jambe à la population de la signature.</p></details>
</section>

<script>
const SIM = (${simulation.toString()})();
const OBJ = ${JSON.stringify(Object.fromEntries(Object.entries(OBJECTIFS).map(([k, o]) => [k, { titre: o.titre, court: o.court, unite: o.unite, plus: o.plus }])))};
const BRAVO = { pas: ${OBJECTIFS.pas.bravo.toString()}, plat: ${OBJECTIFS.plat.bravo.toString()}, compact: ${OBJECTIFS.compact.bravo.toString()} };
const IDX = ${JSON.stringify(IDX)}, TOTAL = 120, PERIODE = 110, LANE = 350;
const $ = (id) => document.getElementById(id), fmt = (x, d = 1) => x.toFixed(d).replace(".", ",");
let CRIT, pop, notes, poids, ref, refM, moi, moiM, gen = 0, angle = 0, cadre = null, monId = null;
const dist = [0, 0];

const valeur = (m) => CRIT === "pas" ? m.pas : CRIT === "plat" ? m.planeite : m.hauteur;
function gain(v, r) { const p = OBJ[CRIT].plus ? (v - r) / r : (r - v) / r; return Math.round(100 * p); }

document.querySelectorAll(".carte").forEach((b) => b.onclick = () => demarrer(b.dataset.c));

function sensAppui(g) {                                // sens de déplacement du pied quand il touche le sol
  const ys = [], xs = [];
  for (let n = 0; n < 72; n++) { const p = SIM.points(g, n * Math.PI / 36).P; xs.push(p[0]); ys.push(p[1]); }
  let debut = 0, mieux = Infinity;
  for (let s = 0; s < 72; s++) { let m = 0; for (let w = 0; w < 36; w++) m += ys[(s + w) % 72]; if (m < mieux) { mieux = m; debut = s; } }
  return Math.sign(xs[(debut + 35) % 72] - xs[debut]) || 1;
}
function boite(g) {
  let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity; const traj = [];
  for (let n = 0; n <= 72; n++) { const p = SIM.points(g, n * Math.PI / 36); traj.push(p.P);
    for (const k of "OABCDEFP") { x0 = Math.min(x0, p[k][0], -p[k][0]); x1 = Math.max(x1, p[k][0], -p[k][0]); y0 = Math.min(y0, p[k][1]); y1 = Math.max(y1, p[k][1]); } }
  return { x0, x1, y0, y1, traj, sens: sensAppui(g) };
}
function recadrer() {                                  // même échelle pour les deux robots : la taille se compare à l'œil
  const a = boite(ref), b = boite(moi), cv = $("c");
  const e = Math.min((cv.width - 120) / Math.max(a.x1 - a.x0, b.x1 - b.x0), (LANE - 110) / Math.max(a.y1 - a.y0, b.y1 - b.y0));
  cadre = { e, a, b };
}
function couloir(x, i, g, bt, titre, couleur) {
  const cv = $("c"), haut = i * LANE, yg = haut + LANE - 34, e = cadre.e;
  x.fillStyle = i ? "#10151b" : "#0d1015"; x.fillRect(0, haut, cv.width, LANE);
  x.font = "600 22px Inter,Segoe UI,Arial"; x.fillStyle = couleur; x.fillText(titre, 24, haut + 36);
  const d = (dist[i] / 10).toFixed(0) + " cm"; x.font = "700 26px Inter,Segoe UI,Arial"; x.fillStyle = "#e8ebef";
  x.fillText(d, cv.width - 24 - x.measureText(d).width, haut + 38);
  x.font = "500 15px Inter,Segoe UI,Arial"; x.fillStyle = "#7b8794"; const t = "distance parcourue"; x.fillText(t, cv.width - 24 - x.measureText(t).width, haut + 58);
  x.strokeStyle = "#9aa5b1"; x.lineWidth = 2; x.beginPath(); x.moveTo(16, yg); x.lineTo(cv.width - 16, yg); x.stroke();
  const dec = ((bt.sens * dist[i] * e) % 30 + 30) % 30;
  x.strokeStyle = "#3a424c"; for (let h = 16 + dec; h < cv.width - 4; h += 30) { x.beginPath(); x.moveTo(h, yg + 3); x.lineTo(h - 12, yg + 15); x.stroke(); }
  const ox = cv.width / 2 - e * (bt.x0 + bt.x1) / 2, oy = yg + e * bt.y0;
  const P = (p, s = 1) => [ox + e * p[0] * s, oy - e * p[1]], w = Math.max(5, 0.11 * e * SIM.M);
  const trait = (a, b, c, l) => { x.strokeStyle = c; x.lineWidth = l; x.lineCap = "round"; x.beginPath(); x.moveTo(...a); x.lineTo(...b); x.stroke(); };
  const rond = (p, r, c) => { x.fillStyle = c; x.beginPath(); x.arc(p[0], p[1], r, 0, 7); x.fill(); };
  for (const s of [-1, 1]) { x.strokeStyle = s < 0 ? "#28401f" : "#6a9a4a"; x.lineWidth = 2.5; x.beginPath();
    bt.traj.forEach((p, k) => { const q = P(p, s); k ? x.lineTo(...q) : x.moveTo(...q); }); x.stroke(); }
  const jambe = (t, s, fant) => {
    const p = SIM.points(g, t), q = {}; for (const k in p) if (k !== "ok") q[k] = P(p[k], s);
    const ac = fant ? "#465260" : "#c6ced7", acf = fant ? "#2a323c" : "#5c6876", pl = fant ? "#1a2028" : "#2c3642", plb = fant ? "#343c46" : "#788696";
    for (const tri of [["A", "B", "E"], ["D", "F", "P"]]) { x.fillStyle = pl; x.beginPath(); x.moveTo(...q[tri[0]]); x.lineTo(...q[tri[1]]); x.lineTo(...q[tri[2]]); x.closePath(); x.fill();
      for (let k = 0; k < 3; k++) trait(q[tri[k]], q[tri[(k + 1) % 3]], plb, w * 1.5); }
    for (const [a, b] of [["C", "B"], ["C", "D"], ["A", "D"], ["E", "F"], ["D", "F"]]) { trait(q[a], q[b], acf, 2 * w + 3); trait(q[a], q[b], ac, 2 * w); }
    for (const k of "ABCDEF") { rond(q[k], w * 0.75, acf); rond(q[k], w * 0.33, "#0d1015"); }
    rond(q.P, w * 1.3, fant ? "#28401f" : "#6a9a4a"); return q;
  };
  jambe(Math.PI - angle, -1, true);
  const q = jambe(angle, 1, false);
  trait(q.O, q.C, "#28401f", 2 * w + 3); trait(q.O, q.C, "#6a9a4a", 2 * w); rond(q.O, w * 0.9, "#6a9a4a");
}
function image() {
  const da = Math.PI / 30; angle += da;
  dist[0] += 2 * refM.pas * da / (2 * Math.PI); dist[1] += 2 * moiM.pas * da / (2 * Math.PI);   // 2 pas par tour (2 jambes)
  const x = $("c").getContext("2d");
  couloir(x, 0, ref, cadre.a, "ROBOT DE LA SIGNATURE", "#9aa5b1");
  couloir(x, 1, moi, cadre.b, "VOTRE ROBOT", "#96c86e");
  requestAnimationFrame(image);
}
function afficher() {
  const o = OBJ[CRIT], v = valeur(moiM), r = valeur(refM);
  $("lab1").textContent = o.court + " · signature"; $("lab2").textContent = o.court + " · votre robot";
  $("val1").textContent = fmt(r) + " " + o.unite; $("val2").textContent = fmt(v) + " " + o.unite;
  const g = gain(v, r); $("val2").textContent += g > 0 ? "  (+" + g + " %)" : "";
  $("tech").innerHTML = [["Longueur du pas", moiM.pas, refM.pas], ["Secousses (planéité au sol)", moiM.planeite, refM.planeite], ["Levée du pied", moiM.levee, refM.levee], ["Taille", moiM.hauteur, refM.hauteur]]
    .map((l) => "<tr><td>" + l[0] + "</td><td>" + fmt(l[1]) + " mm</td><td style='color:#7b8794'>signature " + fmt(l[2]) + " mm</td></tr>").join("");
}
async function demarrer(c) {
  CRIT = c; history.replaceState(null, "", "?c=" + c);
  $("e1").classList.remove("actif"); $("e2").classList.add("actif"); window.scrollTo(0, 0);
  $("sousTitre").textContent = "Objectif : " + OBJ[c].titre.toLowerCase();
  const d = await (await fetch("/marcheur/public")).json();
  const nRef = d.pop.map((g) => SIM.note(SIM.mesures(g), d.votes));
  ref = d.pop[nRef.indexOf(Math.max(...nRef))]; refM = SIM.mesures(ref);
  poids = [0.2, 0.2, 0.2]; poids[IDX[c]] = 0.6; pop = d.pop;
  evaluer(); recadrer(); afficher(); requestAnimationFrame(image);
  const pas = () => {
    pop = SIM.generation(pop, notes); const avant = moi; evaluer(); gen++;
    if (moi !== avant) { recadrer(); afficher(); }
    $("barre").style.width = (100 * gen / TOTAL) + "%";
    $("essais").textContent = (gen * 60).toLocaleString("fr-CH") + " variantes essayées";
    if (gen < TOTAL) setTimeout(pas, PERIODE); else envoyer();
  };
  setTimeout(pas, 800);
}
function evaluer() {
  notes = pop.map((g) => SIM.note(SIM.mesures(g), poids));
  const i = notes.indexOf(Math.max(...notes));
  if (pop[i] !== moi) { moi = pop[i]; moiM = SIM.mesures(moi); }
}
function etape(id, etat, texte) { const li = $(id); li.className = etat; li.querySelector("i").textContent = etat === "ok" ? "✓" : ""; li.querySelector("span").innerHTML = texte; }
async function envoyer() {
  $("titreCourse").textContent = "Entraînement terminé";
  $("texteCourse").textContent = "Regardez la différence entre les deux robots : même moteur, même vitesse.";
  $("resultat").style.display = "block";
  const g = gain(valeur(moiM), valeur(refM));
  $("verdict").innerHTML = g > 0 ? "<b class='vert'>Bravo&nbsp;!</b> Sur votre objectif, " + BRAVO[CRIT](g) + " que celui de la signature."
    : "Cette fois, votre robot n'a pas battu celui de la signature sur cet objectif. Il est quand même envoyé&nbsp;: il peut apporter de bonnes idées aux suivants.";
  const r = await fetch("/marcheur/contribution", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ genes: moi, critere: CRIT }) });
  const d = await r.json();
  if (!r.ok) { etape("s2", "", "Le serveur a refusé ce robot&nbsp;: " + d.erreur); return; }
  monId = d.id;
  const rang = d.rang === 1 ? "<b>le meilleur des " + d.taille + " robots</b> de la journée" : (d.rang <= 3 ? "<b>" + d.rang + "e sur " + d.taille + "</b> (sur le podium)" : d.rang + "e sur " + d.taille);
  etape("s2", "ok", "Vérifié par le serveur&nbsp;: votre robot est " + rang + ", tous critères confondus");
  if (d.plafond) { etape("s3", "", "Le nombre maximal de contributions du jour est atteint : celle-ci n'est pas ajoutée. Merci quand même !"); return; }
  etape("s3", "attente", "Ajout au robot de la signature… (quelques minutes)");
  $("direct").style.display = "block"; images(); suivre();
}
function images() { const t = Date.now().toString(36); $("imgA").src = "/marcheur.gif?t=" + t; $("imgB").src = "/marcheur.png?t=" + t; }
async function suivre() {
  const d = await (await fetch("/marcheur/public")).json();
  if (d.contrib_traite >= monId) {
    etape("s3", "ok", "Ajouté au robot de la signature");
    etape("s4", d.champion_contrib === monId ? "ok" : "",
      d.champion_contrib === monId ? "<b class='vert'>Oui&nbsp;! C'est maintenant votre robot qui marche dans la signature.</b>"
        : "Pas cette fois&nbsp;: un autre robot reste meilleur. Le vôtre fait maintenant partie de la famille et ses descendants pourront gagner.");
    images(); setTimeout(() => { images(); setTimeout(suivre, 60000); }, 60000);
  } else setTimeout(suivre, 15000);
}
const pre = new URLSearchParams(location.search).get("c");
if (pre && OBJ[pre]) document.querySelector(".carte[data-c=" + pre + "]").classList.add("choisie");
</script></body></html>`;
}

export default {
  async scheduled(event, env, ctx) {      // minuteur Cloudflare (voir « minuteur » plus haut)
    ctx.waitUntil(minuteur(env).then((m) => console.log("minuteur :", m), (e) => console.log("minuteur, erreur :", String(e))));
  },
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
