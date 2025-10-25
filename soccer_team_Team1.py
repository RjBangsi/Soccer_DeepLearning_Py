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
        super().__init__(team=team, task="striker", debug=False)
        
    # Gibt zurück, ob der Ball links gesehen wird
    def ball_left(self):
        # Definiert die Sichtfelder, die links vom Spieler liegen
        left = [0, 1, 2, 9]
        # Prüft alle Sichtfelder
        for i in left:
            # Prüft, ob der Ball im Sichtfeld gesehen wird
            #print(self.view_field[i][obj_dict["ball"]])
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
    

    # Gibt zurück, ob der Ball im vorderen Bereich gesehen wird
    def ball_frontview(self):
        # Definiert die Sichtfelder, die vor dem Spieler liegen
        front = [2, 3, 4]
        # Prüft alle Sichtfelder
        for i in front:
            # Prüft, ob der Ball im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["ball"]] > 0:
                return True
        return False
    
    
    # Gibt zurück, ob das eigene Tor links gesehen wird
    def own_goal_left(self):
        # Definiert die Sichtfelder, die links vom Spieler liegen
        left = [0, 1, 2, 9]
        # Prüft alle Sichtfelder
        for i in left:
            # Prüft, ob eigenes Tor im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["goal_friendly"]] > 0:
                return True
        return False
    
    
    # Gibt zurück, ob das eigene Tor rechts gesehen wird
    def own_goal_right(self):
        # Definiert die Sichtfelder, die rechts vom Spieler liegen
        right = [4, 5, 6, 7]
        # Prüft alle Sichtfelder
        for i in right:
            # Prüft, ob eigenes Tor im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["goal_friendly"]] > 0:
                return True
        return False
    
    
    # Gibt zurück, ob das eigene Tor hinten gesehen wird
    def own_goal_back(self):
        # Definiert die Sichtfelder, die rechts vom Spieler liegen
        back = [7, 8, 9]
        # Prüft alle Sichtfelder
        for i in back:
            # Prüft, ob eigenes Tor im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["goal_friendly"]] > 0:
                return True
        return False
    
    
    # Gibt zurück, ob das eigene Tor vorne gesehen wird
    def own_goal_front(self):
        # Definiert die Sichtfelder, die rechts vom Spieler liegen
        front = [2, 3, 4]
        # Prüft alle Sichtfelder
        for i in front:
            # Prüft, ob eigenes Tor im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["goal_friendly"]] > 0:
                return True
        return False
    
    
    def own_goal_dist(self):
        # Berechnet Distanz zum eigenen Tor
        all = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        # Prüft alle Sichtfelder
        value = 1000000
        for i in all:
            # Prüft, ob eigenes Tor im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["goal_friendly"]] != 0:
                value = min(value, self.view_field[i][obj_dict["goal_friendly"]])
        # Gibt minimale Distanz zurück
        return value
    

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
    
    
    # Führt die Statemachine aus, wird zyklisch aufgerufen
    def default(self):
        
        # Hier steht die if-else-Statemachine
    
        if self.ball_frontview() and self.own_goal_back():
            
            self.move_forward()
            
            if self.ball_left():
                self.turn_left()
            elif self.ball_right():
                self.turn_right()
                
        elif self.own_goal_dist() > 400:
            if self.own_goal_left():
                self.turn_left()
            elif self.own_goal_right():
                self.turn_right()
            if self.own_goal_front():
                self.move_forward()
                
        else:
            self.turn_left()
            
        

class Keeper(Player):
    
    def __init__(self, team:str):
        super().__init__(team=team, task="keeper", debug=False)
        
    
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
    

    # Gibt zurück, ob der Ball vorne gesehen wird
    def ball_frontview(self):
        # Definiert die Sichtfelder, die vor dem Spieler liegen
        front = [2, 3, 4]
        # Prüft alle Sichtfelder
        for i in front:
            # Prüft, ob der Ball im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["ball"]] > 0:
                return True
        return False
    
    
    # Gibt zurück, ob das eigene Tor links gesehen wird
    def own_goal_left(self):
        # Definiert die Sichtfelder, die links vom Spieler liegen
        left = [0, 1, 2, 9]
        # Prüft alle Sichtfelder
        for i in left:
            # Prüft, ob eigenes Tor im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["goal_friendly"]] > 0:
                return True
        return False
    
    
    # Gibt zurück, ob das eigene Tor rechts gesehen wird
    def own_goal_right(self):
        # Definiert die Sichtfelder, die rechts vom Spieler liegen
        right = [4, 5, 6, 7]
        # Prüft alle Sichtfelder
        for i in right:
            # Prüft, ob eigenes Tor im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["goal_friendly"]] > 0:
                return True
        return False
    
    
    # Gibt zurück, ob das eigene Tor hinten gesehen wird
    def own_goal_back(self):
        # Definiert die Sichtfelder, die hinter dem Spieler liegen
        back = [7, 8, 9]
        # Prüft alle Sichtfelder
        for i in back:
            # Prüft, ob eigenes Tor im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["goal_friendly"]] > 0:
                return True
        return False
    
    
    # Gibt zurück, ob das eigene Tor vorne gesehen wird
    def own_goal_front(self):
        # Definiert die Sichtfelder, die rechts vom Spieler liegen
        front = [2, 3, 4]
        # Prüft alle Sichtfelder
        for i in front:
            # Prüft, ob eigenes Tor im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["goal_friendly"]] > 0:
                return True
        return False
    
    
    # Berechnet die Distanz zum eigenen Tor
    def own_goal_dist(self):
        all = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        # Prüft alle Sichtfelder
        value = 1000000
        for i in all:
            # Prüft, ob eigenes im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["goal_friendly"]] != 0:
                value = min(value, self.view_field[i][obj_dict["goal_friendly"]])
        # Gibt den minimalen Abstand zurück
        return value
    
    
    # Berechnet die Distanz zum Ball
    def ball_dist(self):
        all = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        # Prüft alle Sichtfelder
        value = 1000000
        for i in all:
            # Prüft, ob der Ball im Sichtfeld gesehen wird
            if self.view_field[i][obj_dict["ball"]] != 0:
                value = min(value, self.view_field[i][obj_dict["ball"]])
        # Gibt den minimalen Abstand zurück
        return value
    
    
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
    
    
    # Führt die Statemachine aus, wird zyklisch aufgerufen
    def default(self):
        
        # Hier steht die if-else-Statemachine
        
        if self.ball_frontview() and self.own_goal_back() and self.own_goal_dist() < 250:
            self.move_forward()
        elif self.own_goal_dist() > 100 and self.own_goal_back():
            self.move_back()
            
        if not self.own_goal_back():
            self.turn_right()
            
        if self.ball_left():
            self.move_left()
        if self.ball_right():
            self.move_right()
    
    