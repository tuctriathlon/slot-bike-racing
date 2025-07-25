from connector.race import Race
from connector.gpio_speed import GpioSpeed
from pycycling.cycling_speed_cadence_service import CyclingSpeedCadenceService, CSCMeasurement
import time
import random
from bleak import BleakClient

class Car:
    def __init__(self, name, race, pin_number=3, mac_address=""):
        self.speed = 0
        self.name = name
        self.race = race
        self.pin = GpioSpeed(pin_number, "linear")
        self.client = BleakClient(mac_address)
        self.trainer = None
        self.cumulative_wheel_revs: int = 0
        self.last_wheel_event_time: int = 0
        self.last_instant_speed: str = "N/A"

    async def drive(self):
        while not self.race.running:
            time.sleep(1)

        while self.race.running:
            self.speed = random.randint(1, 50)
            power_ratio = self.pin.speedChange(self.speed)
            print(f"[{self.name}] {power_ratio} %")
            time.sleep(1)

        await self.trainer.disable_csc_measurement_notifications()
        await self.disconnect()

    async def connect(self):
        print(f"[{self.name}] Initialize connection...")
        await self.client.connect()
        self.trainer = CyclingSpeedCadenceService(client=self.client)
        self.trainer.set_csc_measurement_handler(self.compute_speed)
        await self.trainer.enable_csc_measurement_notifications()
        print(f"[{self.name}] connected")

    async def disconnect(self):
        if self.client.is_connected:
            await self.client.disconnect()
            print(f"[{self.name}] disconnected")

    def is_ready(self):
        if self.client:
            return self.client.is_connected
        return False

    def compute_speed(self, event: CSCMeasurement):
        cumulative_wheel_revs = event.cumulative_wheel_revs
        last_wheel_event_time = event.last_wheel_event_time

        if self.cumulative_wheel_revs >= cumulative_wheel_revs or self.last_wheel_event_time >= last_wheel_event_time:
            # duplicate or out-of-order BLE event - ignore
            return

        # Calculate speed in m/s
        self.speed = 0.7 / ((last_wheel_event_time - self.last_wheel_event_time) / 1000.0)
        self.cumulative_wheel_revs = cumulative_wheel_revs
        self.last_wheel_event_time = last_wheel_event_time
        print(f"Notification: {event.hex()}")