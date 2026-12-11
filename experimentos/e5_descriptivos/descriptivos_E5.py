# -*- coding: utf-8 -*-
"""Descriptivos y figura de la prueba reservada E5. Solo lee los registros por episodio ya guardados
(04_Simulacion_CartPole/salidas_v14f/campanas/D/D_episodios.csv); no simula ni modifica la carpeta congelada.
Uso: python descriptivos_E5.py
"""
import json, pathlib, hashlib
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

A = pathlib.Path(__file__).resolve().parent
SRC = A.parent / '04_Simulacion_CartPole' / 'salidas_v14f' / 'campanas' / 'D' / 'D_episodios.csv'
OUT = A / 'resultados'; OUT.mkdir(exist_ok=True)
ARQ = ['DDPG', 'DDPG-LQR', 'DDPG-ISMC']; NOM = {'DDPG': 'DDPG autónomo', 'DDPG-LQR': 'DDPG–LQR', 'DDPG-ISMC': 'DDPG–ISMC'}
UMBRAL = 30.0

def verdadero(s):
    return s.astype(str).str.strip().str.lower().isin(['true', '1', '1.0'])

d0 = pd.read_csv(SRC)
d = d0[d0.arquitectura.isin(ARQ)].copy()
d['exito'] = d.estabilidad_max_s >= UMBRAL
d['riel'] = d.fin.astype(str) != 'horizonte'
d['estable_antes'] = verdadero(d.estable_antes_pulso)
d['recupera_15s'] = verdadero(d.recuperacion_antes_15s) & d.estable_antes
rows = []
for a in ARQ:
    x = d[d.arquitectura == a]
    rows.append(dict(arquitectura=a, episodios=len(x), S_OOD_media_por_politica=x.groupby('train_seed').estabilidad_max_s.mean().mean(),
                     episodios_con_Smax_30s=int(x.exito.sum()), pct_con_Smax_30s=100 * x.exito.mean(),
                     salidas_del_riel=int(x.riel.sum()), estables_antes_del_pulso=int(x.estable_antes.sum()),
                     recuperan_en_15s=int(x.recupera_15s.sum()), ocupacion_estricta_pct=x.ocupacion_estricta_pct.mean()))
T = pd.DataFrame(rows); T.to_csv(OUT / 'descriptivos_E5_por_arquitectura.csv', index=False)
C = d.pivot_table(index='config', columns='arquitectura', values='estabilidad_max_s', aggfunc='mean')[ARQ]
esc = d.groupby('config')[['m_ratio', 'g_ratio', 'latency_k', 'fuerza_N', 'inicio_pulso_s']].first()
esc['latencia_ms'] = (esc.latency_k * 20).astype(int)
pd.concat([esc, C.round(3)], axis=1).to_csv(OUT / 'descriptivos_E5_por_configuracion.csv')
P = d.pivot_table(index='train_seed', columns='arquitectura', values='estabilidad_max_s', aggfunc='mean')[ARQ]
P.round(3).to_csv(OUT / 'descriptivos_E5_por_politica.csv')
res = dict(fuente=str(SRC.name), sha256_fuente=hashlib.sha256(SRC.read_bytes()).hexdigest(), episodios=int(len(d)), umbral_s=UMBRAL,
           semillas_evaluacion=sorted(int(s) for s in d.semilla_eval.unique()), por_arquitectura=rows,
           latencia_hasta_40ms={a: [float(C.loc[esc.latencia_ms <= 40, a].min()), float(C.loc[esc.latencia_ms <= 40, a].max())] for a in ARQ},
           latencia_60_80ms={a: [float(C.loc[esc.latencia_ms >= 60, a].min()), float(C.loc[esc.latencia_ms >= 60, a].max())] for a in ARQ})
(OUT / 'descriptivos_E5.json').write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding='utf-8')

# ---------- figura ----------
COL = {'DDPG': '#8d99a6', 'DDPG-LQR': '#2a6f97', 'DDPG-ISMC': '#c8553d'}; MK = {'DDPG': 'o', 'DDPG-LQR': 's', 'DDPG-ISMC': '^'}
plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 10, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left'})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.3), gridspec_kw={'width_ratios': [1.25, 1]})
orden = list(C.index); x = np.arange(len(orden)); w = .26
alta = [i for i, c in enumerate(orden) if esc.loc[c, 'latencia_ms'] >= 60]
if alta: a1.axvspan(min(alta) - .5, max(alta) + .5, color='#f2e3df', zorder=0); a1.text((min(alta) + max(alta)) / 2, 88, 'Latencia de 60 y 80 ms', ha='center', va='top', fontsize=8, color='#7a3b2e')
for k, a in enumerate(ARQ):
    a1.bar(x + (k - 1) * w, C[a].values, w * .92, color=COL[a], label=NOM[a], zorder=2)
a1.set_xticks(x, [f'{c}\n{esc.loc[c, "latencia_ms"]} ms' for c in orden], fontsize=7.5); a1.set_ylim(0, 92); a1.set_ylabel('Estabilidad estricta máxima media (s)')
a1.set_title('Por configuración reservada'); a1.grid(axis='y', color='#e6e9ec', lw=.6, zorder=0); a1.legend(frameon=False, fontsize=8, loc='upper left', ncol=1)
pol = P.sort_values('DDPG-LQR').index; y = np.arange(len(pol))
for i, p in enumerate(pol): a2.plot([P.loc[p].min(), P.loc[p].max()], [i, i], color='#d5dade', lw=1.2, zorder=1)
for a in ARQ: a2.scatter(P.loc[pol, a].values, y, color=COL[a], marker=MK[a], s=34, label=NOM[a], zorder=3, edgecolor='white', linewidth=.6)
a2.set_yticks(y, [str(int(p)) for p in pol]); a2.set_xlim(-3, 80); a2.set_xlabel('Estabilidad estricta máxima media en las doce configuraciones (s)'); a2.set_ylabel('Política')
a2.set_title('Por política'); a2.grid(axis='x', color='#e6e9ec', lw=.6, zorder=0); a2.legend(frameon=False, fontsize=8, loc='lower right')
fig.tight_layout(); fig.savefig(OUT / 'fig_E5_generalizacion.png', dpi=180, bbox_inches='tight'); plt.close(fig)

# =====================================================================================================
# Ampliación (10/12/2026), a pedido de la asesora. Solo lee registros guardados de E5 y de E3 (nominal).
# =====================================================================================================
import itertools
CAMP = SRC.parent.parent
TODAS = ARQ + ['ENERGIA-LQR', 'ENERGIA-ISMC']

def cargar(bloque, integrador):
    x = pd.read_csv(CAMP / bloque / f'{bloque}_episodios.csv'); x = x[x.arquitectura.isin(TODAS)].copy(); x['integrador'] = integrador
    x['exito'] = x.estabilidad_max_s >= UMBRAL; x['riel'] = x.fin.astype(str) != 'horizonte'
    x['elegible'] = verdadero(x.estable_antes_pulso)                        # estable al menos 1 s antes del pulso
    x['rec_eventual'] = verdadero(x.recuperacion_valida) & x.elegible       # recupera en algún momento antes del fin del episodio
    x['rec_15s'] = verdadero(x.recuperacion_antes_15s) & x.elegible         # recupera en 15 s o menos
    x['rec_censurada'] = verdadero(x.recuperacion_censurada) & x.elegible   # elegible que no recupera antes del fin del episodio
    x['latencia_ms'] = (x.latency_k * 20).astype(int)
    return x

E = pd.concat([cargar('D', 'Euler'), cargar('D_RK4', 'RK4')], ignore_index=True)

def resumen(g):
    v = g[g.rec_eventual]
    return pd.Series(dict(episodios=len(g), exito_30s=int(g.exito.sum()), S_max_medio_s=g.estabilidad_max_s.mean(), esfuerzo_N2s=g.esfuerzo_N2s.mean(),
                          saturacion_pct=g.saturacion_pct.mean(), salidas_riel=int(g.riel.sum()), elegibles=int(g.elegible.sum()),
                          recuperacion_eventual=int(g.rec_eventual.sum()), recuperacion_en_15s=int(g.rec_15s.sum()),
                          recuperacion_tardia=int((g.rec_eventual & ~g.rec_15s).sum()), sin_recuperar=int(g.rec_censurada.sum()),
                          mediana_recuperacion_s=float(v.recuperacion_s.median()) if len(v) else np.nan))

def tabla(claves, nombre, datos=E):
    t = pd.DataFrame([dict(zip(claves, k if isinstance(k, tuple) else (k,)), **resumen(g).to_dict()) for k, g in datos.groupby(claves, sort=True)])
    t.to_csv(OUT / nombre, index=False); return t

T_cfg = tabla(['integrador', 'config', 'latencia_ms', 'arquitectura'], 'E5_por_configuracion_arquitectura_integrador.csv')
T_arq = tabla(['integrador', 'arquitectura'], 'E5_por_arquitectura_integrador.csv')
ALTA = E[E.latencia_ms >= 60]; BAJA = E[E.latencia_ms <= 40]
T_alta = tabla(['integrador', 'arquitectura'], 'E5_latencia_60_80ms_por_arquitectura.csv', ALTA)
T_baja = tabla(['integrador', 'arquitectura'], 'E5_latencia_hasta_40ms_por_arquitectura.csv', BAJA)
T_altac = tabla(['integrador', 'config', 'arquitectura'], 'E5_latencia_60_80ms_por_configuracion.csv', ALTA)

# referencias energéticas: Euler frente a RK4
ref = E[E.arquitectura.str.startswith('ENERGIA')].pivot_table(index='config', columns=['arquitectura', 'integrador'], values='estabilidad_max_s', aggfunc='mean')
ref.columns = [f'{a}_{i}' for a, i in ref.columns]; ref.round(3).to_csv(OUT / 'E5_referencias_energeticas_Euler_vs_RK4.csv')
refn = E[E.arquitectura.str.startswith('ENERGIA')].groupby(['arquitectura', 'integrador']).agg(episodios=('exito', 'size'), exito_30s=('exito', 'sum'), configuraciones_con_exito=('config', lambda c: 0)).reset_index()
cx = E[E.arquitectura.str.startswith('ENERGIA')].groupby(['arquitectura', 'integrador', 'config']).exito.sum().reset_index()
refn['configuraciones_con_exito'] = [int((cx[(cx.arquitectura == a) & (cx.integrador == i)].exito > 0).sum()) for a, i in zip(refn.arquitectura, refn.integrador)]
refn.to_csv(OUT / 'E5_referencias_energeticas_resumen.csv', index=False)

# referencia nominal de la degradación y la retención
def signos(dif):
    dif = np.asarray([x for x in dif if np.isfinite(x)], float); n = len(dif)
    if n == 0: return None
    obs = abs(dif.mean()); c = 0
    for s_ in itertools.product((1, -1), repeat=n):
        c += abs((dif * np.array(s_)).mean()) >= obs - 1e-12
    return c / 2 ** n

Cn = pd.read_csv(CAMP / 'C' / 'C_episodios.csv'); Cn = Cn[(Cn.config == 'nominal') & Cn.arquitectura.isin(ARQ)].copy()
comp = Cn.groupby(['inicio', 'caso']).agg(episodios=('estabilidad_max_s', 'size'), semillas=('semilla_eval', lambda v: ' '.join(str(int(z)) for z in sorted(set(v)))),
                                          pulso_N=('fuerza_N', 'first'), inicio_pulso_s=('inicio_pulso_s', 'first')).reset_index()
comp['episodios_por_politica_y_arquitectura'] = comp.episodios / (Cn.train_seed.nunique() * len(ARQ)); comp.to_csv(OUT / 'E5_referencia_nominal_composicion.csv', index=False)
Sood = E[(E.integrador == 'Euler') & E.arquitectura.isin(ARQ)].groupby(['train_seed', 'arquitectura']).estabilidad_max_s.mean().rename('S_OOD')
variantes = {'tarea_completa_con_y_sin_pulso': Cn[Cn.inicio == 'down'], 'tarea_completa_sin_pulso': Cn[(Cn.inicio == 'down') & (Cn.caso == 'sin_pulso')],
             'tarea_completa_y_estabilizacion_local': Cn}
filas = []; DR = []
for nombre, cn in variantes.items():
    sn = cn.groupby(['train_seed', 'arquitectura']).estabilidad_max_s.mean().rename('S_nominal')
    p = pd.concat([Sood, sn], axis=1).reset_index(); p['D'] = p.S_nominal - p.S_OOD; p['R'] = np.where(p.S_nominal >= 1, p.S_OOD / p.S_nominal, np.nan); p['referencia'] = nombre; DR.append(p)
    w = p.pivot(index='train_seed', columns='arquitectura')
    for h in ('DDPG-LQR', 'DDPG-ISMC'):
        dD = (w['D'][h] - w['D']['DDPG']).values; dR = (w['R'][h] - w['R']['DDPG']).dropna().values
        filas.append(dict(referencia=nombre, episodios_nominales_por_politica=len(cn) / (cn.train_seed.nunique() * len(ARQ)), contraste=f'{h} - DDPG',
                          S_nominal_hibrido=float(w['S_nominal'][h].mean()), S_nominal_DDPG=float(w['S_nominal']['DDPG'].mean()),
                          D_hibrido=float(w['D'][h].mean()), D_DDPG=float(w['D']['DDPG'].mean()), dif_D=float(np.mean(dD)), p_D=signos(dD),
                          n_R=int(len(dR)), dif_R=float(np.mean(dR)) if len(dR) else np.nan, p_R=signos(dR) if len(dR) else None,
                          R_hibrido_medio=float(w['R'][h].mean())))
pd.concat(DR).round(4).to_csv(OUT / 'E5_degradacion_retencion_por_politica.csv', index=False)
T_dr = pd.DataFrame(filas)
# ¿qué variante es la del análisis oficial (analisis_E5/H5_por_politica.csv)?
ofi = pd.read_csv(CAMP.parent / 'analisis_E5' / 'H5_por_politica.csv').set_index(['train_seed', 'arquitectura']).S_nominal
coincide = {}
for p in DR:
    q = p.set_index(['train_seed', 'arquitectura']).S_nominal
    coincide[p.referencia.iloc[0]] = float((q - ofi.reindex(q.index)).abs().max())
T_dr['dif_max_con_S_nominal_oficial'] = T_dr.referencia.map(coincide); T_dr['es_la_referencia_oficial'] = T_dr.dif_max_con_S_nominal_oficial < 1e-9
T_dr.to_csv(OUT / 'E5_degradacion_retencion_por_referencia.csv', index=False)

res2 = dict(latencia_60_80ms=T_alta.to_dict('records'), por_arquitectura_integrador=T_arq.to_dict('records'), referencias_energeticas=refn.to_dict('records'),
            referencia_nominal_composicion=comp.to_dict('records'), degradacion_retencion=T_dr.to_dict('records'))
(OUT / 'descriptivos_E5_ampliacion.json').write_text(json.dumps(res2, indent=1, ensure_ascii=False, default=float), encoding='utf-8')
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
print('\n== Latencia de 60 y 80 ms (X3-X6) =='); print(T_alta.round(2).to_string(index=False))
print('\n== Por arquitectura e integrador =='); print(T_arq.round(2).to_string(index=False))
print('\n== Referencias energéticas =='); print(refn.to_string(index=False)); print(ref.round(1).to_string())
print('\n== Referencia nominal: composición =='); print(comp.to_string(index=False))
print('\n== Degradación y retención según la referencia nominal =='); print(T_dr.round(3).to_string(index=False))

print(T.round(2).to_string(index=False)); print(json.dumps({k: res[k] for k in ('latencia_hasta_40ms', 'latencia_60_80ms', 'semillas_evaluacion')}, indent=1))
print('TERMINADO. Resultados en', OUT)
