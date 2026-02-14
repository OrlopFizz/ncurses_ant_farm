import curses
import random
import time
from timer_class import timer
import map_and_movement

#EL SISTEMA DE COORDENADAS PARA ACCEDER AL MAPA Y PARA ESCRIBIR EN CURSES SIGUE CONVENCION Y , X, PRIMERO DEBEMOS MARCAR LA LINEA, Y LUEGO LA COLUMNA X.
class Entity:
    def __init__(self, p_sprite:str, posicion:tuple, map: map_and_movement.map):
        self.sprite = p_sprite
        self.posicion = posicion
        self.action = None
        self.hunger = 100
        
        #put entity on the map
        map[posicion] = 0
    
    def change_pos(self, new_position, map: map_and_movement.map):
        self.posicion = new_position
        map[new_position] = 0 #TODO MAGIC NUMBER have to define a better way for entities to know what represents them logically and graphically
    
    def execute_action(self):
        if self.action is not None:
            action_result = self.action.execute(self)
            if action_result == -1:
                self.action = None

class Move:
    def __init__(self, vieja_posicion: tuple, nueva_posicion:tuple, map: map_and_movement.map):
        self.vieja_posicion = vieja_posicion
        self.nueva_posicion = nueva_posicion
        self.path = map.get_path(vieja_posicion, nueva_posicion)
        self.path_pos = 0
    
    def get_next_position(self):
        if len(self.path) != 0:
            return self.path.pop(0)
    
    def execute(self, entity: Entity):
        new_entity_pos = self.get_next_position()
        if new_entity_pos is not None:
            entity.change_pos(new_entity_pos, map_mat)
            return 0
        else:
            return -1

def dibujar_mapa_en_el_terminal(screen:curses.window, map_mat: map):
    tile_dict = {
        0: '@',
        1: ';',
        2: 'T',
        3: 'G'
    }
    for y, line in enumerate(map_mat):
        for x, sprite in enumerate(line):
            screen.addstr(y, x * 2, tile_dict[sprite])

def draw_entity(screen:curses.window, entity: Entity):
    screen.addstr(entity.posicion[1], entity.posicion[0] * 2, entity.sprite)

def mover_personaje_pc(screen:curses.window, entity: Entity, key, mat_lines:int , mat_cols:int):
    new_coords = None
    if key == 258:
        screen.clear()
        new_coords = (entity.posicion[0], min(entity.posicion[1] + 1, mat_lines-1))
    if key == 259:
        screen.clear()
        new_coords = (entity.posicion[0], max(entity.posicion[1] - 1, 0))
    if key == 260:  
        screen.clear()
        new_coords = (max(entity.posicion[0] - 1, 0), entity.posicion[1])
    if key == 261:
        screen.clear()
        new_coords = (min(entity.posicion[0] + 1, mat_cols-1), entity.posicion[1])
    return Move(new_coords, entity)

def draw_entity_info(screen:curses.window, entity:Entity):
    screen.addstr(0,0,f"Hunger: {entity.hunger}")
    
def write_on_window(screen: curses.window, string:str, pos_y:int, pos_x:int):
    screen.addstr(pos_y, pos_x, string)

if __name__ == "__main__":
    #Create logical map
    map_mat = map_and_movement.map(r"C:\Users\Alejandro\Documents\python_scripts\prueba_AI_ncurses\mapa_1.txt", [2])
    
    curses.initscr()
    
    stdscr = curses.newwin(map_mat.height, 2*map_mat.width) #sim window
    stdscr_2 = curses.newwin(map_mat.height, 100, 0, 2*map_mat.width) #character info
    curses.noecho()
    curses.cbreak()
    curses.curs_set(0)
    stdscr.keypad(True)
    
    stdscr.nodelay(True)
    ejecutar = True
    player_ent = Entity('@', (0,0), map_mat)
    player_ent.action = Move(player_ent.posicion, (5, 7), map_mat)
    
    refresh_timer = timer(1)
    
    entity_list = [player_ent]
    
    while ejecutar:
        refresh_timer.start()

        key = stdscr.getch()
        if key == 32: #spacebar
            ejecutar = False
            
        #recorrer todas las entidades, y generar el proceso 
        for entity in entity_list:
            entity.execute_action()
        
        #dibujar el estado actual del mapa
        dibujar_mapa_en_el_terminal(stdscr, map_mat)
                
        #escribir caracteristicas de entidad
        draw_entity_info(stdscr_2, player_ent)
        
        stdscr.refresh()
        stdscr_2.refresh()
        
        refresh_timer.stop();
        write_on_window(stdscr_2, f"time elapsed: {refresh_timer.time_elapsed} seconds", 1, 0)

    curses.flash()
    curses.endwin()
    print("proceso terminado")