'''
SOCCER-GAME
'''

import math
import pygame
import pymunk
import pymunk.pygame_util

from Playground import Playground
from Ball import Ball
from Player import Player

# Füge die Teams ins Game ein. Importiere dazu die beiden zugehörigen Team-Dateien (z.B. soccer_team_ManualControl.py) und weise jedem Team eine Farbe zu.
import soccer_team_Team1 as team_purple
import soccer_team_ManualControl as team_blue

# Anzeigen der Debug-Ansicht von pymunk (!Nicht die Sehfeldmodelle der Spieler)
DEBUG = False

# Fenstergröße, selbe Größe wie Hintergrundbild des Spielfelds
SCREEN_DIMENSIONS = (1395, 880)
# Framerate
FPS = 120


if __name__ == "__main__":
    
    pygame.init()
    
    # Spiel-Fenster anlegen
    screen = pygame.display.set_mode(SCREEN_DIMENSIONS)
    pygame.display.set_caption("Soccer")
    image = pygame.image.load("images/ball.png")
    pygame.display.set_icon(image)

    # pymunk Space als Simulationsraum erstellen
    space = pymunk.Space()
    static_body = space.static_body
    draw_options = pymunk.pygame_util.DrawOptions(screen)

    # Clock für kontrollierte Framerate
    clock = pygame.time.Clock()

    # Erstelle Entitäten (Spielfeld, Spieler)
    playground = Playground(space, screen, SCREEN_DIMENSIONS, FPS)
    striker_purple = team_purple.Striker(team="purple")
    keeper_purple = team_purple.Keeper(team="purple")
    striker_blue = team_blue.Striker(team="blue")
    keeper_blue = team_blue.Keeper(team="blue")
    playground.init_players(striker_purple, keeper_purple, striker_blue, keeper_blue)
    
    # Spiel-Loop
    run = True
    while run:
        
        # Event handler
        for event in pygame.event.get():
            
            # Game beenden
            if event.type == pygame.QUIT:
                run = False
                break
            
            # Event: Taste gedrückt
            if event.type == pygame.KEYDOWN:
                
                # Leertaste: Spielfeldaufstellung zurücksetzen
                if event.key == pygame.K_SPACE:
                    playground.reset_pos()
        
        
        # Übergeordnete Spielflusskontrolle am laufen halten
        playground.loop()
        
               
        if DEBUG:
            space.debug_draw(draw_options)
        pygame.display.update()
        
        # Spiel mit gewünschter Framerate aktualisieren
        clock.tick(FPS)
        space.step(1/FPS)

    # Programm beenden            
    pygame.quit()
