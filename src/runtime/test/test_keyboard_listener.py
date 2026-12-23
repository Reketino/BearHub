
import time

from runtime.linux.keyboard_listener import KeyboardListener

def on_key_pressed(key: str) -> None:
    print(f"Detected trigger: {key}")

listener = KeyboardListener(
    on_key_pressed=on_key_pressed,
    triggers={
        "a": True,
        "Return": False,
        "F1": True,
    },
)

try:
    listener.start()

    print("\nKeyboard listener is running.")
    print("Test the following keys:")
    print("A     -> Should NOT appear in the editor.")
    print("Enter -> Should work normally.")
    print("F1    -> Should NOT reach the editor.")
    print("Press Ctrl+C here to stop.\n")

    while True:
        time.sleep(1)

except KeyboardInterrupt:
    print("\nStopping listener...")

finally:
    listener.stop()
