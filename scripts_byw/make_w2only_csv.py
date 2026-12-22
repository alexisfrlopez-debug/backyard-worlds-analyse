"""Table 2 du papier Schneider+2026 : 28 sources W2-only (candidates Y potentielles).

Valeurs transcrites depuis tab:w2s de main.tex. Validation : 28 lignes,
coherence W1-W2 = W1_limite - W2.
"""
import pandas as pd

ROWS = [
    ('J002032.37+872303.7', 20.028, 16.723, 0.082, 3.305, False),
    ('J002622.96-163129.7', 19.609, 16.349, 0.092, 3.260, False),
    ('J010951.45+061301.3', 19.600, 16.070, 0.092, 3.530, True),
    ('J011840.00-385342.5', 19.874, 16.312, 0.073, 3.562, True),
    ('J014622.57+040639.2', 19.088, 16.279, 0.087, 2.809, True),
    ('J024615.03-462648.5', 19.933, 16.590, 0.087, 3.343, False),
    ('J031917.56+522109.2', 19.356, 16.333, 0.105, 3.023, False),
    ('J031957.40+121222.7', 19.508, 16.173, 0.087, 3.335, False),
    ('J040434.09+252747.0', 19.201, 16.126, 0.076, 3.075, True),
    ('J045533.14+024658.8', 19.314, 16.606, 0.113, 2.708, False),
    ('J065229.89-595729.9', 19.549, 16.758, 0.070, 2.791, True),
    ('J095307.80+171807.1', 19.580, 16.301, 0.086, 3.279, False),
    ('J102420.32-045647.7', 19.593, 16.321, 0.100, 3.272, False),
    ('J112404.78+264109.3', 19.650, 16.400, 0.087, 3.250, False),
    ('J130529.87+754856.7', 20.067, 16.758, 0.087, 3.309, False),
    ('J133303.32+195354.2', 19.246, 16.407, 0.088, 2.839, False),
    ('J135606.62+262609.1', 19.179, 16.705, 0.110, 2.474, True),
    ('J141727.53-021328.8', 19.367, 16.140, 0.079, 3.227, False),
    ('J162509.38-102829.6', 18.438, 15.638, 0.069, 2.800, False),
    ('J165935.77+753821.4', 19.917, 16.680, 0.078, 3.237, True),
    ('J180008.29-472225.2', 18.815, 15.888, 0.058, 2.927, False),
    ('J181011.19+654319.0', 20.543, 16.924, 0.037, 3.619, False),
    ('J194046.45+804155.2', 19.942, 16.311, 0.055, 3.631, False),
    ('J194325.28-212243.1', 19.344, 16.230, 0.097, 3.114, False),
    ('J195303.00+770413.4', 20.021, 16.649, 0.072, 3.372, False),
    ('J205435.40+582143.6', 19.933, 16.837, 0.101, 3.096, False),
    ('J232053.14-820932.7', 19.343, 16.663, 0.082, 2.680, False),
    ('J232218.67-790754.9', 19.963, 16.744, 0.087, 3.219, False),
]

df = pd.DataFrame(ROWS, columns=[
    'nom_catwise', 'W1_limite_mag', 'W2_mag', 'e_W2_mag',
    'couleur_W1_W2_limite_mag', 'faible_mouvement'])
assert len(df) == 28, f'Attendu 28 lignes, obtenu {len(df)}'
df['W1_limite_mag'] = '>' + df['W1_limite_mag'].astype(str)
df['couleur_W1_W2_limite_mag'] = '>' + df['couleur_W1_W2_limite_mag'].astype(str)
df['faible_mouvement'] = df['faible_mouvement'].map({True: 'oui', False: 'non'})

out = '/home/z/my-project/download/donnees/byw_w2_only_candidates_Y_2026.csv'
df.to_csv(out, index=False, encoding='utf-8-sig')
print(f'OK: {out} ({len(df)} lignes)')
print(df.head(3).to_string(index=False))
print('Nb faible_mouvement=oui:', (df.fabile_mouvement == 'oui').sum()
      if 'fabile_mouvement' in df else (df.faible_mouvement == 'oui').sum())
