"""Comparacion estandarizada DDPG vs TD3 (27/11/2026). EXPLORATORIO: no forma parte de E1-E5 ni del paquete
congelado ct (solo lo importa, sin modificarlo).

Diseno: DDPG y TD3 se entrenan desde cero con las MISMAS semillas, entorno, recompensa R2, curriculo N5, red,
hiperparametros, presupuesto (160 000 pasos), puntos de control y regla de seleccion por validacion que las
ocho politicas de la tesis. Solo cambia el algoritmo. TD3 usa los valores por defecto de Stable-Baselines3 en
lo que le es propio: dos criticos, actualizacion retardada de la politica (policy_delay=2) y suavizado de la
politica objetivo (ruido 0,2; recorte 0,5).
Cada politica se evalua sola y dentro de los hibridos LQR e ISMC con el evaluador, las semillas (8700-8704) y
los escenarios de E2-E3.

    python comparar_ddpg_td3.py [--workers 8] [--seeds 2001 ... 2008]
Reanudable: si se corta, al relanzarlo continua donde quedo.
"""
import sys, os, json, time, hashlib, argparse, itertools, platform
from pathlib import Path
from multiprocessing import Pool
AQUI = Path(__file__).resolve().parent
CT_DIR = Path(os.environ.get('CT_DIR', AQUI.parent / '04_Simulacion_CartPole'))
sys.path.insert(0, str(CT_DIR))
import numpy as np, pandas as pd

OUT = AQUI / ('prueba' if os.environ.get('PRUEBA') else 'resultados')
ALGS = ['DDPG', 'TD3']
TOTAL = 40000 if os.environ.get('PRUEBA') else None
CFGS = {'nominal': (1, 1, 0), 'ind_m0.8': (.8, 1, 0), 'ind_m0.9': (.9, 1, 0), 'ind_m1.1': (1.1, 1, 0), 'ind_m1.2': (1.2, 1, 0),
        'ind_g0.95': (1, .95, 0), 'ind_g1.05': (1, 1.05, 0), 'ind_k1': (1, 1, 1), 'ind_k2': (1, 1, 2)}
_M = {}


def _hilos():
    import torch; torch.set_num_threads(1)


def entrenar(t):
    alg, seed = t
    _hilos()
    import torch
    from stable_baselines3 import DDPG, TD3
    from stable_baselines3.common.monitor import Monitor
    from stable_baselines3.common.utils import set_random_seed
    from stable_baselines3.common.noise import NormalActionNoise
    from ct.common import CFG, H02, make_agent_env
    from ct.train import N5Callback
    folder = OUT / 'politicas' / alg / f'seed_{seed}'; folder.mkdir(parents=True, exist_ok=True)
    reg = folder / 'registro.json'
    if reg.exists(): return f'{alg} {seed}: ya estaba'
    set_random_seed(int(seed))
    env = Monitor(make_agent_env(True, CFG['episode_steps'], train_audit=True), filename=str(folder / 'monitor'))
    env.reset(seed=int(seed))
    noise = NormalActionNoise(mean=np.zeros(1), sigma=np.ones(1) * H02['sigma'])
    comun = dict(learning_rate=H02['learning_rate'], gamma=H02['gamma'], tau=H02['tau'], batch_size=H02['batch_size'],
                 buffer_size=100000, learning_starts=CFG['learning_starts'], train_freq=(1, 'step'), gradient_steps=1,
                 action_noise=noise, seed=int(seed), device='cpu', verbose=0)
    if alg == 'DDPG':
        model = DDPG('MlpPolicy', env, policy_kwargs={'net_arch': H02['net_arch'], 'n_critics': 1}, **comun)
    else:
        model = TD3('MlpPolicy', env, policy_kwargs={'net_arch': H02['net_arch']}, policy_delay=2,
                    target_policy_noise=0.2, target_noise_clip=0.5, **comun)
    t0 = time.perf_counter()
    model.learn(total_timesteps=TOTAL or CFG['total_steps'], reset_num_timesteps=True, callback=N5Callback(folder), progress_bar=False)
    env.close()
    mins = round((time.perf_counter() - t0) / 60, 2)
    reg.write_text(json.dumps(dict(completed=True, algoritmo=alg, semilla=seed, configuracion=H02, pasos=TOTAL or CFG['total_steps'],
                                   minutos=mins, torch=torch.__version__, python=platform.python_version()), indent=2))
    return f'{alg} {seed}: {mins} min'


def cargar(alg, seed, cp):
    k = (alg, seed, cp)
    if k not in _M:
        _hilos()
        from stable_baselines3 import DDPG, TD3
        _M[k] = {'DDPG': DDPG, 'TD3': TD3}[alg].load(str(OUT / 'politicas' / alg / f'seed_{seed}' / f'modelo_{cp}.zip'), device='cpu')
    return _M[k]


def validar(t):
    alg, seed, cp, es = t
    from ct.train import evaluar_val
    return dict(algoritmo=alg, train_seed=seed, checkpoint=cp, eval_seed=es, **evaluar_val(cargar(alg, seed, cp), es))


def episodio(t):
    alg, seed, cp, arch, cfg, caso, es = t
    fn = OUT / 'episodios' / (hashlib.sha1(repr(t).encode()).hexdigest()[:16] + '.json')
    if fn.exists(): return json.loads(fn.read_text(encoding='utf-8'))
    from ct.evaluate import run_episode
    m, g, k = CFGS[cfg]
    sc = dict(caso='sin_pulso', fuerza_N=0., duracion_s=0., inicio_s=60.) if caso == 'sin_pulso' else \
        dict(caso='pulso_comun', fuerza_N=5., duracion_s=.2, inicio_s=60.)
    r, _ = run_episode(cargar(alg, seed, cp), arch, es, sc, initial='down', m_ratio=m, g_ratio=g, latency_k=k)
    r.update(algoritmo=alg, train_seed=seed, checkpoint=cp, config=cfg)
    r = {a: (None if isinstance(b, float) and not np.isfinite(b) else (b.item() if isinstance(b, np.generic) else b)) for a, b in r.items()}
    fn.write_text(json.dumps(r), encoding='utf-8'); return r


def p_signos(x):
    x = np.asarray(x, float); obs = abs(x.mean())
    return sum(abs((x * np.array(s)).mean()) >= obs - 1e-12 for s in itertools.product([1, -1], repeat=len(x))) / 2 ** len(x)


def resumen(d, seeds):
    L = []; w = L.append
    sp = d[(d.config == 'nominal') & (d.caso == 'sin_pulso')]
    nom = {'DDPG': 'sola', 'DDPG-LQR': 'con LQR', 'DDPG-ISMC': 'con ISMC'}
    w(f'COMPARACION ESTANDARIZADA DDPG vs TD3 - {len(seeds)} semillas de entrenamiento ({seeds[0]}-{seeds[-1]}), {len(d)} episodios')
    w('Estabilidad estricta maxima (s), condicion nominal sin pulso, media de 5 semillas de evaluacion\n')
    for arch in nom:
        t = sp[sp.arquitectura == arch].pivot_table(index='train_seed', columns='algoritmo', values='estabilidad_max_s')
        dif = t['TD3'] - t['DDPG']
        w(f'--- Politica {nom[arch]}')
        w(t.round(1).to_string())
        w(f'  medias: DDPG {t.DDPG.mean():.1f} s | TD3 {t.TD3.mean():.1f} s | TD3 - DDPG = {dif.mean():+.1f} s')
        w(f'  semillas en que TD3 mejora/empeora (>1 s): {(dif > 1).sum()}/{(dif < -1).sum()}; p (inversion de signos) = {p_signos(dif):.4f}')
        w(f'  politicas con S_max >= 30 s: DDPG {(t.DDPG >= 30).sum()} de {len(t)} | TD3 {(t.TD3 >= 30).sum()} de {len(t)}\n')
    w('--- Todas las condiciones sin pulso (9 configuraciones de planta): S_max medio (s)')
    e = d[d.caso == 'sin_pulso'].assign(politica=lambda z: z.arquitectura.map({'DDPG': '1 sola', 'DDPG-LQR': '2 con LQR', 'DDPG-ISMC': '3 con ISMC'}))
    w(e.pivot_table(index='config', columns=['algoritmo', 'politica'], values='estabilidad_max_s').round(1).to_string())
    return '\n'.join(L)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--seeds', type=int, nargs='*', default=list(range(2001, 2009))); a = ap.parse_args()
    from ct.common import CFG
    from ct.version import VERSION, code_hash
    cps = [40000] if TOTAL else CFG['checkpoints']
    (OUT / 'episodios').mkdir(parents=True, exist_ok=True); t0 = time.time()
    def log(m):
        line = time.strftime('%H:%M:%S ') + str(m); print(line, flush=True)
        with open(OUT / 'avance.log', 'a', encoding='utf-8') as f: f.write(line + '\n')
    import torch, stable_baselines3, gymnasium
    log(f'Inicio. ct {VERSION} {code_hash()[:12]} | Python {platform.python_version()} | torch {torch.__version__} | SB3 {stable_baselines3.__version__} | gymnasium {gymnasium.__version__} | {a.workers} procesos')
    with Pool(a.workers) as P:
        log(f'[1/3] Entrenando {2 * len(a.seeds)} politicas ({a.workers} a la vez)...')
        for r in P.imap_unordered(entrenar, [(alg, s) for s in a.seeds for alg in ALGS], chunksize=1): log('   ' + r)
        log('[2/3] Seleccion del punto de control por validacion...')
        v = pd.DataFrame(P.map(validar, [(alg, s, c, e) for alg in ALGS for s in a.seeds for c in cps for e in CFG['val_seeds']], chunksize=2))
        v.to_csv(OUT / 'validacion.csv', index=False)
        mets = ['estabilidad_max_s', 'ocupacion_pct', 'fraccion_cerca_vertical', 'rmse_theta_rad', 'cumple_v_pct', 'cumple_x_pct']
        s = v.groupby(['algoritmo', 'train_seed', 'checkpoint'], as_index=False)[mets].mean()
        sel = (s.sort_values(['algoritmo', 'train_seed', 'estabilidad_max_s', 'ocupacion_pct', 'fraccion_cerca_vertical', 'rmse_theta_rad',
                              'cumple_v_pct', 'checkpoint'], ascending=[True, True, False, False, False, True, False, False], kind='stable')
               .drop_duplicates(['algoritmo', 'train_seed']))
        sel.to_csv(OUT / 'seleccion.csv', index=False)
        log('[3/3] Evaluacion: cada politica sola, con LQR y con ISMC...')
        tareas = [(r.algoritmo, int(r.train_seed), int(r.checkpoint), arch, cfg, caso, es) for r in sel.itertuples()
                  for arch in ('DDPG', 'DDPG-LQR', 'DDPG-ISMC') for cfg in CFGS
                  for caso in (('sin_pulso', 'pulso_comun') if cfg == 'nominal' else ('sin_pulso',)) for es in range(8700, 8705)]
        d = pd.DataFrame(P.map(episodio, tareas, chunksize=4)); d.to_csv(OUT / 'episodios.csv', index=False)
    txt = resumen(d, a.seeds); (OUT / 'RESUMEN.txt').write_text(txt, encoding='utf-8'); print('\n' + txt)
    log(f'Terminado en {round((time.time() - t0) / 60, 1)} min. Resultados en {OUT}')


if __name__ == '__main__':
    main()
