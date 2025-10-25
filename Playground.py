import math
import pygame
import pymunk

from Ball import Ball
from Player import Player

# Parameter für physikalische Simulation und Torerkennung
BOUNDARY_ELASTICITY = 0.6
POSITION_GOAL_PURPLE = pymunk.Vec2d(1368, 440)
POSITION_GOAL_BLUE = pymunk.Vec2d(31, 400)

__all__ = ["POSITION_GOAL_PURPLE", "POSITION_GOAL_BLUE"]

# Entitäten-Dictionary
obj_dict = {
    "ball": 0,
    "goal_friendly": 1,
    "goal_enemy": 2,
    "wall": 3,
    "player_friendly": 4,
    "player_enemy_striker": 5,
    "player_enemy_keeper": 6
}

__all__ = ["obj_dict"]


class Playground:
    
    def __init__(self, space: pymunk.Space, screen: pygame.display, screen_dimensions: tuple, fps: int, headless : bool) -> None:
        #plot on playground
        self.cached_debug_lines = []
        self.debug_frame_counter = 0
        self.debug_update_interval = 30  # update every 30 frames
        #compute the reward and plot on playground
        self.current_reward = 0.0
        self.reward_breakdown = {}  # ← add this line

        self.keeper_current_reward = 0.0
        self.keeper_reward_breakdown = {}

        self.headless = headless
        
        self.space = space
        self.screen = screen
        self.screen_dimensions = screen_dimensions
        self.fps = fps
        if self.screen:
            self.image = pygame.transform.smoothscale(pygame.image.load("images/Soccerfield.png").convert_alpha(), screen_dimensions)
        elif not headless:
            self.image = None  # Headless mode
        else:
            self.image = None  # Headless mode
        self.ball = Ball(self.fps, self.space, position=(screen_dimensions[0]/2, screen_dimensions[1]/2), headless = headless)
        self.boundaries = [
            [(0, 0), (0, 59), (1395, 59), (1395, 0)], # upper border
            [(0, 60), (0, 214), (127, 214), (127, 60)], # upper left border
            [(0, 215), (0, 669), (31, 669), (31, 215)], # left border
            [(0, 670), (0, 824), (127, 824), (127, 670)], # lower left border
            [(0, 825), (0, 880), (1395, 880), (1395, 825)], # lower border
            [(1272, 670), (1272, 824), (1395, 824), (1395, 670)], # lower right border
            [(1368, 215), (1368, 669), (1395, 669), (1395, 215)], # right border
            [(1272, 60), (1272, 214), (1395, 214), (1395, 60)] # upper right border
        ]
        
        # Borders erstellen
        for item in self.boundaries:
            body = pymunk.Body(body_type = pymunk.Body.STATIC)
            body.pos = ((0, 0))
            shape = pymunk.Poly(body, item)
            shape.elasticity = BOUNDARY_ELASTICITY
            space.add(body, shape)

        # Torstände auf 0 setzen    
        self.goal_counter_purple = 0
        self.goal_counter_blue = 0
    
    
    # Initialisiert alle Spieler auf dem Spielfeld
    def init_players(self, striker_purple: Player, keeper_purple: Player, striker_blue: Player, keeper_blue: Player) -> None:
        self.striker_purple = striker_purple
        self.keeper_purple = keeper_purple
        self.striker_blue = striker_blue
        self.striker_blue.set_playground(self)  # ← ADD THIS LINE
        self.keeper_blue = keeper_blue
        self.keeper_blue.set_playground(self)  # ← ADD THIS LINE
        
        self.striker_purple.set_space(self.space)
        self.keeper_purple.set_space(self.space)
        self.striker_blue.set_space(self.space)
        self.keeper_blue.set_space(self.space)
        
        self.striker_purple.set_fps(self.fps)
        self.keeper_purple.set_fps(self.fps)
        self.striker_blue.set_fps(self.fps)
        self.keeper_blue.set_fps(self.fps)
        
        self.reset_pos()
        
        
    # Setzt die Aufstellung der Entitäten zurück an den Anstoßpunkt
    def reset_pos(self) -> None:
        self.striker_purple.set_pos((self.screen_dimensions[0]*0.7, self.screen_dimensions[1]*0.4))
        self.keeper_purple.set_pos((self.screen_dimensions[0]*0.7, self.screen_dimensions[1]*0.6))
        self.striker_blue.set_pos((self.screen_dimensions[0]*0.3, self.screen_dimensions[1]*0.6))
        self.keeper_blue.set_pos((self.screen_dimensions[0]*0.3, self.screen_dimensions[1]*0.4))
        self.striker_purple.set_angle(270)
        self.keeper_purple.set_angle(270)
        self.striker_blue.set_angle(90)
        self.keeper_blue.set_angle(90)
        self.ball.set_pos((self.screen_dimensions[0]/2, self.screen_dimensions[1]/2))
        
        
    # Sehfelder der Entitäten updaten
    def update_view_fields(self) -> None:
        
        # Für den Striker purple
        # Ball
        field, dist = self.calc_single_entity_view(self.striker_purple.body, self.ball.body.position)
        self.striker_purple.set_view_field(field, obj_dict["ball"], dist)
        # Eigenes Tor
        field, dist = self.calc_single_entity_view(self.striker_purple.body, POSITION_GOAL_PURPLE)
        self.striker_purple.set_view_field(field, obj_dict["goal_friendly"], dist)
        # Gegnerisches Tor
        field, dist = self.calc_single_entity_view(self.striker_purple.body, POSITION_GOAL_BLUE)
        self.striker_purple.set_view_field(field, obj_dict["goal_enemy"], dist)
        # wall
        #   -> TO-Do
        # Mitspieler
        field, dist = self.calc_single_entity_view(self.striker_purple.body, self.keeper_purple.body.position)
        self.striker_purple.set_view_field(field, obj_dict["player_friendly"], dist)
        # Gegner Striker
        field, dist = self.calc_single_entity_view(self.striker_purple.body, self.striker_blue.body.position)
        self.striker_purple.set_view_field(field, obj_dict["player_enemy_striker"], dist)
        # Gegner Torwart
        field, dist = self.calc_single_entity_view(self.striker_purple.body, self.keeper_blue.body.position)
        self.striker_purple.set_view_field(field, obj_dict["player_enemy_keeper"], dist)
        
        # Für den Keeper purple
        # Ball
        field, dist = self.calc_single_entity_view(self.keeper_purple.body, self.ball.body.position)
        self.keeper_purple.set_view_field(field, obj_dict["ball"], dist)
        # Eigenes Tor
        field, dist = self.calc_single_entity_view(self.keeper_purple.body, POSITION_GOAL_PURPLE)
        self.keeper_purple.set_view_field(field, obj_dict["goal_friendly"], dist)
        # Gegnerisches Tor
        field, dist = self.calc_single_entity_view(self.keeper_purple.body, POSITION_GOAL_BLUE)
        self.keeper_purple.set_view_field(field, obj_dict["goal_enemy"], dist)
        # wall
        #   -> TO-Do
        # Mitspieler
        field, dist = self.calc_single_entity_view(self.keeper_purple.body, self.striker_purple.body.position)
        self.keeper_purple.set_view_field(field, obj_dict["player_friendly"], dist)
        # Gegner Striker
        field, dist = self.calc_single_entity_view(self.keeper_purple.body, self.striker_blue.body.position)
        self.keeper_purple.set_view_field(field, obj_dict["player_enemy_striker"], dist)
        # Gegner Torwart
        field, dist = self.calc_single_entity_view(self.keeper_purple.body, self.keeper_blue.body.position)
        self.keeper_purple.set_view_field(field, obj_dict["player_enemy_keeper"], dist)
        
        # Für den Striker blue
        # Ball
        field, dist = self.calc_single_entity_view(self.striker_blue.body, self.ball.body.position)
        self.striker_blue.set_view_field(field, obj_dict["ball"], dist)
        # Eigenes Tor
        field, dist = self.calc_single_entity_view(self.striker_blue.body, POSITION_GOAL_BLUE)
        self.striker_blue.set_view_field(field, obj_dict["goal_friendly"], dist)
        # Gegnerisches Tor
        field, dist = self.calc_single_entity_view(self.striker_blue.body, POSITION_GOAL_PURPLE)
        self.striker_blue.set_view_field(field, obj_dict["goal_enemy"], dist)
        # wall
        #   -> TO-Do
        # Mitspieler
        field, dist = self.calc_single_entity_view(self.striker_blue.body, self.keeper_blue.body.position)
        self.striker_blue.set_view_field(field, obj_dict["player_friendly"], dist)
        # Gegner Striker
        field, dist = self.calc_single_entity_view(self.striker_blue.body, self.striker_purple.body.position)
        self.striker_blue.set_view_field(field, obj_dict["player_enemy_striker"], dist)
        # Gegner Torwart
        field, dist = self.calc_single_entity_view(self.striker_blue.body, self.keeper_purple.body.position)
        self.striker_blue.set_view_field(field, obj_dict["player_enemy_keeper"], dist)
        
        # Für den Kepper blue
        # Ball
        field, dist = self.calc_single_entity_view(self.keeper_blue.body, self.ball.body.position)
        self.keeper_blue.set_view_field(field, obj_dict["ball"], dist)
        # Eigenes Tor
        field, dist = self.calc_single_entity_view(self.keeper_blue.body, POSITION_GOAL_BLUE)
        self.keeper_blue.set_view_field(field, obj_dict["goal_friendly"], dist)
        # Gegnerisches Tor
        field, dist = self.calc_single_entity_view(self.keeper_blue.body, POSITION_GOAL_PURPLE)
        self.keeper_blue.set_view_field(field, obj_dict["goal_enemy"], dist)
        # wall
        #   -> TO-Do
        # Mitspieler
        field, dist = self.calc_single_entity_view(self.keeper_blue.body, self.striker_blue.body.position)
        self.keeper_blue.set_view_field(field, obj_dict["player_friendly"], dist)
        # Gegner Striker
        field, dist = self.calc_single_entity_view(self.keeper_blue.body, self.striker_purple.body.position)
        self.keeper_blue.set_view_field(field, obj_dict["player_enemy_striker"], dist)
        # Gegner Torwart
        field, dist = self.calc_single_entity_view(self.keeper_blue.body, self.keeper_purple.body.position)
        self.keeper_blue.set_view_field(field, obj_dict["player_enemy_keeper"], dist)
    
    
    # Berechne den Abstand und Winkel zwischen dir und einer anderen Entität
    def calc_single_entity_view(self, entity_1: pymunk.body, entity_2: pymunk.Vec2d) -> int:
        vec = entity_2 - entity_1.position
        dist = round(vec.length)
        angle = round(math.degrees(vec.angle - entity_1.angle) + 90) % 360
        # Bestimme das zugehörige Sichtfeld
        field = 0
        if angle >= 270 and angle < 290:
            field = 0
        elif angle >= 290 and angle < 310:
            field = 1
        elif angle >= 310 and angle < 340:
            field = 2
        elif angle >= 340 or angle < 20:
            field = 3
        elif angle >= 20 and angle < 50:
            field = 4
        elif angle >= 50 and angle < 70:
            field = 5
        elif angle >= 70 and angle < 90:
            field = 6
        elif angle >= 90 and angle < 150:
            field = 7
        elif angle >= 150 and angle < 210:
            field = 8
        elif angle >= 210 and angle < 270:
            field = 9
        return field, dist
    
    
    # Erkennt gefallene Tore
    def detect_goal(self) -> None:
        ball_x_pos = self.ball.body.position[0]
        # Tor für Team Blue
        if ball_x_pos > 1282:
            self.goal_counter_blue += 1
            print("Blue: "+str(self.goal_counter_blue)+"\tPurple: "+str(self.goal_counter_purple))
            self.reset_pos()
        # Tor für Team Purple
        if ball_x_pos < 117:
            self.goal_counter_purple += 1
            print("Blue: "+str(self.goal_counter_blue)+"\tPurple: "+str(self.goal_counter_purple))
            self.reset_pos()

    def draw_debug_info(self, player):
            # Update debug text only every N frames
            self.debug_frame_counter += 1
            if self.debug_frame_counter >= self.debug_update_interval:
                self.debug_frame_counter = 0

                font = pygame.font.SysFont("monospace", 25, bold=True)
                labels = ["ball", "goalf", "goale", "wall", "plf", "pleS", "pleK"]
                debug_lines = []

                # Header
                header = "\t".join(labels)
                debug_lines.append(header)

                # Matrix
                for i, row in enumerate(player.view_field):
                    row_str = "\t".join([str(cell) for cell in row])
                    debug_lines.append(f"{i}: {row_str}")

                # Summary
                angle = round(math.degrees(player.body.angle)) % 360
                vx = player.body.velocity.x
                vy = player.body.velocity.y
                state_len = len([cell for row in player.view_field for cell in row]) + 3
                summary = f"angle={angle}, vx={vx:.2f}, vy={vy:.2f}, state_len={state_len}"
                debug_lines.append(summary)

                # Save for reuse
                self.cached_debug_lines = debug_lines

            # Draw cached lines
            font = pygame.font.SysFont("monospace", 30, bold=True)
            x_start = 10
            y_start = 10
            line_height = 20
            for i, line in enumerate(self.cached_debug_lines):
                self.screen.blit(font.render(line, True, (255, 255, 255)), (x_start, y_start + i * line_height))

            # reward_line = f"reward={self.current_reward:.3f}"
            # self.screen.blit(font.render(reward_line, True, (255, 0, 0)), (x_start, y_start + 12 * line_height))

            # ---------- Striker-Breakdown ----------
            if hasattr(self, "reward_breakdown"):
                self.screen.blit(font.render("--- Striker ---", True, (255, 255, 0)),
                                (x_start, y_start + 12 * line_height))
                for i, (key, val) in enumerate(self.reward_breakdown.items(), start=1):
                    color = (0, 255, 0) if val > 0 else (255, 0, 0) if val < 0 else (255, 255, 255)
                    line = f"{key}: {val:+.3f}"
                    self.screen.blit(font.render(line, True, color),
                                    (x_start, y_start + (12 + i) * line_height))

            # ---------- Keeper-Breakdown ----------
            if hasattr(self, "keeper_reward_breakdown"):
                base = 12 + len(self.reward_breakdown) + 2  # +2 ⇒ Leerzeile nach Striker-Block
                self.screen.blit(font.render("--- Keeper ---", True, (0, 200, 255)),
                                (x_start, y_start + base * line_height))
                for j, (key, val) in enumerate(self.keeper_reward_breakdown.items(), start=1):
                    color = (0, 255, 0) if val > 0 else (255, 0, 0) if val < 0 else (255, 255, 255)
                    line = f"{key}: {val:+.3f}"
                    self.screen.blit(font.render(line, True, color),
                                    (x_start, y_start + (base + j) * line_height))


    # Simuliere die Bewegungen und das Verhalten aller Entitäten, muss zyklisch aufgerufen werden
    def loop(self) -> None:
        
        # Sehfelder der Entitäten updaten
        self.update_view_fields()
        
        # Statemachine der Teams auslesen
        self.striker_purple.default()
        self.keeper_purple.default()
        #self.striker_blue.default()
        # Compute reward and store
        if hasattr(self.striker_blue, "compute_reward"):
            reward, breakdown = self.striker_blue.compute_reward()
            self.current_reward = reward
            self.reward_breakdown = breakdown
        #self.keeper_blue.default()

        if hasattr(self.keeper_blue, "compute_reward"):
            reward_keeper, k_breakdown = self.keeper_blue.compute_reward()
            self.keeper_current_reward = reward_keeper
            self.keeper_reward_breakdown = k_breakdown
        
        # Bewegungsbefehle der Spieler ausführen
        self.striker_purple.make_action()
        self.keeper_purple.make_action()
        self.striker_blue.make_action()
        self.keeper_blue.make_action()
            
        # Wende die Reibung auf den Ball und den Spieler an
        self.ball.apply_friction()
        self.striker_purple.apply_friction()
        self.keeper_purple.apply_friction()
        self.striker_blue.apply_friction()
        self.keeper_blue.apply_friction()
        
        if not self.headless:
            pass
        else:
            # Zeichne das Spielfeld als Hintergrund
            self.screen.blit(self.image, (0, 0))

        # Draw debug info for striker_purple
        if self.headless:
            self.draw_debug_info(self.striker_blue)  # added to see the field vie on the playground
        
            # Zeichne alle Entitäten
            self.ball.draw(self.screen)
            self.striker_purple.draw(self.screen)
            self.keeper_purple.draw(self.screen)
            self.striker_blue.draw(self.screen)
            self.keeper_blue.draw(self.screen)
        
        # Torerkennung
        self.detect_goal()
        
        