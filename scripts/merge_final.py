"""Fusion couverture + corps -> PDF final, avec normalisation A4 et metadonnees."""
from pypdf import PdfReader, PdfWriter

A4_W, A4_H = 595.28, 841.89

COVER = '/home/z/my-project/data/cover_rapport.pdf'
BODY = '/home/z/my-project/data/rapport_body.pdf'
OUT = '/home/z/my-project/download/rapport_backyard_worlds_analyse.pdf'


def normalize(page):
    box = page.mediabox
    w, h = float(box.width), float(box.height)
    if abs(w - A4_W) > 0.1 or abs(h - A4_H) > 0.1:
        page.scale_to(A4_W, A4_H)
    return page


writer = PdfWriter()
writer.add_page(normalize(PdfReader(COVER).pages[0]))
for p in PdfReader(BODY).pages:
    writer.add_page(normalize(p))
writer.add_metadata({
    '/Title': "Backyard Worlds : Planet 9 — Analyse des données publiques",
    '/Author': 'Alexis Lopez (analyse assistée Z.ai)',
    '/Creator': 'Z.ai',
    '/Subject': "Analyse des 3 006 candidates naines L et T (Schneider et al. 2026)",
})
with open(OUT, 'wb') as f:
    writer.write(f)
r = PdfReader(OUT)
print('OK :', OUT, '|', len(r.pages), 'pages')
