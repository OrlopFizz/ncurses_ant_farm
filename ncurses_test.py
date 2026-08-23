import curses
import random
import time
import os
from timer_class import timer
import map_and_movement
from windows import ncurses_window

#EL SISTEMA DE COORDENADAS PARA ACCEDER AL MAPA Y PARA ESCRIBIR EN CURSES SIGUE CONVENCION Y , X, PRIMERO DEBEMOS MARCAR LA LINEA, Y LUEGO LA COLUMNA X.
class Entity:
    def __init__(self, p_logical_sprite:int, p_sprite:str,posicion:tuple, pNon_Walkable_Tiles: list):
        self.sprite = p_sprite
        self.non_walkable_tiles = pNon_Walkable_Tiles
        self.logical_sprite = p_logical_sprite
        self.posicion = posicion
        self.action = None
        self.hunger = 100

    def change_pos(self, new_position, map: map_and_movement.map):
        map.move_element(self.posicion, new_position, 2)
        self.posicion = new_position
    
    def generate_new_action(self):
        self.action = Move(self.posicion, get_random_walkable_cell(map_mat, entity), map_mat, self.non_walkable_tiles)
        if len(self.action.path) == 0: #we generated an action the entity cannot perform. generate another one
            self.generate_new_action()
    
    def execute_action(self):
        if self.action is not None:
            action_result = self.action.execute(self)
            if action_result == -1:
                self.action = None
            return action_result
        return -1

class Move:
    def __init__(self, vieja_posicion: tuple, nueva_posicion:tuple, map: map_and_movement.map, pNon_Walkable_Tiles: list):
        if vieja_posicion == nueva_posicion:
            raise ValueError("La nueva posicion es igual a la vieja posicion")
        self.vieja_posicion = vieja_posicion
        self.nueva_posicion = nueva_posicion
        self.map = map
        self.path_pos = 0
        self.path = self.map.get_path(vieja_posicion, nueva_posicion, pNon_Walkable_Tiles)
        self.waited = False
    
    def get_next_position(self):
        if len(self.path) != 0:
            return self.path.pop(0)
    
    def execute(self, entity: Entity):
        new_entity_pos = self.get_next_position()
        if new_entity_pos is not None:
            if self.map[new_entity_pos][2] != -1: #if my path is blocked by an entity
                if self.waited == True:
                    #recalculate a new path from where we are now to the same place
                    self.path = self.map.get_path(entity.posicion, self.nueva_posicion, entity.non_walkable_tiles)
                    self.waited = False
                    return self.execute(entity)
                else:
                    self.path.insert(0, new_entity_pos) #wait, add new pos back
                    self.waited = True
            else:
                entity.change_pos(new_entity_pos, map_mat)
            return 0
        else:
            return -1
    
    def __str__(self):
        return f"moving from ({self.vieja_posicion[0] + 1}, {self.vieja_posicion[1] + 1}) to ({self.nueva_posicion[0] + 1}, {self.nueva_posicion[1] + 1})"

def dibujar_mapa_en_el_terminal(screen:curses.window, map_mat: map_and_movement.map):
    tile_dict = {
        0: '@',
        1: ';',
        2: 'T',
        3: 'G',
        4: '%'
    }
    for y, line in enumerate(map_mat):
        for x, layers in enumerate(line):
            screen.addstr(y, x * 2, tile_dict[map_mat[x,y].get_seen_tile()])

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

def draw_entity_info(screen:curses.window, entity:Entity, screen_pos: int):
    screen.addstr(screen_pos, 0, f"current position: {entity.posicion}")
    screen.addstr(screen_pos+1, 0, f"action ent 1: {str(entity.action)}")

def write_on_window(screen: curses.window, string:str, pos_y:int, pos_x:int):
    screen.addstr(pos_y, pos_x, string)

#TODO SHIT name! change this
def write_window_on_window(screen: curses.window, window: ncurses_window):
    for x in range(0, window.width):
        for y in range(0, window.height):
            screen.addstr(y, x, window[x, y])

def get_random_walkable_cell(map_mat:map_and_movement.map, entity: Entity):
    #brute force, get random cells until we get a walkable tile
    random.seed(time.time_ns())
    random_line = random.randrange(0, map_mat.height)
    random_cell = random.randrange(0, map_mat.width)
    while entity.non_walkable_tiles in map_mat[random_cell, random_line] or (random_cell, random_line) == entity.posicion:
        random_cell = random.randrange(0, map_mat.width)
    return (random_cell, random_line)

if __name__ == "__main__":
    #Create logical map
    #TODO map should be able to write itself into the world/sim windows. and the world sim window should be able to hold maps as big or as small as needed.
    #i.e. if a whole map is is smaller than the window. the window will fit as much of the map as possible. if it is bigger, then the camera movement mechanic
    #comes into play for the player to explore
    map_mat = map_and_movement.map("mapa_1.txt")

    #set proper size
    #gw.getActiveWindow().resizeTo(map_mat.height, 2*map_mat.width + 100 + 20)
    #gw.getActiveWindow().resizeTo(100, 100)
    
    curses.initscr()
    #curses.resize_term(map_mat.height, 2*map_mat.width + 100 + 20)
    
    stdscr = curses.newwin(20, 20)
    #stdscr = curses.newwin(map_mat.height, 2*map_mat.width) #sim window
    #stdscr_2 = curses.newwin(map_mat.height, 100, 0, 2*map_mat.width) #Log
    #stdscr_3 = curses.newwin(map_mat.height, 20, 0, 2*map_mat.width + 100) #simulation info

    main_window = ncurses_window(2*map_mat.width, map_mat.height)
    #log_window = ncurses_window(100, map_mat.height)
    #simulation_window = ncurses_window(20, map_mat.height)

    curses.noecho()
    curses.cbreak()
    curses.curs_set(0)
    stdscr.keypad(True)
    stdscr.clear()
    #stdscr_2.clear()
    #stdscr_3.clear()
    stdscr.refresh()
    #stdscr_2.refresh()
    #stdscr_3.refresh()
    
    """     #DEBUG creating windows
    win_1 = ncurses_window(7, 7, '#')
    win_1.write_to_window("hola")

    win_2 = ncurses_window(7, 7, '#')
    win_2.write_to_window("hola2")
    
    current_window = win_1

    while True:
        write_on_window(stdscr, current_window)
        stdscr.refresh()
        key = stdscr.getch()
        if key == 32:
            current_window = win_2 """

    stdscr.nodelay(True)
    ejecutar = True
    ent_1 = Entity(0,'@', (0,0), [2, 3])
    ent_2 = Entity(4, '%', (1, 4), [2, 3])
    
    refresh_timer = timer(0.5)
    
    entity_list = [ent_1, ent_2]
    map_mat.add_entities_to_map(entity_list)
    #put all entities on the map
    #DEBUGGING step into every frame
    DEBUG = False
    frame_number = 0
    while ejecutar:
        refresh_timer.start()

        key = stdscr.getch()
        if key == 27: #spacebar
            ejecutar = False
            
        #for all entities, execute their actions
        for entity in entity_list:
            action_result = entity.execute_action()
            if action_result == -1:
                #generate new action, the first step will be executed next refresh
                #TODO
                # still telling the entities to generate their actions. entities should do this on their own. Entities should only return if they could
                #execute or create their action, or if there was some error.
                entity.generate_new_action()
        #dibujar el estado actual del mapa
        #dibujar_mapa_en_el_terminal(stdscr, map_mat)
        
        refresh_timer.stop()

        """
        #escribir caracteristicas de entidad
        draw_entity_info(stdscr_2, ent_1, 0)
        #draw_entity_info(stdscr_2, ent_2, 2)
        write_on_window(stdscr_3, f"time elapsed: {refresh_timer.time_elapsed} seconds", 0, 0)
        write_on_window(stdscr_3, f"passed frames: {frame_number}", 1, 0)
        """

        main_window.write_to_window("main_window")
        #log_window.write_to_window("log_window")
        #simulation_window.write_to_window("simulation_window")
        write_window_on_window(stdscr, main_window)
        #write_window_on_window(stdscr_2, log_window)
        #write_window_on_window(stdscr_3, simulation_window)
        #REFRESH: update screens, stop timers
        stdscr.refresh()
        #stdscr_2.refresh()
        #stdscr_3.refresh()
        
        #DEBUGGER space to activate every refresh
        key = stdscr.getch()
        while key != 32 and DEBUG: #if SPACEBAR and DEBUG
            key = stdscr.getch()
        frame_number+=1

    curses.flash()
    curses.endwin()
    print("proceso terminado")