from connector.config import load_config
from connector.race import Race
from connector.car import Car
import argparse
import keyboard
import threading
import time
from signal import signal, SIGINT
from sys import exit

race: None

def parse_args():
    parser = argparse.ArgumentParser(description="connector")
    parser.add_argument(
        "--config",
        type=str,
        default="config.yaml",
        help="path to configuration file (default: config.yaml)",
    )
    return parser.parse_args()

def keyboard_handler(race: Race):
    print("[space SPACE to start the race, ESC to quit]")
    while race.loaded:
        if keyboard.is_pressed("space"):
            if not race.running or not race.starting:
                race.starting = True
                print("Ready?")
                time.sleep(1)
                print("Set!")
                time.sleep(1)
                print("Go!")
                race.running = True
            time.sleep(0.3)  # anti-rebond

        elif keyboard.is_pressed("esc"):
            print("Race is over")
            race.stop()
            break

        time.sleep(0.1)

def handler(signal_received, frame):
    # on gère un clean up propre
    print('')
    print('SINT or CTRL-C detected. Exiting gracefully')
    if race:
        race.stop()
    exit(0)

def main():
    print("Starting the connector...")
    args = parse_args()
    config = load_config(args.config)
    print("Configuration:", config)

    threads = []
    cars = []
    global race

    cars_config = config.get("cars", [])
    for c_config in cars_config:
        c = Car(c_config.get("name", "voiture"), race, c_config.get("gpio_pin"))
        cars.append(c)
        c.connect()

    # wait for all cars to be ready
    while not all(c.is_ready() for c in cars):
        print("Waiting for all cars to be ready...")
        time.sleep(1)

    # Threads
    for c in cars:
        t = threading.Thread(target=c.drive)
        threads.append(t)
        t.start()
    t_keyboard = threading.Thread(target=keyboard_handler, args=(race,))
    t_keyboard.start()

    t_keyboard.join()
    for t_car in threads:
        t_car.join()

if __name__ == "__main__":
    signal(SIGINT, handler)
    main()