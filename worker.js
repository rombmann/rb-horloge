// Signature RB-26 — Romain Bachmann
// Sert l'image de la montre (/m.gif) et l'heure numérique (/d.png)
// correspondant à l'heure suisse au moment où le mail est ouvert.

// ⚠️ Remplace rombmann par ton nom d'utilisateur GitHub :
const DEPOT = "https://raw.githubusercontent.com/rombmann/rb-horloge/main";

export default {
  async fetch(request) {
    const url = new URL(request.url);

    // Heure actuelle en Suisse (gère automatiquement l'heure d'été/hiver)
    const parts = Object.fromEntries(
      new Intl.DateTimeFormat("fr-CH", {
        timeZone: "Europe/Zurich",
        hour: "2-digit",
        minute: "2-digit",
        hourCycle: "h23",
      })
        .formatToParts(new Date())
        .map((p) => [p.type, p.value])
    );
    const h = parseInt(parts.hour, 10) % 24;
    const m = parts.minute.padStart(2, "0");

    let chemin, type;
    if (url.pathname.startsWith("/m")) {
      chemin = `/m/${String(h % 12).padStart(2, "0")}${m}.gif`; // aiguilles (12 h)
      type = "image/gif";
    } else if (url.pathname.startsWith("/d")) {
      chemin = `/d/${String(h).padStart(2, "0")}${m}.png`; // affichage numérique (24 h)
      type = "image/png";
    } else {
      return new Response("Signature RB-26 – Romain Bachmann", {
        headers: { "Content-Type": "text/plain; charset=utf-8" },
      });
    }

    // Les images elles-mêmes ne changent jamais : Cloudflare les garde en cache 7 jours
    const reponse = await fetch(DEPOT + chemin, {
      cf: { cacheTtl: 604800, cacheEverything: true },
    });
    if (!reponse.ok) {
      return new Response("Image introuvable : " + chemin, { status: 404 });
    }

    // …mais on interdit aux messageries de garder l'image : elle doit être redemandée à chaque ouverture
    return new Response(reponse.body, {
      headers: {
        "Content-Type": type,
        "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
        Pragma: "no-cache",
        Expires: "0",
      },
    });
  },
};
