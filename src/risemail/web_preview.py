"""Interactive web preview generator with richer HTML5 Canvas ambient particles."""

from __future__ import annotations

import json
from pathlib import Path

from risemail.brand_theme import AMBIENT_THEMES
from risemail.config import load_config
from risemail.quote_manager import load_quotes
from risemail.scheduler import format_date_label


def build_web_preview(output_path: Path) -> Path:
    """Write a standalone HTML preview showcasing Risi + all 5 ambient particle themes."""
    config = load_config()
    quote = load_quotes(config.daily_quotes_path)[1]
    date_label = format_date_label(config.timezone)

    themes_json = json.dumps(
        {
            key: {
                "name": t.display_name,
                "bg": t.background_hex,
                "accent": t.accent_hex,
                "secondary": t.secondary_hex,
            }
            for key, t in AMBIENT_THEMES.items()
        }
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>RiseMail Brand Preview &bull; Risi</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      min-height: 100vh;
      font-family: "Segoe UI", Arial, sans-serif;
      color: #f8fafc;
      background: #0c0a20;
      overflow-x: hidden;
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 24px 14px 48px;
    }}
    canvas#ambient {{
      position: fixed;
      inset: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
      z-index: 0;
    }}
    .controls, .card {{ position: relative; z-index: 1; }}
    .controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 18px;
      justify-content: center;
    }}
    button {{
      border: 1px solid rgba(196, 181, 253, 0.35);
      background: rgba(24, 20, 58, 0.8);
      color: #f8fafc;
      padding: 8px 14px;
      border-radius: 999px;
      cursor: pointer;
      font-weight: 600;
      transition: transform 0.15s ease, border-color 0.15s ease;
    }}
    button:hover {{ transform: translateY(-1px); border-color: #fde047; }}
    button.active {{ border-color: #fde047; color: #fde047; }}
    .card {{
      width: 100%;
      max-width: 560px;
      background: linear-gradient(180deg, rgba(18,14,46,0.92), rgba(31,23,77,0.92), rgba(21,18,54,0.92));
      border: 1px solid rgba(196,181,253,0.3);
      border-radius: 26px;
      padding: 26px;
      box-shadow: 0 24px 60px rgba(0,0,0,0.55);
      backdrop-filter: blur(8px);
    }}
    .header {{ display: flex; justify-content: space-between; align-items: center; }}
    .brand {{ display: flex; align-items: center; gap: 10px; }}
    .brand img {{ width: 38px; height: 38px; }}
    .badge {{
      border: 1px solid #fde047;
      border-radius: 999px;
      padding: 5px 14px;
      color: #fde047;
      font-size: 12px;
      font-weight: 700;
    }}
    .hero {{ text-align: center; margin: 16px 0 20px; }}
    .hero h1 {{ margin: 0; font-size: 32px; }}
    .hero h1 span {{ color: #c4b5fd; }}
    .hero img {{
      width: 196px;
      height: 196px;
      border-radius: 28px;
      margin-top: 14px;
      border: 2px solid rgba(255,255,255,0.22);
      box-shadow: 0 14px 36px rgba(253,224,71,0.22);
    }}
    .glass {{
      background: rgba(15,12,41,0.68);
      border: 1px solid rgba(196,181,253,0.24);
      border-radius: 16px;
      padding: 18px 20px;
      margin-bottom: 14px;
    }}
    .quote {{ text-align: center; font-size: 20px; font-style: italic; line-height: 1.5; }}
    .footer {{ text-align: center; font-size: 12px; color: #cbd5e1; margin-top: 10px; }}
  </style>
</head>
<body>
  <canvas id="ambient"></canvas>
  <div class="controls" id="controls"></div>
  <main class="card">
    <div class="header">
      <div class="brand">
        <img src="../assets/brand/risemail_icon.png" alt="RiseMail logo" />
        <div>
          <div style="font-size:20px;font-weight:800;">Rise<span style="color:#c4b5fd;">Mail</span></div>
          <div style="font-size:11px;color:#cbd5e1;">Your daily dose of growth</div>
        </div>
      </div>
      <div style="text-align:right;">
        <span class="badge">&#9733; Daily Rise</span>
        <div style="font-size:11px;color:#cbd5e1;margin-top:5px;">{date_label}</div>
      </div>
    </div>
    <div class="hero">
      <h1>Good <span>Morning</span> &#10022;</h1>
      <p style="color:#e2e8f0;margin:6px 0 0;">Meet <strong>Risi</strong> &mdash; keep going, you&rsquo;re doing great!</p>
      <img id="risi-img" src="../assets/ambient/risi_floating_stars.gif" alt="Risi mascot" />
    </div>
    <div class="glass quote">
      &ldquo;{quote.quote}&rdquo;
      <div style="font-size:13px;font-style:normal;color:#cbd5e1;margin-top:10px;">&mdash; {quote.author}</div>
    </div>
    <div class="glass">
      <strong style="color:#fde047;">&#128161; A thought to carry</strong>
      <p style="margin:6px 0 0;color:#e2e8f0;line-height:1.6;">{quote.explanation}</p>
    </div>
    <div class="glass">
      <strong style="color:#c4b5fd;">&#128640; Today&rsquo;s Little Mission</strong>
      <p style="margin:6px 0 0;color:#f1f5f9;line-height:1.6;">{quote.action}</p>
    </div>
    <div class="footer">Small steps. Consistent growth. &#10024; | <strong>RiseMail</strong></div>
  </main>

  <script>
    const THEMES = {themes_json};
    let activeTheme = "floating_stars";
    const controls = document.getElementById("controls");
    const risiImg = document.getElementById("risi-img");

    Object.entries(THEMES).forEach(([key, info]) => {{
      const btn = document.createElement("button");
      btn.textContent = info.name;
      btn.className = key === activeTheme ? "active" : "";
      btn.onclick = () => {{
        activeTheme = key;
        document.body.style.background = info.bg;
        risiImg.src = `../assets/ambient/risi_${{key}}.gif`;
        document.querySelectorAll("button").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
      }};
      controls.appendChild(btn);
    }});

    const canvas = document.getElementById("ambient");
    const ctx = canvas.getContext("2d");
    let w = 0, h = 0;
    const resize = () => {{ w = canvas.width = window.innerWidth; h = canvas.height = window.innerHeight; }};
    window.addEventListener("resize", resize);
    resize();

    const particles = Array.from({{ length: 48 }}, () => ({{
      x: Math.random() * w,
      y: Math.random() * h,
      r: 2 + Math.random() * 4,
      v: 0.4 + Math.random() * 1.4,
      p: Math.random() * Math.PI * 2
    }}));

    function draw() {{
      ctx.clearRect(0, 0, w, h);
      const t = Date.now() / 1000;
      for (const pt of particles) {{
        if (activeTheme === "rain_droplets") {{
          pt.y = (pt.y + pt.v * 6) % (h + 20);
          pt.x = (pt.x + 1.2) % (w + 20);
          ctx.strokeStyle = "rgba(125,211,252,0.45)";
          ctx.lineWidth = 1.5;
          ctx.beginPath();
          ctx.moveTo(pt.x, pt.y);
          ctx.lineTo(pt.x + 3, pt.y + 18);
          ctx.stroke();
        }} else if (activeTheme === "snowfall") {{
          pt.y = (pt.y + pt.v) % (h + 10);
          pt.x = (pt.x + Math.sin(t + pt.p) * 0.5 + w) % w;
          ctx.fillStyle = "rgba(224,242,254,0.75)";
          ctx.beginPath();
          ctx.arc(pt.x, pt.y, pt.r * 0.75, 0, Math.PI * 2);
          ctx.fill();
        }} else if (activeTheme === "spring_petals") {{
          pt.y = (pt.y + pt.v * 0.9) % (h + 10);
          pt.x = (pt.x + Math.sin(t + pt.p) * 1.1 + w) % w;
          ctx.fillStyle = "rgba(249,168,212,0.72)";
          ctx.beginPath();
          ctx.ellipse(pt.x, pt.y, pt.r * 1.2, pt.r * 0.65, t + pt.p, 0, Math.PI * 2);
          ctx.fill();
        }} else {{
          const pulse = 0.35 + 0.65 * Math.sin(t * 2 + pt.p);
          if (activeTheme === "sunshine_sparkles") pt.y = (pt.y - pt.v * 0.5 + h) % h;
          ctx.fillStyle = `rgba(254,240,138,${{Math.max(0.1, pulse)}})`;
          ctx.beginPath();
          ctx.arc(pt.x, pt.y, pt.r * 0.6, 0, Math.PI * 2);
          ctx.fill();
        }}
      }}
      requestAnimationFrame(draw);
    }}
    draw();
  </script>
</body>
</html>
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
    return output_path


if __name__ == "__main__":
    out = build_web_preview(Path("preview/risemail_preview.html"))
    print(f"Web preview generated at {out}")
