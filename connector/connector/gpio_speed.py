# import RPi.GPIO as gpio

class GpioSpeed:
    def __init__(self, pinNumber, conversionMethod='lenear', maxSpeed=50):
        self.conversionMethod = conversionMethod
        self.maxSpeed = maxSpeed

        # GPIO init
        # gpio.setmode(gpio.BCM)
        # gpio.setup(pinNumber, gpio.OUT)

        # 50Hz
        # self.pin = gpio.PWM(pinNumber, 50)
        # self.pin.start(0)

    def speedChange(self, speed):
        if self.conversionMethod == 'linear':
            power_ratio = max([(speed / self.maxSpeed), 1]) * 100
        else:
            raise ValueError("Unknown conversion method")

        # self.pin.ChangeDutyCycle(power_ratio)
        return power_ratio

