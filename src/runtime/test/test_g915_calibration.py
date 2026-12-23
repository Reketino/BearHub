
import os
import time

from runtime.linux.g915_parser import (
    REPORT_ID,
    REPORT_LENGTH,
    G_KEY_BYTE_INDEX,
)

DEVICE_PATH = "/dev/hidraw7"
READ_SIZE = 64


def main() -> None:
    print("G915 X calibration test")
    print(f"Device: {DEVICE_PATH}")
    print()
    print("Press one G-key at a time.")
    print("Press Ctrl+C to stop.")
    print()

    fd = os.open(DEVICE_PATH, os.O_RDONLY | os.O_NONBLOCK)

    try:
        while True:
            try:
                report = os.read(fd, READ_SIZE)
            except BlockingIOError:
                time.sleep(0.01)
                continue

            if len(report) != REPORT_LENGTH:
                continue

            if report[0] != REPORT_ID:
                continue

            key_code = report[G_KEY_BYTE_INDEX]

            if key_code == 0:
                continue

            print(
                f"Raw report: {report.hex(' ')}\n"
                f"Key code: 0x{key_code:02X}\n"
            )

    except KeyboardInterrupt:
        print("\nCalibration stopped.")

    finally:
        os.close(fd)


if __name__ == "__main__":
    main()
