from Player import Player
import random
import math

ACTIONS = [
    [0, 0, 0],
    [1, 0, 0],
    [2, 0, 0],
    [0, 1, 0],
    [0, 2, 0],
    [0, 0, 1],
    [0, 0, 2],
    [1, 0, 1],
    [1, 0, 2],
]

def extract_state(view_field, angle, velocity, max_dist=1200, max_vel=400):
    fov = [(cell / max_dist) if cell > 0 else 0.0 for row in view_field for cell in row]
    angle_rad = math.radians(angle)
    vx = velocity.x / max_vel
    vy = velocity.y / max_vel
    return fov + [math.sin(angle_rad), math.cos(angle_rad), vx, vy]

class Striker(Player):
    def __init__(self, team: str, headless: bool):
        self.headless = headless
        print(self.headless)
        super().__init__(team=team, task="striker", debug=False, headless=headless)
        self.last_action = [0, 0, 0]
        self.frame_count = 0
        self.hold_frames = 30  # change action every 10 frames

    def default(self):
        self.frame_count += 1
        if self.frame_count >= self.hold_frames:
            self.frame_count = 0
            self.last_action = random.choice(ACTIONS)

        self.action = self.last_action

class Keeper(Player):
    def __init__(self, team: str, headless: bool):
        super().__init__(team=team, task="keeper", debug=False, headless=headless)

    def default(self):
        # No movement for now
        pass
