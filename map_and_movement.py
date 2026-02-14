#-----------------------------------------------------//NOTES//------------------------------------------------------------------
#when reading the map file, we read it from line to line, so first we move in the width and then move to the next line.
#this would mean that, internally, given an (x,y) coord, we would first iterate over the y value, and then the x.
#Externally, we would still use the same width first and then height.
#-----------------------------------------------------//ITERABLE//------------------------------------------------------------------
#to make this object iterable, we must define a __iter__ method and a __next__ methods. the __iter__ returns the object we are iterating object (return self)
#and __next return the next object in the list, or raises a stopIteration Exception. There is no need to return the index, enumerate does it for us.
#we make sure to define the index used on __iter__ (so earch enumerate call returns a new one). while deleting it (del self.index) once we call for an index
#that does not exist.
#-----------------------------------------------------////------------------------------------------------------------------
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

def step_list_only_origins(step_list: list):
    ret_path = []
    #first, add starting node
    ret_path.append(step_list[0].origin)
    for index, value in enumerate(step_list):
        ret_path.append(value.destination)
    return ret_path

class map():
    def __init__(self, pRuta:str, pNon_Walkable_Tiles:list):
        file = open(pRuta, 'r')
        dimensions = file.readline().split('   ')
        self.height = int(dimensions[0])
        self.width = int(dimensions[1])
        self.non_walkable_tiles = pNon_Walkable_Tiles
        self.matrix = []
        line = file.readline()
        while line != '':
            line_list = line.split('   ')
            for index, sprite in enumerate(line_list):line_list[index] = int(sprite)
            self.matrix.append(line_list)
            line = file.readline()
        file.close()
        
        
    #we output the matrix following the same principle we used to read the map file.
    #we iterate over the heights and print the corresponding width-line 
    def print_map(self):
        for y in range(0, self.height):
            print_line = []
            for x in range(0, self.width):
                print_line.append(str(self[x,y]))
            print_line = '  '.join(print_line)
            print(print_line)
    
    
    def sacar_vecinos(self, coordenada):
        vecinos = []
        try:
            coordenada_x = coordenada[0] - 1 
            coordenada_y = coordenada[1]
            self[coordenada_x, coordenada_y]
            if self[coordenada_x, coordenada_y] not in self.non_walkable_tiles:
                vecinos.append(step(coordenada,(coordenada_x, coordenada_y)))
        except KeyError:
            pass
        try:
            coordenada_x = coordenada[0] + 1 
            coordenada_y = coordenada[1]
            self[coordenada_x, coordenada_y]
            if self[coordenada_x, coordenada_y] not in self.non_walkable_tiles:
                vecinos.append(step(coordenada,(coordenada_x, coordenada_y)))
        except KeyError:
            pass
        try:
            coordenada_x = coordenada[0] 
            coordenada_y = coordenada[1] - 1
            self[coordenada_x, coordenada_y]
            if self[coordenada_x, coordenada_y] not in self.non_walkable_tiles:
                vecinos.append(step(coordenada,(coordenada_x, coordenada_y)))
        except KeyError:
            pass
        try:
            coordenada_x = coordenada[0] 
            coordenada_y = coordenada[1] + 1
            self[coordenada_x, coordenada_y]
            if self[coordenada_x, coordenada_y] not in self.non_walkable_tiles:
                vecinos.append(step(coordenada,(coordenada_x, coordenada_y)))
        except KeyError:
            pass
        return vecinos
    
    def get_path(self, origin: tuple, destination: tuple):
        path_found = False
        #in the open and closed list, I will store the steps objects that will mark the origin of the node that I will evaluate
        #the other number will be the coord that provided me the current node
        open_list = []
        closed_list = []
        open_list.append(step(-1, origin))
    
        while len(open_list) != 0:
            current_node = open_list.pop(0)
            if current_node.destination == destination:
                closed_list.append(current_node)
                path_found = True
                break
            else:
                closed_list.append(current_node)
                vecinos = self.sacar_vecinos(current_node.destination)
                for vecino in vecinos:
                    if vecino not in open_list and vecino not in closed_list: #and map[vecino.destination] not in map.non_walkable_tiles:
                        open_list.append(vecino)
        if path_found:
            path = []
            current_path_node: step = closed_list.pop()
            path.append(current_path_node)
            if len(closed_list) != 0:
                while len(closed_list) != 1 or current_path_node.destination == origin:
                    new_node = closed_list.pop()
                    if new_node.destination == current_path_node.origin:
                        current_path_node = new_node
                        path.insert(0, current_path_node)
                path = step_list_only_origins(path)
        return path
    
    #SETTER AND GETTERS
    def __getitem__(self, key):
        if type(key) is not tuple:
            raise KeyError("key is not a tuple")
        if (key[0] < 0 or key[0] > self.width - 1) or (key[1] < 0 or key[1] > self.height - 1):
            raise KeyError("keys index out of bounds")
        return self.matrix[key[1]][key[0]]
    
    def __setitem__(self, key, value):
        if type(key) is not tuple:
            raise KeyError("key is not a tuple")
        if (key[0] < 0 or key[0] > self.width - 1) or (key[1] < 0 or key[1] > self.height - 1):
            raise KeyError("keys index out of bounds")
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