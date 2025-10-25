import math
import pygame
import pymunk

from Player import Player
from Playground import POSITION_GOAL_PURPLE, POSITION_GOAL_BLUE, obj_dict




def extract_state(view_field, angle, velocity, max_dist=1200, max_vel=400):
    # Normalize field of view
    fov = [(cell / max_dist) if cell > 0 else 0.0 for row in view_field for cell in row]
    
    # Encode angle as sin/cos
    angle_rad = math.radians(angle)
    angle_sin = math.sin(angle_rad)
    angle_cos = math.cos(angle_rad)

    # Normalize velocity
    vx = velocity.x / max_vel
    vy = velocity.y / max_vel

    return fov + [angle_sin, angle_cos, vx, vy]


class Striker(Player):
    
    def __init__(self, team: str):
        super().__init__(team=team, task="striker", debug=False)
    
        
    # Führt die Statemachine aus, wird zyklisch aufgerufen
    def default(self):
        
        moved = False
        # Hier steht die if-else-Statemachine

        # Steuerung des Striker über die Pfeiltasten
        if pygame.key.get_pressed()[pygame.K_UP]:
            self.move_forward()
        elif pygame.key.get_pressed()[pygame.K_DOWN]:
            self.move_back()
        if pygame.key.get_pressed()[pygame.K_LEFT]:
            self.turn_left()
        elif pygame.key.get_pressed()[pygame.K_RIGHT]:
            self.turn_right()

         # Debug: Extract and print normalized state
        angle_deg = round(math.degrees(self.body.angle)) % 360
        velocity = self.body.velocity
        state = extract_state(self.view_field, angle_deg, velocity)

        # print("🧠 Normalized state vector:")
        # print(state)
        # print("📏 Length:", len(state))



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
        breakdown["ball_proximity"] = round(ball_prox, 3)
        reward += ball_prox

        # Ball touch bonus
        if min_ball_dist < 70:
            breakdown["ball_touch_bonus"] = 0.2
            reward += 0.2
        else:
            breakdown["ball_touch_bonus"] = 0.0

        # Penalty: idle (low velocity)
        vel = self.body.velocity.length
        if vel < 10:
            breakdown["idle_penalty"] = -0.01
            reward -= 0.01
        else:
            breakdown["idle_penalty"] = 0.0

        # Directional logic
        if hasattr(self, "playground"):
            ball_pos = self.playground.ball.body.position
            goal_pos = POSITION_GOAL_PURPLE if self.team == "blue" else POSITION_GOAL_BLUE
            own_goal = POSITION_GOAL_BLUE if self.team == "blue" else POSITION_GOAL_PURPLE

            heading = pymunk.Vec2d(0, -1).rotated(self.body.angle)

            # Facing ball
            to_ball = ball_pos - self.body.position
            sim_ball = heading.normalized().dot(to_ball.normalized())
            if sim_ball >= 0:
                facing_ball = sim_ball * 0.1
            else:
                facing_ball = sim_ball * 0.05  # small penalty
            breakdown["facing_ball"] = round(facing_ball, 3)
            reward += facing_ball

            # Facing goal
            to_goal = goal_pos - self.body.position
            sim_goal = heading.normalized().dot(to_goal.normalized())
            if sim_goal >= 0:
                facing_goal = sim_goal * 0.1
            else:
                facing_goal = sim_goal * 0.05
            breakdown["facing_goal"] = round(facing_goal, 3)
            reward += facing_goal

            # Near enemy goal bonus
            if to_goal.length < 300:
                breakdown["near_goal_bonus"] = 0.1
                reward += 0.1
            else:
                breakdown["near_goal_bonus"] = 0.0

            # Own-goal penalty
            to_own = own_goal - self.body.position
            if to_own.length < 200:
                breakdown["near_own_goal_penalty"] = -0.05
                reward -= 0.05
            else:
                breakdown["near_own_goal_penalty"] = 0.0

            # Out-of-bounds penalty (rough heuristic)
            pos = self.body.position
            if pos.x < 20 or pos.x > 1370 or pos.y < 50 or pos.y > 850:
                breakdown["out_of_bounds_penalty"] = -0.1
                reward -= 0.1
            else:
                breakdown["out_of_bounds_penalty"] = 0.0

        breakdown["total"] = round(reward, 3)
        return reward, breakdown



                    
        
class Keeper(Player):
    
    def __init__(self, team: str):
        super().__init__(team=team, task="keeper", debug=False)

        
    # Führt die Statemachine aus, wird zyklisch aufgerufen
    def default(self):
        
        # Hier steht die if-else-Statemachine
        
        # Steuerung des Keeper über die Tasten W, A, S und D
        if pygame.key.get_pressed()[pygame.K_w]:
            self.move_forward()
        elif pygame.key.get_pressed()[pygame.K_s]:
            self.move_back()
        if pygame.key.get_pressed()[pygame.K_a]:
            self.turn_left()
        elif pygame.key.get_pressed()[pygame.K_d]:
            self.turn_right()
        

