#-----------------------------------------------------//NOTES//------------------------------------------------------------------
#when reading the map file, we read it from line to line, so first we move in the width and then move to the next line.
#this would mean that, internally, given an (x,y) coord, we would first iterate over the y value, and then the x.
#Externally, we would still use the same width first and then height.
#-----------------------------------------------------//ITERABLE//---------------------------------------------------------------
#to make this object iterable, we must define a __iter__ method and a __next__ methods. the __iter__ returns the object we are iterating object (return self)
#and __next return the next object in the list, or raises a stopIteration Exception. There is no need to return the index, enumerate does it for us.
#we make sure to define the index used on __iter__ (so earch enumerate call returns a new one). while deleting it (del self.index) once we call for an index
#that does not exist.
#-----------------------------------------------------////------------------------------------------------------------------
import xml.etree.ElementTree as ET
import pathlib
import sys
class step:
    def __init__(self, pOrigin:tuple, pDestination:tuple):
        self.origin = pOrigin
        self.destination = pDestination
    def __eq__(self, other):
        if isinstance(other, step):
            return self.destination == other.destination
        return False
    def __str__(self):
        return f"({self.origin}, {self.destination})"
    def __repr__(self):
        return f"({self.origin}, {self.destination})"
    
    @classmethod
    def step_list_only_origins(cls, step_list: list):
        ret_path = []
        #first, add starting node
        ret_path.append(step_list[0].origin)
        for index, value in enumerate(step_list):
            ret_path.append(value.destination)
        return ret_path[1:]

class map_layers:
    def __init__(self):
        self.layers = [-1, -1, -1]
    
    def __init__(self, p_layer: list):
        if len(p_layer) != 3:
            raise ValueError(f"Created layer should be of lenght 3, but length of {len(p_layer)} given")
        self.layers = p_layer
    
    def __init__(self, p_layer_value: list, p_layer_index):
        if p_layer_index < 0 or p_layer_index > 2:
            raise IndexError(f"Only indexes between 0 and 2 are valid, but the index given was {p_layer_index}")
        self.layers = [-1, -1, -1]
        self.layers[p_layer_index] = p_layer_value
    
    def get_seen_tile(self):
        for i in range(2, -1, -1):
            current_element = self.layers[i]
            if current_element != -1:
                return current_element
    
    def empty_out_layer(self, p_layer_index):
        self.layers[p_layer_index] = -1
    
    def __getitem__(self, p_layer_index):
        if p_layer_index < 0 or p_layer_index > 2:
            raise IndexError(f"Only indexes between 0 and 2 are valid, but the index given was {p_layer_index}")
        return self.layers[p_layer_index]
    
    def __setitem__(self, p_layer_index, new_layer_value):
        if p_layer_index < 0 or p_layer_index > 2:
            raise IndexError(f"Only indexes between 0 and 2 are valid, but the index given was {p_layer_index}")
        self.layers[p_layer_index] = new_layer_value
    
    def __repr__(self):
        return self.layers.__repr__()
    
    def __str__(self):
        return self.layers.__str__()
    
    def __contains__(self, item: list):
        for i in self.layers:
            if i in item:
                return True
        return False
    
    @classmethod
    def string_list_to_map_layers_list(cls, string_list: list):
        ret_list = []
        for element in string_list:
            new_layer = map_layers(int(element), 0)
            ret_list.append(new_layer)
        return ret_list

class map():
    def __init__(self, pRuta:str):
        pRuta = pathlib.Path(__file__).parent.joinpath(pRuta)
        file = open(pRuta, 'r')
        self.matrix = []
        
        #to read the background layer from the file, we read lines until we find a line with only a skipline
        line = file.readline()
        while line != '\n':
            new_line = line.split('   ')
            self.matrix.append(map_layers.string_list_to_map_layers_list(new_line))
            line = file.readline()
        self.height = len(self.matrix)
        self.width = len(self.matrix[0])
        
        ruta_objetos = file.readline()
        ruta_objetos = ruta_objetos.removeprefix("objects=")
        
        self.read_objects_file(ruta_objetos)
        
        file.close()
    
    def sacar_vecinos(self, coordenada, pNon_Walkable_Tiles):
        vecinos = []
        try:
            coordenada_x = coordenada[0] - 1 
            coordenada_y = coordenada[1]
            self[coordenada_x, coordenada_y]
            if self[coordenada_x, coordenada_y].get_seen_tile() not in pNon_Walkable_Tiles and self[coordenada_x, coordenada_y][2] == -1:
                vecinos.append(step(coordenada,(coordenada_x, coordenada_y)))
        except IndexError:
            pass
        try:
            coordenada_x = coordenada[0] + 1 
            coordenada_y = coordenada[1]
            self[coordenada_x, coordenada_y]
            if self[coordenada_x, coordenada_y].get_seen_tile() not in pNon_Walkable_Tiles and self[coordenada_x, coordenada_y][2] == -1:
                vecinos.append(step(coordenada,(coordenada_x, coordenada_y)))
        except IndexError:
            pass
        try:
            coordenada_x = coordenada[0] 
            coordenada_y = coordenada[1] - 1
            self[coordenada_x, coordenada_y]
            if self[coordenada_x, coordenada_y].get_seen_tile() not in pNon_Walkable_Tiles and self[coordenada_x, coordenada_y][2] == -1:
                vecinos.append(step(coordenada,(coordenada_x, coordenada_y)))
        except IndexError:
            pass
        try:
            coordenada_x = coordenada[0] 
            coordenada_y = coordenada[1] + 1
            self[coordenada_x, coordenada_y]
            if self[coordenada_x, coordenada_y].get_seen_tile() not in pNon_Walkable_Tiles and self[coordenada_x, coordenada_y][2] == -1:
                vecinos.append(step(coordenada,(coordenada_x, coordenada_y)))
        except IndexError:
            pass
        return vecinos
    
    def get_path(self, origin: tuple, destination: tuple, pNon_Walkable_Tiles: list):
        path_found = False
        #in the open and closed list, I will store the steps objects that will mark the origin of the node that I will evaluate
        #the other number will be the coord that provided me the current node
        open_list = []
        closed_list = []
        open_list.append(step(-1, origin))
    
        path = []
        while len(open_list) != 0:
            current_node = open_list.pop(0)
            if current_node.destination == destination:
                closed_list.append(current_node)
                path_found = True
                break
            else:
                closed_list.append(current_node)
                vecinos = self.sacar_vecinos(current_node.destination, pNon_Walkable_Tiles)
                for vecino in vecinos:
                    if vecino not in open_list and vecino not in closed_list:
                        open_list.append(vecino)
        if path_found:
            current_path_node: step = closed_list.pop()
            path.append(current_path_node)
            if len(closed_list) != 0:
                while len(closed_list) != 1 or current_path_node.destination == origin:
                    new_node = closed_list.pop()
                    if new_node.destination == current_path_node.origin:
                        current_path_node = new_node
                        path.insert(0, current_path_node)
                path = step.step_list_only_origins(path)
        return path
    
    #TODO when objects move, they are deleting each other, find a way to manage this
    def move_element(self, old_position: tuple, new_position: tuple, p_layer_index: int):
        self[new_position][p_layer_index] = self[old_position][p_layer_index]
        self[old_position].empty_out_layer(p_layer_index)
    
    def read_objects_file(self, ruta_objetos: str):
        if sys.platform == "linux":
            ruta_objetos = ruta_objetos.replace("\\", "/")
        ruta_objetos = pathlib.Path(__file__).parent.joinpath(ruta_objetos)
        
        file = open(ruta_objetos, 'r')
        root = ET.fromstring(file.read())
        for child in root:
            object_elements = {}
            for obj_param in child:
                object_elements[obj_param.tag] = int(obj_param.text)
            self[object_elements["pos_x"], object_elements["pos_y"]][1] = object_elements["sprite"] #set it in the object layer 
        
        file.close()
    
    def add_entities_to_map(self, entities_list:list):
        for entity in entities_list:
            self[entity.posicion][2] = entity.logical_sprite
    
    #SETTER AND GETTERS
    def __getitem__(self, key):
        if type(key) is not tuple:
            raise IndexError("key is not a tuple")
        if (key[0] < 0 or key[0] > self.width - 1) or (key[1] < 0 or key[1] > self.height - 1):
            raise IndexError("keys index out of bounds")
        return self.matrix[key[1]][key[0]]
    
    def __setitem__(self, key, value):
        if type(key) is not tuple:
            raise IndexError("key is not a tuple")
        if (key[0] < 0 or key[0] > self.width - 1) or (key[1] < 0 or key[1] > self.height - 1):
            raise IndexError("keys index out of bounds")
        if (type(value) is not tuple):
            raise IndexError("new value is not a tuple")
        self.matrix[key[1]][key[0]] = value
    
    #ITERABLE METHODS
    def __iter__(self):
        #set iterable variables
        self.index = 0
        return self
    
    def __next__(self):
        if self.index >= self.height:
            del self.index
            raise StopIteration()
        ret_object = self.matrix[self.index]
        self.index += 1
        return ret_object