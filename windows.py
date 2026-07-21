import curses.panel

#TODO
#we need a way to divide the console between all the windows we create.
#every one of these windows should manage its own size, what they show, and be able to add things to that.
class ncurses_window:
    def __init__(self, pWidth, pHeight, pStart_x, pStart_y):
        self.width = pWidth
        self.height = pHeight
        self.start_x = pStart_x
        self.start_y = pStart_y