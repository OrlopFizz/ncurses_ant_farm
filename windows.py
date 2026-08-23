#TODO
#we need a way to divide the console between all the windows we create.
#every one of these windows should manage its own size, what they show, and be able to add things to that.
#TODO windows should be able to create their ncurses windows, and write to them
class ncurses_window:
    def __init__(self, pWidth, pHeight):
        #given width and height are NOT including the border, so we add two more space
        self.width = pWidth + 2
        self.height = pHeight + 2
        
        #initialize the logical matrix
        self.internal_matrix = [["" for x in range(0, self.width)] for y in range(0, self.height)]
        
        #1. add the border.
        border_y = [0, self.height - 1]
        border_x = [0, self.width - 1]
        
        #set the corners of the border
        self.internal_matrix[0][0] = "\u250C"
        self.internal_matrix[0][self.width - 1] = "\u2510"
        self.internal_matrix[self.height - 1][0] = "\u2514"
        self.internal_matrix[self.height - 1][self.width - 1] = "\u2518" 
        #set the internal lines
        for x in range(1, self.width - 1):
            self.internal_matrix[0][x] = "\u2500"
            self.internal_matrix[self.height - 1][x] = "\u2500"
        for y in range(1, self.height - 1):
            self.internal_matrix[y][0] = "\u2502"
            self.internal_matrix[y][self.width - 1] = "\u2502"
        
        self.writable_space = [(1 ,self.width - 2), (1, self.height - 2)] #define the actual writable zone for this window
    
    def write_to_window(self, string:str):
        #we write into the window, starting from the start of the writable zones
        #if the string we want to write is larger than the line we are writing in, we continue in the next line
        #we also call carriage returns with '\n', ie: if the line we want to write has a \n in the middle
        #we continue on the next line
        
        if (self.width - 2) * (self.height - 2) < len(string):
            raise ValueError("The string does not fit on the window")
        
        current_x = self.writable_space[0][0]
        current_y = self.writable_space[1][0]
        for char in string:
            if current_y > self.writable_space[1][1]: #llegamos al final del archivo
                break
            if current_x > self.writable_space[0][1]:
                current_y += 1
                current_x = 1
            self.internal_matrix[current_y][current_x] = char
            current_x += 1

    def __getitem__(self, key):
        if type(key) is not tuple:
            raise IndexError("key is not a tuple")
        if (key[0] < 0 or key[0] > self.width - 1) or (key[1] < 0 or key[1] > self.height - 1):
            raise IndexError("keys index out of bounds")
        return self.internal_matrix[key[1]][key[0]]
