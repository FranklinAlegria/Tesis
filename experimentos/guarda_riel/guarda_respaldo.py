"""EXPLORATORIO (27/11/2026) - NO forma parte del paquete congelado ct ni de E1-E5.
Dos capas de seguridad sobre el hibrido DDPG-LQR/ISMC, sin tocar politicas, ganancias ni supervisor:
 GUARDA-*: proteccion de riel durante el levantamiento con DDPG (la MISMA logica de frenado que ya trae el
           control por energia v0.5: margen 0,38 m, frenado 6 m/s2).
 RESP-*  : GUARDA + respaldo energetico: si pasan T_FB s seguidos sin modo local, el levantamiento pasa de
           forma permanente al control por energia (v14c, margen +0,015 J).
Supervisor, ganancias y estabilizador: los mismos de ct (sin cambios).
Regla fijada antes de ejecutar: T_FB = 20 s (en E2-E4 el 95 % de las entradas al modo local ocurre antes de 12 s)."""
import sys, json, time, itertools, hashlib
from pathlib import Path
from multiprocessing import Pool
import numpy as np
import os
sys.path.insert(0, os.environ.get('CT_DIR', '.'))   # carpeta que contiene el paquete ct (no publicado)
T_FB = 20.0; DT = .02

def _patch():
    from ct import controllers, evaluate
    from ct.controllers import ControlHibrido, GATE
    from ct.energia import EnergiaConMargen
    class Respaldo(ControlHibrido):
        def __init__(self, modelo, modo):
            base = 'DDPG-' + modo.split('-')[1]; self.con_resp = modo.startswith('RESP')
            super().__init__(modelo, base, theta_entrada=GATE[base], omega_entrada=.75)
            self.ddpg = modelo; self.en = EnergiaConMargen(); self.guardas = 0; self.sin_local = 0; self.respaldo = False; self.t_resp = None; self.k = 0
        def act(self, obs):
            was = self.local
            u = super().act(obs)
            self.k += 1
            if not self.local and not self.respaldo:      # guarda de riel sobre la orden de DDPG
                x, v = float(obs[0]), float(obs[1])
                if x * v > 0 and (2.4 - abs(x) - .38) <= v * v / 12.: u = -10. * np.sign(v); self.guardas += 1
                if abs(x) > 2.4 - .38: u = -10. * np.sign(x); self.guardas += 1
            self.sin_local = 0 if self.local else self.sin_local + 1
            if self.con_resp and not self.respaldo and self.sin_local * DT >= T_FB:
                self.respaldo = True; self.t_resp = self.k * DT; self.en.reset()
                pol = self
                class P:
                    def predict(s, o, deterministic=True):
                        return np.array([pol.en.act(np.asarray(o, dtype=float))], dtype=np.float32), None
                self.modelo = P()
                u = float(np.clip(self.modelo.predict(obs)[0].item(), -10, 10))
            elif self.respaldo and was and not self.local:
                self.en.reset(); u = float(np.clip(self.modelo.predict(obs)[0].item(), -10, 10))
            return u
    orig = controllers.make_controller
    def mk(model, mode):
        return Respaldo(model, mode) if mode.split('-')[0] in ('RESP', 'GUARDA') else orig(model, mode)
    evaluate.make_controller = mk

CFG = {'fac_C1': (0.9, 0.95, 0), 'fac_C2': (0.9, 0.95, 2), 'fac_C3': (0.9, 1.05, 0), 'fac_C4': (0.9, 1.05, 2), 'fac_C5': (1.1, 0.95, 0), 'fac_C6': (1.1, 0.95, 2), 'fac_C7': (1.1, 1.05, 0), 'fac_C8': (1.1, 1.05, 2), 'ind_F': (1.0, 1.0, 0), 'ind_g0.95': (1.0, 0.95, 0), 'ind_g1.05': (1.0, 1.05, 0), 'ind_k1': (1.0, 1.0, 1), 'ind_k2': (1.0, 1.0, 2), 'ind_m0.8': (0.8, 1.0, 0), 'ind_m0.9': (0.9, 1.0, 0), 'ind_m1.1': (1.1, 1.0, 0), 'ind_m1.2': (1.2, 1.0, 0), 'nominal': (1.0, 1.0, 0)}
MOD = os.environ.get('MODELOS_DIR', 'modelos') + '/'   # puntos de control de las 8 politicas (no publicados)
_M = {}
def work(t):
    pol, arch, cfg, seed, caso = t
    fn = Path('out') / (hashlib.sha1(repr(t).encode()).hexdigest()[:16] + '.json')
    if fn.exists(): return 0
    import torch; torch.set_num_threads(1)
    _patch()
    from ct.evaluate import run_episode
    if pol not in _M:
        from stable_baselines3 import DDPG
        from stable_baselines3.common.buffers import ReplayBuffer
        import glob
        _M[pol] = DDPG.load(glob.glob(MOD + f'{pol}_*.zip')[0], device='cpu',
                            custom_objects={'replay_buffer_class': ReplayBuffer, 'replay_buffer_kwargs': {}})
    m, g, k = CFG[cfg]
    sc = dict(caso='sin_pulso', fuerza_N=0., duracion_s=0., inicio_s=60.) if caso == 'sin_pulso' else \
         dict(caso='pulso_comun', fuerza_N=5., duracion_s=.2, inicio_s=60.)
    r, _ = run_episode(_M[pol], arch, seed, sc, initial='down', m_ratio=m, g_ratio=g, latency_k=k)
    r.update(train_seed=pol, config=cfg)
    fn.write_text(json.dumps({a: (None if isinstance(b, float) and not np.isfinite(b) else (b.item() if isinstance(b, np.generic) else b)) for a, b in r.items()}))
    return 1

if __name__ == '__main__':
    Path('out').mkdir(exist_ok=True)
    cfgs = sys.argv[1].split(','); casos = sys.argv[2].split(',')
    tasks = [(p, a, c, s, ca) for c in cfgs for ca in casos for p in [int(q) for q in sys.argv[3].split(',')]
             for a in sys.argv[4].split(',') for s in range(8700, 8705)]
    t0 = time.time()
    with Pool(2) as P:
        n = sum(P.imap_unordered(work, tasks, chunksize=1))
    print('hechos', n, 'de', len(tasks), round(time.time() - t0), 's')
