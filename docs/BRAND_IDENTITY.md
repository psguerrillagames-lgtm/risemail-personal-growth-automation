# RiseMail Signature Brand Identity

RiseMail uses a **permanent, reusable visual identity** across every Daily Rise and Weekly Growth email and web preview.

## 1. Mascot — Risi

- **Character:** Cute, friendly orange red-panda character with fluffy cream ears/cheeks, expressive dark eyes, warm smile, and a **glowing golden star** (or star-sealed envelope).
- **Consistency Rule:** Risi's proportions, orange-and-cream coat, warm expression, and glowing golden star never change. Do **not** regenerate new random mascot artwork per email.
- **Reusable Master Assets:**
  - `assets/brand/risi_static.png` — Static fallback for every email client.
  - `assets/brand/risi_sleeping.png` — Optional cozy footer cameo.
  - `assets/ambient/risi_*.gif` — Pre-rendered, lightweight looping GIFs combining the exact same Risi mascot with each swappable ambient atmosphere.

## 2. Logo System

- **Symbol (`assets/brand/risemail_icon.svg` & `.png`):** Rounded twilight-violet envelope with a rising golden 4-point star emerging from the flap — recognizable even without text.
- **Full Lockup (`assets/brand/risemail_logo.svg`):** Symbol + bold **RiseMail** wordmark (`Rise` in white, `Mail` in soft lavender `#c4b5fd`) + tagline *"Your daily dose of growth"*.
- **Placement:** Displayed at the top-left of every Daily Rise and Weekly Growth email, paired with the top-right pill badge (`★ Daily Rise` / `★ Weekly Growth`) and echoed in the footer.

## 3. Swappable Ambient Animation System

Ambient effects change the *atmosphere* around Risi without changing the brand identity (`src/risemail/brand_theme.py`):

| Theme Key | Atmosphere | Accent | Gmail Asset |
| :--- | :--- | :--- | :--- |
| `floating_stars` | Twinkling & drifting golden stars | `#fde047` | `assets/ambient/risi_floating_stars.gif` |
| `snowfall` | Soft falling winter snowflakes | `#e0f2fe` | `assets/ambient/risi_snowfall.gif` |
| `rain_droplets` | Cozy diagonal rain streaks | `#67e8f9` | `assets/ambient/risi_rain_droplets.gif` |
| `sunshine_sparkles` | Warm golden shimmer motes | `#fde047` | `assets/ambient/risi_sunshine_sparkles.gif` |
| `spring_petals` | Gentle drifting pastel petals | `#f9a8d4` | `assets/ambient/risi_spring_petals.gif` |

## 4. Email vs. Web Preview

- **Gmail-Compatible Emails:** Use optimized looping animated GIFs (`assets/ambient/risi_*.gif`) + PNG logo (`assets/brand/risemail_icon.png`) + `risi_static.png` fallback because Gmail strips JavaScript and most CSS `@keyframes`.
- **Web Preview (`src/risemail/web_preview.py`):** Layers richer CSS/HTML5 Canvas particle effects on top of the same Risi identity with a live theme switcher.

## 5. Regenerating Reusable Assets

Run once whenever you intentionally update master brand artwork:

```powershell
.venv\Scripts\python.exe scripts/build_brand_assets.py
```
