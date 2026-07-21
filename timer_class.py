import time

ONE_SECOND_NS_GLOBAL = 1000000000

class timer:
    #set_rate given in seconds
    def __init__(self, pSet_Rate):
        self.start_time_ns = 0
        self.end_time_ns = 0
        self.time_elapsed_ns = 0
        self.time_elapsed = 0
        self.set_rate = pSet_Rate * ONE_SECOND_NS_GLOBAL
    
    def start(self):
        self.end_time_ns = 0
        self.time_elapsed_ns = 0
        self.time_elapsed = 0
        self.start_time_ns = time.time_ns()
    
    def stop(self):
        self.end_time_ns = time.time_ns()
        self.time_elapsed_ns = self.end_time_ns - self.start_time_ns
        if self.time_elapsed_ns <= self.set_rate: # if we finished to early. sleep until we reach the set time
            time.sleep((self.set_rate - self.time_elapsed)/ONE_SECOND_NS_GLOBAL)
            self.end_time_ns = time.time_ns()
            self.time_elapsed_ns = self.end_time_ns - self.start_time_ns
        self.time_elapsed = self.time_elapsed_ns / ONE_SECOND_NS_GLOBAL