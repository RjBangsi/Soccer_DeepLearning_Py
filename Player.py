import math
import pygame
import pymunk

PLAYER_SIZE = 70
PLAYER_MASS = 70
PLAYER_ELASTICITY = 0.6
PLAYER_MAX_VELOCITY = 400
PLAYER_MAX_ANGLE_VELOCITY = 3
PLAYER_ACCELERATION = 100000
PLAYER_FRICTION_COEFFICIENT = 1000


class Player:
    
    def __init__(self, team: str, task: str, debug: bool, headless : bool) -> None:
        self.headless = headless
        print(f"Player In Stricker headless: {self.headless}")
        if debug:
            self.image = pygame.transform.smoothscale((pygame.image.load("images/"+task+"_"+team+"_debug.png").convert_alpha()), (PLAYER_SIZE*10, PLAYER_SIZE*10))
            self.image = pygame.transform.smoothscale_by(self.image, 3.0/10)
        if self.headless == False:
            print("[ENABLED HEADLESS]")
        else: 
            self.image = pygame.transform.smoothscale((pygame.image.load("images/"+task+"_"+team+".png").convert_alpha()), (PLAYER_SIZE, PLAYER_SIZE))

        #self.image = pygame.transform.smoothscale((pygame.image.load("images/"+task+"_"+team+".png").convert_alpha()), (PLAYER_SIZE, PLAYER_SIZE))

        self.action = [0, 0, 0]
        
        self.view_field = [[0 for x in range(7)] for y in range(10)]
        
        self.body = pymunk.Body()
        self.body.position = (0, 0)
        self.body.mass = PLAYER_MASS
        self.body.moment = pymunk.moment_for_box(PLAYER_MASS, (PLAYER_SIZE, PLAYER_SIZE))
        self.shape = pymunk.Poly(self.body, ((-PLAYER_SIZE/2, -PLAYER_SIZE/2), (-PLAYER_SIZE/2, PLAYER_SIZE/2), (PLAYER_SIZE/2, PLAYER_SIZE/2), (PLAYER_SIZE/2, -PLAYER_SIZE/2)))
        self.shape.elasticity = PLAYER_ELASTICITY
        self.team = team
        
        
    # Legt den Space fest, in welchem der Spieler simuliert wird   
    def set_space(self, space: pymunk.Space) -> None:
        space.add(self.body, self.shape)
        
    
    # Legt die Framerate fest, mit welcher der Spieler simuliert wird
    def set_fps(self, fps: int) -> None:
        self.fps = fps
        
    
    # Setzt den Spieler an eine neue Position und stoppt alle Bewegungen
    def set_pos(self, pos: tuple) -> None:
        self.body.position = pos
        self.body.velocity = (0, 0)
        
    
    # Setzt die Ausrichtung/den Winkel des Spielers in Grad
    def set_angle(self, angle: float) -> None:
        self.body.angle = math.radians(angle)
        
        
    # Setzt Werte in der Sichtfeld-Matrix
    def set_view_field(self, field: int, entity: str, dist: int) -> None:
        for i in range(10):
            self.view_field[i][entity] = 0
        self.view_field[field][entity] = dist
    
    
    # Simuliert Reibungskräfte für den Spieler
    def apply_friction(self) -> None:
        
        # Rotationsreibung
        if abs(self.body.angular_velocity > 1):
            self.body.angular_velocity -= (PLAYER_FRICTION_COEFFICIENT/100)/self.fps
        else:
            self.body.angular_velocity = 0
        
        # Translationsreibung
        if self.body.velocity.length > 1:
            friction_force = pymunk.Vec2d.normalized(self.body.velocity)*(PLAYER_FRICTION_COEFFICIENT/self.fps)
            self.body.velocity -= friction_force
        else:
            self.body.velocity = (0, 0)    
        
    
    # Stellt den Spieler grafisch dar
    def draw(self, screen: pygame.display) -> None:
        angle = math.degrees(-self.body.angle)
        if self.headless: 
            rotated_image = pygame.transform.rotate(self.image, angle)
            image_rect = rotated_image.get_rect(center=self.body.position)
            screen.blit(rotated_image, image_rect.topleft)
    
    
    # Führt die angewiesenen Bewegungen aus, wird zyklisch aufgerufen
    def make_action(self):
        
        if self.body.velocity.length < PLAYER_MAX_VELOCITY:
            if self.action[0] == 1:
                self.body.apply_force_at_local_point((0, -PLAYER_ACCELERATION), (0, 0))
            elif self.action[0] == 2:
                self.body.apply_force_at_local_point((0, PLAYER_ACCELERATION), (0, 0))
            if self.action[1] == 1:
                self.body.apply_force_at_local_point((PLAYER_ACCELERATION, 0), (0, 0))
            elif self.action[1] == 2:
                self.body.apply_force_at_local_point((-PLAYER_ACCELERATION, 0), (0, 0))
        if self.action[2] == 1:
            self.body.angle -= PLAYER_MAX_ANGLE_VELOCITY/self.fps
        elif self.action[2] == 2:
            self.body.angle += PLAYER_MAX_ANGLE_VELOCITY/self.fps
        # Reset action tuple
        self.action = [0, 0, 0]
        
    
    # Führt die Statemachine aus, wird zyklisch durch Playground->loop() aufgerufen
    def default(self) -> None:
        # Diese Funktion muss von den Soccer-Teams als erbende Klassen implementiert werden
        pass
    
    
    # move
    def move_forward(self):
        self.action[0] = 1

    def move_back(self):
        self.action[0] = 2

    def move_right(self):
        self.action[1] = 1

    def move_left(self):
        self.action[1] = 2

    # turn
    def turn_right(self):
        self.action[2] = 2

    def turn_left(self):
        self.action[2] = 1
    
    
    # Gibt die Beobachtungen in einer Tabellenform als String zurück, 7 Sichtfelder nach vorne, 3 nach hinten
    def get_obs_string(self) -> str:
        columns = ["ball", "goalf", "goale", "wall", "plf", "ple_s", "ple_k"]
        result = ""
        for entity in range(7):
            result += "\t" + columns[entity]
        for field in range(10):
            result += "\n" + str(field)
            for entity in range(7):
                result += "\t" + str(self.view_field[field][entity])
        return result
    
    def set_playground(self, playground):
        self.playground = playground


    def extract_state(self):
        max_dist = 1200
        max_vel = 400
        fov = [(cell / max_dist) if cell > 0 else 0.0 for row in self.view_field for cell in row]

        angle = round(math.degrees(self.body.angle)) % 360
        angle_rad = math.radians(angle)
        angle_sin = math.sin(angle_rad)
        angle_cos = math.cos(angle_rad)

        vx = self.body.velocity.x / max_vel
        vy = self.body.velocity.y / max_vel

        return fov + [angle_sin, angle_cos, vx, vy]
    
    
    
    def set_discrete_action(self, action):
        """
        Sets the player's current action.
        :param action: A list or tuple [forward, side, rotate]
        """
        self.action = action  # Example: [1, 0, 2]
