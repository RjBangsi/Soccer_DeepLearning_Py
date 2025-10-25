import math
import pygame
import pymunk


BALL_SIZE = 50
BALL_MASS = 1
BALL_ELASTICITY = 0.9
BALL_FRICTION_COEFFICIENT = 100

class Ball:
    
    def __init__(self, fps: int, space: pymunk.Space, position: tuple, headless: bool) -> None:
        self.headless = headless
        if not self.headless:
            pass
        else:
            self.image = pygame.transform.smoothscale((pygame.image.load("images/ball.png").convert_alpha()), (BALL_SIZE, BALL_SIZE))
        self.fps = fps
        
        self.body = pymunk.Body()
        self.body.position = position
        self.body.mass = BALL_MASS
        self.body.moment = pymunk.moment_for_circle(BALL_MASS, 0, BALL_SIZE/2)
        self.shape = pymunk.Circle(self.body, BALL_SIZE/2)
        self.shape.elasticity = BALL_ELASTICITY
        space.add(self.body, self.shape)
        
    
    # Setzt den Ball an eine neue Position und stoppt seine Bewegung  
    def set_pos(self, pos: tuple) -> None:
        self.body.position = pos
        self.body.velocity = (0, 0)
        

    # Simuliert die Reibkräfte, die auf den Ball wirken    
    def apply_friction(self) -> None:
        
        # Rotationsreibung
        if abs(self.body.angular_velocity > 1):
            self.body.angular_velocity -= (BALL_FRICTION_COEFFICIENT/100)/self.fps
        else:
            self.body.angular_velocity = 0
        
        # Translationsreibung
        if self.body.velocity.length > 1:
            friction_force = pymunk.Vec2d.normalized(self.body.velocity)*(BALL_FRICTION_COEFFICIENT/self.fps)
            self.body.velocity -= friction_force
        else:
            self.body.velocity = (0, 0)
            
    def draw(self, screen: pygame.display) -> None:
        if self.headless:
            screen.blit(self.image, (self.body.position[0] - BALL_SIZE/2, self.body.position[1] - BALL_SIZE/2))
    
