import os, gc, random, pickle, time
from collections import defaultdict, Counter

import numpy as np
import matplotlib.pyplot as plt
import pygame, pymunk

from Playground import Playground
import soccer_team_QAgent as team_blue
import soccer_team_RLRandom as team_purple

# ──────────────────────────────────────────────────────────────
# Hyper‑Parameter
# ──────────────────────────────────────────────────────────────
ALPHA_S0   = 0.08   # Striker initial α  ➜ linear decay to ALPHA_MIN
ALPHA_MIN  = 0.04
ALPHA_K    = 0.05   # Keeper fixed α
GAMMA_S    = 0.95
GAMMA_K    = 0.98
EPS_START  = 1.0
EPS_MIN    = 0.05
EPS_DECAY  = 0.997  # ε decay per episode

EPISODES   = 6000   # overnight run
MAX_STEPS  = 300
FPS        = 60
RENDER     = True  # headless → no RAM growth through Surfaces

WIN        = 100    # length of moving‑average & log window
CKPT_INT   = 1000   # checkpoint interval (episodes)
SAVE_DIR   = "checkpoints"; os.makedirs(SAVE_DIR, exist_ok=True)

# ──────────────────────────────────────────────────────────────
# Action‑Space
# ──────────────────────────────────────────────────────────────
ACTIONS = [[0,0,0],[1,0,0],[2,0,0],[0,1,0],[0,2,0],[0,0,1],[0,0,2]]

# ───────────────────────────────────────────── Q‑Tables laden ─

def load_q(path: str):
    if not os.path.isfile(path):
        print(f"[⚠️] No Q-table at “{path}” – starting fresh.")
        return defaultdict(lambda: [0.0] * len(ACTIONS))
    with open(path, "rb") as f:
        data = pickle.load(f)
    return defaultdict(lambda: [0.0] * len(ACTIONS), data)

Q_STRIKER = load_q("q_striker_ep6000.pkl")
Q_KEEPER  = load_q("q_keeper_ep6000.pkl")

# ───────────────────────────────────────────── Discretizer ────
BINS = 15

def disc(state):
    return tuple(int(min(BINS-1, max(0, s*BINS))) for s in state[:10])

# ───────────────────────────────────────────── Env‑Setup ─────
pixels = (1395,880)
pygame.init()
screen = pygame.display.set_mode(pixels) if RENDER else None
space  = pymunk.Space(); clock = pygame.time.Clock()

pg = Playground(space, screen, pixels, FPS, headless= RENDER)
sp = team_purple.Striker("purple", headless= RENDER)
kp = team_purple.Keeper("purple", headless= RENDER)
sb = team_blue.Striker("blue",  headless= RENDER)
kb = team_blue.Keeper("blue",  headless= RENDER)
pg.init_players(sp,kp,sb,kb)

sb.set_hold_frames(20); kb.set_hold_frames(10)

# ───────────────────────────────────────────── Logs ───────────
rewS, rewK, eps_hist = [], [], []

# ───────────────────────────────────────────── Training ───────
for ep in range(1, EPISODES+1):
    pg.reset_pos(); ep_rS = ep_rK = 0.0
    EPS = max(EPS_MIN, EPS_START*(EPS_DECAY**(ep-1)))
    eps_hist.append(EPS)
    αS = max(ALPHA_MIN, ALPHA_S0 - (ALPHA_S0-ALPHA_MIN)*ep/EPISODES)

    act_stats = Counter()

    for _ in range(MAX_STEPS):
        # -------- Striker decision --------
        s_state = sb.extract_state(); s_key = disc(s_state)
        if sb.frame_count==0:
            s_idx = random.randrange(len(ACTIONS)) if random.random()<EPS else max(range(len(ACTIONS)), key=lambda i: Q_STRIKER[s_key][i])
            sb.last_action = ACTIONS[s_idx]
        sb.frame_count=(sb.frame_count+1)%sb.hold_frames
        sb.set_discrete_action(sb.last_action)
        act_stats[tuple(sb.last_action)]+=1

        # -------- Keeper decision ---------
        k_state = kb.extract_state(); k_key = disc(k_state)
        if kb.frame_count==0:
            k_idx = random.randrange(len(ACTIONS)) if random.random()<EPS else max(range(len(ACTIONS)), key=lambda i: Q_KEEPER[k_key][i])
            kb.last_action = ACTIONS[k_idx]
        kb.frame_count=(kb.frame_count+1)%kb.hold_frames
        kb.set_discrete_action(kb.last_action)

        # -------- Environment step --------
        pg.loop(); space.step(1/FPS)
        if RENDER: pygame.display.update(); clock.tick(FPS)

        # -------- Rewards & Q‑updates -----
        rS,_ = sb.compute_reward(); rS = max(min(rS*0.20,1),-1); ep_rS+=rS
        next_s = disc(sb.extract_state())
        Q_STRIKER[s_key][s_idx] += αS*(rS + GAMMA_S*max(Q_STRIKER[next_s]) - Q_STRIKER[s_key][s_idx])

        rK,_ = kb.compute_reward(); rK = max(min(rK*0.20,1),-1); ep_rK+=rK
        next_k = disc(kb.extract_state())
        Q_KEEPER[k_key][k_idx] += ALPHA_K*(rK + GAMMA_K*max(Q_KEEPER[next_k]) - Q_KEEPER[k_key][k_idx])

    # -------- Episode end --------
    rewS.append(ep_rS); rewK.append(ep_rK)
    if ep%100==0:
        print(f"Ep {ep}/{EPISODES} | S:{ep_rS:.2f} K:{ep_rK:.2f} ε={EPS:.3f} | unique S-acts:{len(act_stats)}")
        act_stats.clear()

    # checkpoint + memory hygiene
    if ep%CKPT_INT==0:
        for name, Q in [("striker",Q_STRIKER),("keeper",Q_KEEPER)]:
            path=f"{SAVE_DIR}/q_{name}_ep{ep}.pkl"; pickle.dump(dict(Q),open(path,'wb'))
        # trim logs
        rewS=rewS[-WIN:]; rewK=rewK[-WIN:]; eps_hist=eps_hist[-WIN:]
        gc.collect()

# ───────────────────────────────────────────── Save final ─────
pickle.dump(dict(Q_STRIKER),open("q_table_striker.pkl","wb"))
pickle.dump(dict(Q_KEEPER ),open("q_table_keeper.pkl" ,"wb"))
print("final Q-tables saved")
pygame.quit()

# ───────────────────────────────────────────── Plots ──────────
plt.figure(figsize=(12,4))
plt.subplot(1,2,1)
plt.plot(rewS,label='Striker',color='steelblue')
plt.plot(rewK,label='Keeper', color='salmon')
if len(rewS)>=WIN:
    plt.plot(range(WIN-1,len(rewS)),np.convolve(rewS,np.ones(WIN)/WIN,'valid'),color='navy',label=f'S MA{WIN}')
    plt.plot(range(WIN-1,len(rewK)),np.convolve(rewK,np.ones(WIN)/WIN,'valid'),color='darkred',label=f'K MA{WIN}')
plt.title('Episode Rewards'); plt.xlabel('Episode'); plt.ylabel('Σ Reward'); plt.legend(); plt.grid(alpha=0.3)

plt.subplot(1,2,2)
plt.plot(eps_hist,color='purple'); plt.title('ε-Verlauf'); plt.xlabel('Episode'); plt.ylabel('ε'); plt.grid(alpha=0.3)
plt.tight_layout(); plt.savefig('training_summary.png',dpi=300)
print('plot saved as training_summary.png')
