import curses.panel

#TODO
#we need a way to divide the console between all the windows we create.
#every one of these windows should manage its own size, what they show, and be able to add things to that.
class ncurses_window:
    def __init__(self, pWidth, pHeight, pStart_x, pStart_y):
        #given width and height are NOT including the border, so we add one more space
        self.width = pWidth + 1
        self.height = pHeight + 1
        self.start_x = pStart_x
        self.start_y = pStart_y
        
        #initialize the logical matrix
        self.internal_matrix = [["" for x in self.width] for y in self.height]
        
        #with the internal matrix generate the information needed