import math
import pygame
import pymunk

from Player import Player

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

class Striker(Player):
    
    def __init__(self, team: str):
        super().__init__(team=team, task="striker", debug=True)
        
    # Gibt zurück, ob der Ball links gesehen wird
    def ball_left(self):
        # Definiert die Sichtfelder, die links vom Spieler liegen
        left = [0, 1, 2, 9]
        # Prüft alle Sichtfelder
        for i in left:
            # Prüft, ob der Ball im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["ball"]] > 0:
                return True
        return False
    
    
    # Gibt zurück, ob der Ball rechts gesehen wird
    def ball_right(self):
        # Definiert die Sichtfelder, die rechts vom Spieler liegen
        right = [4, 5, 6, 7]
        # Prüft alle Sichtfelder
        for i in right:
            # Prüft, ob der Ball im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["ball"]] > 0:
                return True
        return False
    
    
    # Gibt zurück, ob der Ball vorne gesehen wird
    def ball_front(self):
        # Prüft, ob der Ball im vorderen Sichtfeld gesehen wird
        if self.view_field[3][obj_dict["ball"]] > 0:
            return True
        return False

    
    # Führt die Statemachine aus, wird zyklisch aufgerufen
    def default(self):
        
        # Hier steht die if-else-Statemachine
        
        # Beobachtungen der Sehfelder ausgeben
        print(self.get_obs_string())
        
        
        if self.ball_left():
            self.turn_left()
        elif self.ball_right():
            self.turn_right()
            
        if self.ball_front():
            self.move_forward()
        

class Keeper(Player):
    
    def __init__(self, team:str):
        super().__init__(team=team, task="keeper", debug=True)
        
    
    # Gibt zurück, ob der Ball links gesehen wird
    def ball_left(self):
        # Definiert die Sichtfelder, die links vom Spieler liegen
        left = [0, 1, 2, 9]
        # Prüft alle Sichtfelder
        for i in left:
            # Prüft, ob der Ball im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["ball"]] > 0:
                return True
        return False
    
    
    # Gibt zurück, ob der Ball rechts gesehen wird
    def ball_right(self):
        # Definiert die Sichtfelder, die rechts vom Spieler liegen
        right = [4, 5, 6, 7]
        # Prüft alle Sichtfelder
        for i in right:
            # Prüft, ob der Ball im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["ball"]] > 0:
                return True
        return False
    
    
    # Gibt zurück, ob der Ball vorne gesehen wird
    def ball_front(self):
        # Prüft, ob der Ball im vorderen Sichtfeld gesehen wird
        if self.view_field[3][obj_dict["ball"]] > 0:
            return True
        return False
    
    
    # Führt die Statemachine aus, wird zyklisch aufgerufen
    def default(self):
        
        # Hier steht die if-else-Statemachine
        
        if self.ball_left():
            self.turn_left()
        elif self.ball_right():
            self.turn_right()
        
    