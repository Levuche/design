"""Draw the wordless hero pictures the Levuche emails use.

Each picture is 1200x400 (shown at 600x200), navy with an amber accent and a
white card that holds one simple drawing for the kind of email. No words in
the pictures: the email's heading says what it is about.

    python3 brand/email/html/heroes/make.py          # writes the .svg files
    node brand/email/html/heroes/render.js           # writes the .jpg files

Brand colours only: navy #24257A, navy-2 #33358F, amber #FFB627,
amber-soft #FFF4DC, ink #14154A, white.
"""

from pathlib import Path

HERE = Path(__file__).parent
NAVY, NAVY2, AMBER, SOFT, INK, WHITE = (
    "#24257A", "#33358F", "#FFB627", "#FFF4DC", "#14154A", "#FFFFFF")

# The Levuche bag glyph (from brand/logo/svg/levuche-icon.svg), drawn at 512.
BAG = (
    '<path d="M190 204 C190 140 322 140 322 204" fill="none" stroke="{c}" '
    'stroke-width="20" stroke-linecap="round"/>'
    '<path d="M170 190 H342 Q370 190 373 218 L384 342 Q387 384 345 384 H240 '
    'L176 432 L188 384 H167 Q125 384 128 342 L139 218 Q142 190 170 190 Z" '
    'fill="{c}"/>'
    '<path d="M204 290 L244 328 L310 254" fill="none" stroke="{k}" '
    'stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>')


def frame(drawing: str) -> str:
    dots = "".join(
        f'<circle cx="{x}" cy="{y}" r="3" fill="{WHITE}" fill-opacity="0.10"/>'
        for x in range(40, 1200, 48) for y in range(40, 400, 48)
        if not (330 < x < 870))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="400" viewBox="0 0 1200 400">
<defs>
  <radialGradient id="glow" cx="50%" cy="55%" r="60%">
    <stop offset="0" stop-color="{NAVY2}"/><stop offset="1" stop-color="{NAVY}"/>
  </radialGradient>
  <filter id="lift" x="-20%" y="-20%" width="140%" height="160%">
    <feDropShadow dx="0" dy="14" stdDeviation="18" flood-color="{INK}" flood-opacity="0.45"/>
  </filter>
</defs>
<rect width="1200" height="400" fill="url(#glow)"/>
{dots}
<circle cx="1090" cy="70" r="150" fill="none" stroke="{AMBER}" stroke-width="22" stroke-opacity="0.9"/>
<circle cx="110" cy="360" r="110" fill="{AMBER}" fill-opacity="0.16"/>
<circle cx="190" cy="92" r="10" fill="{AMBER}"/>
<circle cx="980" cy="330" r="7" fill="{AMBER}"/>
<path d="M1010 300 l10 -22 l10 22 l22 10 l-22 10 l-10 22 l-10 -22 l-22 -10 z" fill="{WHITE}" fill-opacity="0.85"/>
<path d="M232 250 l7 -15 l7 15 l15 7 l-15 7 l-7 15 l-7 -15 l-15 -7 z" fill="{WHITE}" fill-opacity="0.6"/>
<g filter="url(#lift)">
  <rect x="420" y="70" width="360" height="260" rx="36" fill="{WHITE}"/>
</g>
<g transform="translate(420 70)">{drawing}</g>
</svg>
'''


def bag(x, y, size, colour=AMBER, check=NAVY):
    s = size / 512
    return (f'<g transform="translate({x} {y}) scale({s})">'
            + BAG.format(c=colour, k=check) + '</g>')


# Each drawing sits inside the 360x260 white card.
DRAWINGS = {
    # Sign-in, codes, passwords, account changes.
    "security": f'''
<path d="M180 36 L268 70 V132 Q268 196 180 230 Q92 196 92 132 V70 Z" fill="{NAVY}"/>
<path d="M180 58 L248 84 V132 Q248 182 180 208 Z" fill="{NAVY2}"/>
<rect x="142" y="118" width="76" height="62" rx="12" fill="{AMBER}"/>
<path d="M156 118 V102 Q156 80 180 80 Q204 80 204 102 V118" fill="none" stroke="{AMBER}" stroke-width="12" stroke-linecap="round"/>
<circle cx="180" cy="143" r="9" fill="{NAVY}"/><rect x="176" y="146" width="8" height="18" rx="4" fill="{NAVY}"/>
''',
    # Welcome and the brand moments.
    "welcome": bag(50, -10, 260) + f'''
<circle cx="70" cy="70" r="9" fill="{AMBER}"/><circle cx="300" cy="190" r="12" fill="{SOFT}" stroke="{AMBER}" stroke-width="5"/>
<path d="M292 54 l7 -15 l7 15 l15 7 l-15 7 l-7 15 l-7 -15 l-15 -7 z" fill="{NAVY}"/>
<rect x="60" y="214" width="240" height="12" rx="6" fill="{SOFT}"/>
''',
    # Orders, receipts, items, returns, gifts.
    "orders": f'''
<rect x="66" y="40" width="150" height="190" rx="14" fill="{SOFT}" stroke="{NAVY}" stroke-width="6"/>
<rect x="88" y="68" width="106" height="12" rx="6" fill="{NAVY}"/>
<rect x="88" y="98" width="80" height="10" rx="5" fill="{NAVY}" fill-opacity="0.35"/>
<rect x="88" y="122" width="96" height="10" rx="5" fill="{NAVY}" fill-opacity="0.35"/>
<rect x="88" y="146" width="64" height="10" rx="5" fill="{NAVY}" fill-opacity="0.35"/>
<path d="M88 190 H194" stroke="{NAVY}" stroke-width="4" stroke-dasharray="8 8"/>
''' + bag(180, 70, 150),
    # Bookings and reminders.
    "bookings": f'''
<rect x="80" y="44" width="200" height="180" rx="18" fill="{WHITE}" stroke="{NAVY}" stroke-width="6"/>
<path d="M80 62 Q80 44 98 44 H262 Q280 44 280 62 V94 H80 Z" fill="{NAVY}"/>
<rect x="118" y="28" width="12" height="36" rx="6" fill="{AMBER}"/><rect x="230" y="28" width="12" height="36" rx="6" fill="{AMBER}"/>
''' + "".join(
        f'<rect x="{104 + c * 40}" y="{110 + r * 34}" width="24" height="20" rx="5" '
        f'fill="{AMBER if (r, c) == (1, 2) else NAVY}" fill-opacity="{1 if (r, c) == (1, 2) else 0.18}"/>'
        for r in range(3) for c in range(4)),
    # Payments, plans, billing, cards, refunds.
    "billing": f'''
<rect x="58" y="58" width="220" height="140" rx="18" fill="{NAVY}" transform="rotate(-8 168 128)"/>
<rect x="84" y="70" width="220" height="140" rx="18" fill="{NAVY2}"/>
<rect x="84" y="98" width="220" height="24" fill="{INK}"/>
<rect x="106" y="146" width="40" height="30" rx="6" fill="{AMBER}"/>
<rect x="160" y="152" width="100" height="10" rx="5" fill="{WHITE}" fill-opacity="0.7"/>
<rect x="160" y="170" width="60" height="10" rx="5" fill="{WHITE}" fill-opacity="0.4"/>
<circle cx="292" cy="62" r="30" fill="{AMBER}"/><path d="M279 62 L289 72 L306 52" fill="none" stroke="{NAVY}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
''',
    # Workspaces, invitations, roles.
    "team": f'''
<circle cx="120" cy="104" r="34" fill="{NAVY}" fill-opacity="0.25"/><path d="M62 206 Q62 150 120 150 Q178 150 178 206 Z" fill="{NAVY}" fill-opacity="0.25"/>
<circle cx="240" cy="104" r="34" fill="{NAVY}" fill-opacity="0.25"/><path d="M182 206 Q182 150 240 150 Q298 150 298 206 Z" fill="{NAVY}" fill-opacity="0.25"/>
<circle cx="180" cy="92" r="42" fill="{NAVY}"/><path d="M108 222 Q108 152 180 152 Q252 152 252 222 Z" fill="{NAVY}"/>
<circle cx="250" cy="196" r="26" fill="{AMBER}"/><path d="M250 184 V208 M238 196 H262" stroke="{NAVY}" stroke-width="7" stroke-linecap="round"/>
''',
    # Messages and conversations.
    "messages": f'''
<path d="M54 60 Q54 40 74 40 H226 Q246 40 246 60 V140 Q246 160 226 160 H118 L80 192 L88 160 H74 Q54 160 54 140 Z" fill="{NAVY}"/>
<rect x="80" y="74" width="130" height="12" rx="6" fill="{WHITE}" fill-opacity="0.85"/>
<rect x="80" y="104" width="90" height="12" rx="6" fill="{WHITE}" fill-opacity="0.5"/>
<path d="M150 120 Q150 104 166 104 H290 Q306 104 306 120 V184 Q306 200 290 200 H278 L284 226 L252 200 H166 Q150 200 150 184 Z" fill="{AMBER}"/>
<circle cx="196" cy="152" r="9" fill="{NAVY}"/><circle cx="228" cy="152" r="9" fill="{NAVY}"/><circle cx="260" cy="152" r="9" fill="{NAVY}"/>
''',
    # Credits, commissions, payouts, tiers.
    "earnings": f'''
<rect x="70" y="164" width="40" height="50" rx="8" fill="{NAVY}" fill-opacity="0.25"/>
<rect x="126" y="130" width="40" height="84" rx="8" fill="{NAVY}" fill-opacity="0.45"/>
<rect x="182" y="96" width="40" height="118" rx="8" fill="{NAVY}" fill-opacity="0.7"/>
<rect x="238" y="56" width="40" height="158" rx="8" fill="{NAVY}"/>
<path d="M76 140 L140 104 L196 74 L262 34" fill="none" stroke="{AMBER}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="262" cy="34" r="14" fill="{AMBER}"/>
<ellipse cx="96" cy="70" rx="38" ry="14" fill="{AMBER}"/><rect x="58" y="52" width="76" height="18" fill="{AMBER}"/><ellipse cx="96" cy="52" rx="38" ry="14" fill="{SOFT}" stroke="{AMBER}" stroke-width="5"/>
''',
}


def main():
    for name, drawing in DRAWINGS.items():
        (HERE / f"{name}.svg").write_text(frame(drawing))
        print("wrote", name)


if __name__ == "__main__":
    main()
