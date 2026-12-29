# PayProof Design System

Midnight Blue + Electric Blue, modern and attractive. Define the palette once as CSS variables and matching Flutter tokens.

## Palette

--primary #2563EB
--primary-hover #1D4ED8
--accent #60A5FA
--navy #101828
--slate-dark #17212F
--sidebar #111C2E
--bg #F1F5F9
--card #FFFFFF
--border #E2E8F0
--text #101828
--text-2 #64748B
--success #16A34A
--warning #D97706
--danger #DC5252
--primary-bg #DBEAFE
--success-bg #DCFCE7
--warning-bg #FEF3C7
--danger-bg #FEE2E2
--success-text #166534
--warning-text #92400E
--danger-text #991B1B
--sandbox-accent #4338CA
--sandbox-container #E0E7FF

## Typography

- Inter (bundled)
- Scale: 32/40 (display), 24/32 (h1), 20/28 (h2), 15-16/24 (body), 13-14/20 (small), 12/16 (caption)
- Indian rupee grouping (12,34,567.00)
- Masked accounts "XXXX 1234"
- 8-pt grid, cards white with 1px border, 14px radius and soft shadow
- Inputs 10px radius with visible focus ring
- One icon set with one stroke weight
- 150-250 ms transitions that respect reduced motion
- No neon, glassmorphism or confetti

## Dark Theme

- Derived from navy, slate-dark and sidebar
- Primary values on bare :root, dark blocks redefine tokens
- color-scheme: dark on dark blocks

## Allowed Additions

- primary-bg #DBEAFE, success-bg #DCFCE7, warning-bg #FEF3C7, danger-bg #FEE2E2
- success-text #166534, warning-text #92400E, danger-text #991B1B
- sandbox accent #4338CA (container #E0E7FF)

## Rules

- Raw success/warning/danger colours only for icons, borders, chart series and badge dots
- Small text uses the "-text" shade on the "-bg" tint
- Accent #60A5FA only on dark surfaces
- Verdicts always show colour + icon + word ("Safe", "Be careful", "Do not pay")
- Automated test checks WCAG AA contrast (4.5:1 body, 3:1 large and UI) for every token pair