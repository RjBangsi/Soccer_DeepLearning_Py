# ⚽ Soccer_DeepLearning_Py  
### Reinforcement Learning Soccer Simulation (Python, Pygame, Pymunk)

---

## 🧩 Overview
**Soccer_DeepLearning_Py** is a 2D soccer simulation where agents (Striker & Keeper) can be:
- 🧠 **Rule-based** (hardcoded FSM)  
- ⌨️ **Manual** (keyboard controlled)  
- 🎲 **Random** (baseline)  
- 🤖 **Trained Q-Learning Agents** (tabular RL)  

The environment combines **Pygame** for rendering and **Pymunk** for realistic 2D physics, allowing agents to learn and play soccer autonomously.

---

## 🏗️ Project Structure

```
Soccer_DeepLearning_Py/
│
├── images/                     # Game assets
│   ├── ball.png
│   ├── Soccerfield.png
│   ├── keeper_blue.png / _debug.png
│   ├── striker_blue.png / _debug.png
│   ├── keeper_purple.png / _debug.png
│   ├── striker_purple.png / _debug.png
│
├── Ball.py                     # Ball physics & rendering
├── Player.py                   # Base player class (movement, FOV, state extraction)
├── Playground.py               # Core environment (physics, rewards, rendering)
├── Main.py                     # Entry point for running matches
│
├── soccer_team_TEMPLATE.py     # Starter template for new agents
├── soccer_team_Team1.py        # Example rule-based team
├── soccer_team_ManualControl.py# Keyboard control
├── soccer_team_RLRandom.py     # Random baseline team
├── soccer_team_QAgent.py       # Trained Q-Learning agent
│
├── train_q_learning.py         # Q-Learning training script
├── checkpoints/                # Periodic Q-table saves
│   ├── q_keeper_epXXXX.pkl
│   ├── q_striker_epXXXX.pkl
│
├── q_table_keeper.pkl          # Final trained keeper Q-table
├── q_table_striker.pkl         # Final trained striker Q-table
├── training_summary.png        # Reward progression visualization
│
└── README.md                   # (this file)
```

---

## ⚙️ Core Modules

### 🏟️ Playground.py
- Manages game physics, collisions, and visualization  
- Updates all player view fields (10×7 grid)
- Detects goals and resets positions  
- Handles reward tracking and live debug overlays  

### 👟 Player.py
Defines shared behavior for all players:
- Movement (`move_forward`, `turn_left`, etc.)
- Action execution and friction  
- State extraction → normalized 74-element vector  
- Integration with the Q-learning agent  

### ⚽ Ball.py
Handles motion and collision with walls and players.  
Applies friction and resets when goals occur.  

### 🧠 train_q_learning.py
Implements **tabular Q-Learning** for Striker & Keeper:

| Parameter | Value / Description |
|------------|--------------------|
| Episodes | 6000 |
| Steps per episode | 300 |
| Learning rate (α) | 0.08 → 0.04 (linear decay) |
| Discount (γ) | 0.95 (striker), 0.98 (keeper) |
| Exploration (ε) | 1.0 → 0.05 (decay = 0.997) |
| Checkpoints | every 1000 episodes |
| Render mode | Headless toggle for speed |

Rewards are clipped between `[-1, +1]` and shaped by proximity, direction, and ball control.

---

## 🎮 Running the Game

### 1. Install Dependencies
```bash
pip install pygame pymunk numpy matplotlib
```

### 2. Configure Teams
In `Main.py`, set the teams:
```python
import soccer_team_QAgent as team_blue
import soccer_team_Team1 as team_purple
```

### 3. Run the Match
```bash
python Main.py
```

### 4. Controls
| Key | Action |
|------|--------|
| `SPACE` | Reset field |
| `↑ ↓ ← →` | Control blue striker |
| `W A S D` | Control blue keeper |
| `ESC` or close window | Quit game |

---

## 🧮 Training a Q-Learning Agent

Run:
```bash
python train_q_learning.py
```

This trains both Striker and Keeper in the simulated environment.  
Checkpoints are saved in `/checkpoints`, and the final Q-tables are stored as:

```
q_table_striker.pkl
q_table_keeper.pkl
```

The reward history is plotted in `training_summary.png`.

---

## 🧠 Reward Structure

| Component | Meaning | Typical Range |
|------------|----------|---------------|
| Ball proximity | Encourage closeness to ball | +0.3–+0.5 |
| Ball touch | Reward for contacting ball | +1.0 |
| Facing ball/goal | Aligns orientation | +0.1–+0.3 |
| Near opponent goal | Encourage offense | +0.5 |
| Near own goal | Penalty for retreat | −0.5 |
| Out-of-bounds | Avoid leaving field | −0.3 |
| Idle penalty | Penalize standing still | −0.05 |

---

## 💡 Create Your Own Team

1. Copy the template:
   ```bash
   cp soccer_team_TEMPLATE.py soccer_team_MyTeam.py
   ```
2. Edit the `default()` method:
   ```python
   def default(self):
       if self.ball_left(): self.turn_left()
       elif self.ball_right(): self.turn_right()
       if self.ball_front(): self.move_forward()
   ```
3. Load your new team in `Main.py`:
   ```python
   import soccer_team_MyTeam as team_blue
   import soccer_team_Team1 as team_purple
   ```

---

## 📊 Debug & Visualization

- Player FOV (10 sectors) and rewards appear as overlay text.  
- `Playground.draw_debug_info()` shows state info and reward breakdowns.  
- Enable debug visuals in `Main.py` with `DEBUG = True`.

---

## 🚀 Future Work
- Upgrade to **Deep Q-Networks (DQN)**  
- Add wall recognition to player FOV  
- Introduce tournaments & match replays  
- Multi-agent curriculum learning  
- Web-based interface for model comparison  

---

## 👥 Contributor
**Junior Ronan**
