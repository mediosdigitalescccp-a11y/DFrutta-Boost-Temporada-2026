# Genera datos.js a partir de la hoja "Data DFrutta Boost Temporada 2026".
# Uso: python3 datos/build_data.py   (lee datos/fb.json = Data_FB_Ads y datos/tt.json = Data_TikTok_Ads)
# El bloque Global DFRUTTA_GLOBAL_META_ADS no se usa: Facebook e Instagram salen de sus bloques por conjunto (segmento).
import json, os
D0 = os.path.dirname(os.path.abspath(__file__))
fb = json.load(open(os.path.join(D0, 'fb.json'), encoding='utf-8')); tt = json.load(open(os.path.join(D0, 'tt.json'), encoding='utf-8'))
N = lambda x: float(str(x).replace(',', '').replace('%', '') or 0)
g = lambda r, i: r[i].strip() if i < len(r) else ''
SEG = lambda s: 'S1' if 'SEGMENTO1' in s else ('S2' if 'SEGMENTO2' in s else s)
REG = {'Región Autónoma del Atlántico Norte': 'RACCN', 'Región Autónoma del Atlántico Sur': 'RACCS', 'Unknown': 'Desconocido'}
reg = lambda x: REG.get(x, x.replace(' Department', ''))
GEN = {'female': 'Mujer', 'male': 'Hombre', 'unknown': 'Desconocido'}
h = fb[0]
def plat(key):
    s = h.index(next(x for x in h if x.endswith('DFRUTTA_%s_META_ADS' % key) and x.startswith('Global')))
    c = h.index(next(x for x in h if x.endswith('DFRUTTA_Behaviour_%s_META_ADS' % key)))
    d = h.index(next(x for x in h if x.endswith('DFRUTTA_DEM_%s' % key)))
    dia, tot = [], None
    for r in fb[1:]:
        if g(r, s + 1)[:2] != '20': continue
        dia.append(dict(fecha=g(r, s + 1), seg=SEG(g(r, s + 3)), alcance=int(N(g(r, s + 4))), impresiones=int(N(g(r, s + 5))), interacciones=int(N(g(r, s + 6))),
                        reproducciones=int(N(g(r, s + 9))), costo=N(g(r, s + 10)), thruplay=int(N(g(r, s + 11)))))
        if g(r, s + 12): tot = dict(frecuencia=N(g(r, s + 12)), cpm=N(g(r, s + 13)), alcance=int(N(g(r, s + 14))))
    cre = []
    for r in fb[1:]:
        if g(r, c + 1)[:2] != '20': continue
        url = g(r, c + 3); img = url.split('?')[0].split('/')[-1].split('_')[0]
        cre.append(dict(fecha=g(r, c + 1), seg=SEG(g(r, c + 2)), img=img, anuncio=g(r, c + 4), alcance=int(N(g(r, c + 5))), impresiones=int(N(g(r, c + 6))), interacciones=int(N(g(r, c + 7)))))
    gen = [dict(seg=GEN.get(g(r, d + 1), g(r, d + 1)), conjunto=SEG(g(r, d + 2)), v=int(N(g(r, d + 3)))) for r in fb[1:] if g(r, d + 1)]
    ORD = ['18-24', '25-34', '35-44', '45-54', '55-64', '65+']
    edad = sorted([dict(seg=g(r, d + 5), v=int(N(g(r, d + 6)))) for r in fb[1:] if g(r, d + 5) and g(r, d + 5) in ORD], key=lambda e: ORD.index(e['seg']))
    region = [dict(seg=reg(g(r, d + 8)), v=int(N(g(r, d + 9)))) for r in fb[1:] if g(r, d + 8) and g(r, d + 8) != 'Unknown']
    dia.sort(key=lambda x: (x['fecha'], x['seg'])); cre.sort(key=lambda x: (x['fecha'], x['seg']))
    return dict(**tot, diario=dia, creativos=cre, genero=gen, edad=edad, region=region)
th = tt[0]
gi, vi, ai, ri = 1, th.index(next(x for x in th if 'Videos' in x)), th.index('Age'), th.index('Departamento')
fec = lambda s: '-'.join(reversed(s.split('/'))) if '/' in s else s
tdia = [dict(fecha=fec(g(r, gi)), views=int(N(g(r, gi + 1))), perfil=int(N(g(r, gi + 2))), seguidores=int(N(g(r, gi + 3))), costo=N(g(r, gi + 4))) for r in tt[1:] if g(r, gi)]
tvid = [dict(fecha=fec(g(r, vi + 1)), link=g(r, vi + 2), views=int(N(g(r, vi + 3))), costo=N(g(r, vi + 4)), likes=int(N(g(r, vi + 5)))) for r in tt[1:] if g(r, vi + 1)]
tedad = [dict(seg=g(r, ai).replace('_', '-'), v=N(g(r, ai + 1)) / 100) for r in tt[1:] if g(r, ai)]
treg = [dict(seg=g(r, ri), v=N(g(r, ri + 1)) / 100) for r in tt[1:] if g(r, ri)]
data = dict(fb=plat('FB'), ig=plat('IG'), tiktok=dict(diario=tdia, videos=tvid, edad=tedad, region=treg))
fechas = [x['fecha'] for p in ('fb', 'ig') for x in data[p]['diario']] + [x['fecha'] for x in tdia]
data['actualizado'] = max(fechas)
open(os.path.join(D0, '..', 'datos.js'), 'w', encoding='utf-8').write('window.DF = ' + json.dumps(data, ensure_ascii=False) + ';\n')
for p in ('fb', 'ig'):
    x = data[p]; print(p, x['alcance'], x['frecuencia'], x['cpm'], len(x['diario']), sum(d['impresiones'] for d in x['diario']), sum(d['impresiones'] for d in x['creativos']), sum(d['costo'] for d in x['diario']))
print('tt', tdia, tvid, tedad, treg, data['actualizado'])
