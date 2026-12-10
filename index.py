<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Para você, meu amor</title>
<style>
  html, body { margin: 0; height: 100%; background: #000; overflow: hidden; }
  body { font-family: "Georgia", "Noto Serif", serif; }
  #intro {
    position: fixed; inset: 0; display: flex; align-items: center; justify-content: center;
    padding: 24px; box-sizing: border-box; text-align: center; z-index: 2;
    color: #ff5a5f; font-size: clamp(22px, 5.5vw, 42px); letter-spacing: .04em;
    text-shadow: 0 0 8px rgba(255,60,70,.7), 0 0 24px rgba(255,40,60,.4);
    opacity: 0; animation: introIn 1.8s ease forwards;
  }
  #intro.out { animation: introOut 1.6s ease forwards; }
  #intro .h { color: #ff2038; display: inline-block; margin-right: .45em; font-size: .7em;
    animation: beat 1.2s ease-in-out infinite; }
  @keyframes introIn { to { opacity: 1; } }
  @keyframes introOut { from { opacity: 1; } to { opacity: 0; } }
  @keyframes beat { 0%,100% { transform: scale(1); } 50% { transform: scale(1.25); } }
  #c { position: fixed; inset: 0; width: 100%; height: 100%; display: block; }
  #c.beat { animation: pulse 3.2s ease-in-out infinite; }
  @keyframes pulse { 0%,100% { transform: scale(1); } 8% { transform: scale(1.012); } 16% { transform: scale(1); } 24% { transform: scale(1.008); } 32% { transform: scale(1); } }
  @media (prefers-reduced-motion: reduce) { #c.beat, #intro .h { animation: none; } }
</style>
</head>
<body>
<div id="intro"><span><span class="h">♥</span>Para você, meu amor</span></div>
<canvas id="c"></canvas>

<script>
(() => {
  const PHRASES = ["Eu te amo","I love you","Te amo","Je t'aime","Ti amo","Ich liebe dich",
    "愛してる","사랑해","我爱你","Я тебя люблю","Seni seviyorum","أحبك"];
  const COLORS = ["#ff1f3d","#ff3b30","#ff4d4d","#e8242f","#ff5a36","#ff6b3d","#ff7a45","#ff8c5a","#ff2f5b"];
  const FONT = '"Segoe UI","Noto Sans","Noto Sans CJK JP","Noto Sans KR","Noto Sans Arabic","Malgun Gothic","Meiryo","Arial",sans-serif';

  const cv = document.getElementById("c");
  const ctx = cv.getContext("2d");
  const layer = document.createElement("canvas");
  const lctx = layer.getContext("2d");

  const INTRO_MS = 4200;   // tempo da mensagem inicial
  const FADE_MS = 1600;    // fade-out da mensagem
  const TOTAL_MS = 26000;  // duração da formação do coração
  const WORD_MS = 900;     // tempo de aparição de cada palavra

  let items = [], W = 0, H = 0, dpr = 1, fs = 12;
  let startTime = null, committed = 0, finished = false;

  // Coração paramétrico clássico
  const hx = t => 16 * Math.pow(Math.sin(t), 3);
  const hy = t => 13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t);

  function build() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = innerWidth; H = innerHeight;
    for (const c of [cv, layer]) { c.width = W * dpr; c.height = H * dpr; }
    lctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const u = Math.min(W / 36, H / 33);
    fs = Math.max(8.5, Math.min(16, u * 0.62));
    const cx = W / 2, cy = H / 2 + 2.4 * u * 0.0 ;
    const midY = -2.6;
    const toScreen = (t) => ({ x: cx + hx(t) * u, y: cy - (hy(t) - midY) * u });

    // Meia-curva (lado direito) da ponta inferior (t=π) até a fenda superior (t=0)
    const N = 700, base = [];
    for (let i = 0; i <= N; i++) base.push(toScreen(Math.PI * (1 - i / N)));

    const spacing = fs * 1.75, R = 16 * u;
    lctx.font = ctx.font = `${fs}px ${FONT}`;
    const widths = PHRASES.map(p => ctx.measureText(p).width);
    const gap = fs * 1.0;

    items = [];
    let ringStart = 0, wi = 0;
    const rings = [];

    for (let r = 0; ; r++) {
      const s = 1 - (r * spacing) / (R * 0.97);
      if (s < 0.1) break;
      const pts = base.map(p => ({ x: cx + (p.x - cx) * s, y: cy + (p.y - cy) * s }));
      const cum = [0];
      for (let i = 1; i < pts.length; i++)
        cum.push(cum[i - 1] + Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y));
      const L = cum[cum.length - 1];
      if (L < fs * 3) break;
      rings.push({ pts, cum, L, s });
    }
    const totalLen = rings.reduce((a, r) => a + r.L, 0);

    const at = (ring, d) => {
      const { pts, cum } = ring;
      let lo = 0, hi = cum.length - 1;
      while (hi - lo > 1) { const m = (lo + hi) >> 1; if (cum[m] < d) lo = m; else hi = m; }
      const f = (d - cum[lo]) / ((cum[hi] - cum[lo]) || 1);
      return { x: pts[lo].x + (pts[hi].x - pts[lo].x) * f, y: pts[lo].y + (pts[hi].y - pts[lo].y) * f,
        a: Math.atan2(pts[hi].y - pts[lo].y, pts[hi].x - pts[lo].x) };
    };

    for (const ring of rings) {
      const dur = (ring.L / totalLen) * (TOTAL_MS - WORD_MS);
      let cursor = fs * 0.4;
      while (true) {
        const k = wi % PHRASES.length, w = widths[k];
        if (cursor + w > ring.L - fs * 0.2) break;
        const mid = cursor + w / 2;
        const p = at(ring, mid);
        const color = COLORS[(wi * 7 + items.length) % COLORS.length];
        const delay = ringStart + (mid / ring.L) * dur;
        // lado direito
        let a = p.a; if (Math.cos(a) < 0) a += Math.PI;
        items.push({ text: PHRASES[k], x: p.x, y: p.y, a, color, t: delay });
        // lado esquerdo (espelhado)
        if (Math.abs(p.x - cx) > fs * 0.6) {
          let b = Math.PI - p.a; if (Math.cos(b) < 0) b += Math.PI;
          items.push({ text: PHRASES[k], x: 2 * cx - p.x, y: p.y, a: b, color, t: delay });
        }
        cursor += w + gap; wi++;
      }
      ringStart += dur;
    }
    items.sort((a, b) => a.t - b.t);
    committed = 0;
    lctx.clearRect(0, 0, W, H);
  }

  function drawWord(c, it, alpha, scale) {
    c.save();
    c.translate(it.x, it.y);
    c.rotate(it.a);
    c.scale(scale, scale);
    c.globalAlpha = alpha;
    c.font = `${fs}px ${FONT}`;
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.shadowColor = it.color;
    c.shadowBlur = 6;
    c.fillStyle = it.color;
    c.fillText(it.text, 0, 0);
    c.restore();
  }

  function frame(now) {
    if (startTime === null) return requestAnimationFrame(frame);
    const e = now - startTime;
    ctx.clearRect(0, 0, W, H);
    ctx.drawImage(layer, 0, 0, W, H);

    // palavras já concluídas passam para a camada fixa
    while (committed < items.length && e - items[committed].t >= WORD_MS) {
      drawWord(lctx, items[committed], 1, 1);
      committed++;
    }
    // palavras em aparição
    for (let i = committed; i < items.length; i++) {
      const it = items[i], p = (e - it.t) / WORD_MS;
      if (p < 0) { if (e - it.t < -WORD_MS * 4) break; continue; }
      const k = Math.min(1, p), ease = 1 - Math.pow(1 - k, 3);
      // brilho mais forte no instante em que surge
      const glow = 1 + (1 - k) * 1.6;
      ctx.save();
      ctx.shadowBlur = 0;
      drawWord(ctx, it, ease, 0.7 + 0.3 * ease);
      if (k < 1) {
        ctx.globalCompositeOperation = "lighter";
        ctx.globalAlpha = 1;
        const c2 = { ...it };
        drawWord(ctx, c2, (1 - k) * 0.5 * glow / 2.6, 0.7 + 0.3 * ease);
      }
      ctx.restore();
    }
    if (!finished && committed >= items.length) {
      finished = true;
      cv.classList.add("beat");
    }
    requestAnimationFrame(frame);
  }

  function begin() {
    startTime = performance.now();
  }

  // Intro
  const intro = document.getElementById("intro");
  build();
  requestAnimationFrame(frame);
  setTimeout(() => intro.classList.add("out"), INTRO_MS);
  setTimeout(() => { intro.style.display = "none"; begin(); }, INTRO_MS + FADE_MS);

  // Redimensionamento: refaz o desenho já completo
  let rt;
  addEventListener("resize", () => {
    clearTimeout(rt);
    rt = setTimeout(() => {
      const wasRunning = startTime !== null;
      const elapsed = wasRunning ? performance.now() - startTime : 0;
      build();
      if (wasRunning) startTime = performance.now() - elapsed;
    }, 200);
  });
})();
</script>
</body>
</html>
