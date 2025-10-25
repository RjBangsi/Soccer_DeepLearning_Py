from Player import Player
import pickle
from collections import defaultdict
import pymunk
from Playground import POSITION_GOAL_PURPLE, POSITION_GOAL_BLUE, obj_dict


# ---------------------------------------------------------
# Discrete action space & helper
# ---------------------------------------------------------
ACTIONS = [
    [0, 0, 0],  # noop
    [1, 0, 0],  # forward
    [2, 0, 0],  # backward
    [0, 1, 0],  # right
    [0, 2, 0],  # left
    [0, 0, 1],  # turn left
    [0, 0, 2],  # turn right
]

def discretize_state(state, bins: int = 10):
    """Very simple discretisation: first 10 view‑field cells scaled into 0..bins‑1."""
    subset = state[:10]
    return tuple(int(min(bins - 1, max(0, s * bins))) for s in subset)

# ---------------------------------------------------------
# Striker (uses Q‑table for inference)
# ---------------------------------------------------------
class Striker(Player):
    def __init__(self, team: str, headless: bool):
        super().__init__(team=team, task="striker", debug=False, headless=headless)
        self.frame_count = 0
        self.hold_frames = 30
        self.last_action = [0, 0, 0]

    def default(self):
        """Greedy policy über Q‑Tabelle (nur im Evaluationsmodus)."""
        state = self.extract_state()
        disc = discretize_state(state)
        best_idx = max(range(len(ACTIONS)), key=lambda i: Q_TABLE[disc][i])
        self.set_discrete_action(ACTIONS[best_idx])

    def set_hold_frames(self, hold_frames:int):
        self.hold_frames = hold_frames
        print(f"hold_frames was updated to {hold_frames} for the Stricker")
        


    def compute_reward(self):
        reward = 0.0
        breakdown = {}

        max_view_distance = 1200
        ball_index = obj_dict["ball"]
        min_ball_dist = max_view_distance

        # Ball proximity
        for sector in range(10):
            dist = self.view_field[sector][ball_index]
            if dist > 0 and dist < min_ball_dist:
                min_ball_dist = dist

        ball_prox = 1.0 - (min_ball_dist / max_view_distance)
        ball_prox *= 0.5  # scaled
        breakdown["ball_proximity"] = round(ball_prox, 3)
        reward += ball_prox

        # Touching the ball
        if min_ball_dist < 70:
            breakdown["ball_touch_bonus"] = 1.0
            reward += 1.0
        else:
            breakdown["ball_touch_bonus"] = 0.0

        # Penalty for being idle
        vel = self.body.velocity.length
        if vel < 5:
            breakdown["idle_penalty"] = -0.05
            reward -= 0.05
        else:
            breakdown["idle_penalty"] = 0.0

        if hasattr(self, "playground"):
            ball_pos = self.playground.ball.body.position
            goal_pos = POSITION_GOAL_PURPLE if self.team == "blue" else POSITION_GOAL_BLUE
            own_goal = POSITION_GOAL_BLUE if self.team == "blue" else POSITION_GOAL_PURPLE
            heading = pymunk.Vec2d(0, -1).rotated(self.body.angle)

            # Facing ball
            to_ball = ball_pos - self.body.position
            sim_ball = heading.normalized().dot(to_ball.normalized())
            facing_ball = sim_ball * (0.3 if sim_ball > 0 else 0.1)
            breakdown["facing_ball"] = round(facing_ball, 3)
            reward += facing_ball

            # Facing enemy goal
            to_goal = goal_pos - self.body.position
            sim_goal = heading.normalized().dot(to_goal.normalized())
            facing_goal = sim_goal * (0.3 if sim_goal > 0 else 0.1)
            breakdown["facing_goal"] = round(facing_goal, 3)
            reward += facing_goal

            # Bonus near goal
            if to_goal.length < 300:
                breakdown["near_goal_bonus"] = 0.5
                reward += 0.5
            else:
                breakdown["near_goal_bonus"] = 0.0

            # Own-goal penalty
            to_own = own_goal - self.body.position
            if to_own.length < 250:
                breakdown["near_own_goal_penalty"] = -0.5
                reward -= 0.5
            else:
                breakdown["near_own_goal_penalty"] = 0.0

            # Out-of-bounds penalty
            pos = self.body.position
            if pos.x < 20 or pos.x > 1370 or pos.y < 50 or pos.y > 850:
                breakdown["out_of_bounds_penalty"] = -0.3
                reward -= 0.3
            else:
                breakdown["out_of_bounds_penalty"] = 0.0

        breakdown["total"] = round(reward, 3)
        return reward, breakdown

# ---------------------------------------------------------
# Keeper – einfache tororientierte Regel‑Logik mit Reward
# ---------------------------------------------------------
class Keeper(Player):
    """Rule‑based goalie with task‑specific reward."""

    def __init__(self, team, headless: bool):
        super().__init__(team=team, task="keeper", debug=False, headless=headless)
        self.frame_count = 0
        self.hold_frames = 30
        self.last_action = [0, 0, 0]

    # ---------------- Behavior (simple FSM) ----------------
    def default(self):
        # Turn to face ball
        if self._ball_seen_left():
            self.turn_left()
        elif self._ball_seen_right():
            self.turn_right()

        # Step forward / back to cover goal mouth
        if self.view_field[3][obj_dict["ball"]] > 0:  # ball dead‑ahead
            self.move_forward()
        elif self._ball_seen_back():
            self.move_back()

    def set_hold_frames(self, hold_frames):
        self.hold_frames = hold_frames
        print(f"hold_frames was updated to {hold_frames} for the Keeper")

    # ---------------- Reward shaping -----------------------
    def compute_reward(self):
        """Reward components:
        + Facing ball (+0.2)
        + Close to goal centre (0 … +0.3)
        – Ball behind keeper (−0.3)
        – Idle / far from goal (−0.05)
        Output clipped to [−0.5, +1.0]."""
        breakdown, reward = {}, 0.0

        # 1. Facing ball
        if self.view_field[3][obj_dict["ball"]] > 0:
            reward += 0.2
            breakdown["face_ball"] = 0.2
        else:
            breakdown["face_ball"] = 0.0

        # 2. Distance to own goal (prefer < 400px)
        goal_pos = POSITION_GOAL_BLUE if self.team == "blue" else POSITION_GOAL_PURPLE
        dist = (self.body.position - goal_pos).length
        goal_bonus = max(0.0, 1 - dist / 400) * 0.3  # linear drop‑off
        reward += goal_bonus
        breakdown["goal_prox"] = round(goal_bonus, 3)

        # 3. Ball behind keeper penalty
        if self._ball_seen_back():
            reward -= 0.3
            breakdown["ball_behind"] = -0.3
        else:
            breakdown["ball_behind"] = 0.0

        # 4. Small idle penalty (no velocity & ball not seen)
        if self.body.velocity.length < 5 and breakdown["face_ball"] == 0.0:
            reward -= 0.05
            breakdown["idle"] = -0.05
        else:
            breakdown["idle"] = 0.0

        # Clip and return
        reward = max(min(reward, 1.0), -0.5)
        breakdown["total"] = round(reward, 3)
        return reward, breakdown

    # ---------------- Helper methods -----------------------
    def _ball_seen_left(self):
        return any(self.view_field[s][obj_dict["ball"]] > 0 for s in [0, 1, 2, 9])

    def _ball_seen_right(self):
        return any(self.view_field[s][obj_dict["ball"]] > 0 for s in [4, 5, 6, 7])

    def _ball_seen_back(self):
        return any(self.view_field[s][obj_dict["ball"]] > 0 for s in [7, 8, 9])
