#import RPi.GPIO as gpio

class Race:
    def __init__(self):
        self.running = False
        self.starting = False
        self.loaded = True

    def stop(self):
        self.running = False
        # gpio.cleanup()