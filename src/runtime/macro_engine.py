
import sys

from models.macro import Macro
from runtime.macro_executor import MacroExecutor
from constants.g_keys import G_KEY_TO_INPUT_ID


if sys.platform.startswith("linux"):
    from runtime.linux_macro_listener import LinuxMacroListener
    from runtime.linux.keyboard_listener import KeyboardListener
else:
    from runtime.windows_macro_listener import WindowsMacroListener


class MacroEngine:
    def __init__(self):
        self.profile: list[Macro] = []
        self.running = False

        self.executor = MacroExecutor()

        self.keyboard_listener = None

        if sys.platform.startswith("linux"):
            self.listener = LinuxMacroListener()
            self.keyboard_listener = None
        else:
            self.listener = WindowsMacroListener()

        self.listener.set_callback(
            self.on_g_key_pressed
        )

    # -------- PROFILE -------- #

    def load_profile(self, macros: list[Macro]) -> None:
        self.profile = macros

        print(f"Loaded {len(macros)} macros.")

        if self.running and sys.platform.startswith("linux"):
            self._restart_keyboard_listener()

    # -------- KEYBOARD TRIGGERS -------- #

    def _get_keyboard_triggers(self) -> dict[str, bool]:
        triggers: dict[str, bool] = {}

        for macro in self.profile:
            if macro.trigger_type != "keyboard":
                continue

            if not macro.trigger_value:
                continue

            triggers[macro.trigger_value] = macro.suppress_trigger

        return triggers

    def _start_keyboard_listener(self) -> None:
        if not sys.platform.startswith("linux"):
            return

        triggers = self._get_keyboard_triggers()

        if not triggers:
            print("No keyboard triggers configured.")
            return

        self.keyboard_listener = KeyboardListener(
            on_key_pressed=self.on_keyboard_key_pressed,
            triggers=triggers,
        )

        self.keyboard_listener.start()

    def _restart_keyboard_listener(self) -> None:
        if self.keyboard_listener is not None:
            self.keyboard_listener.stop()
            self.keyboard_listener = None

        if self.running:
            self._start_keyboard_listener()

    # -------- MACRO EXECUTION -------- #

    def execute_macro(self, macro: Macro) -> None:
        self.executor.execute(macro)

    # -------- G-KEY EVENTS -------- #

    def on_g_key_pressed(self, key: str) -> None:
        print(f"Pressed G-key: {key}")

        input_id = G_KEY_TO_INPUT_ID.get(key)

        if input_id is None:
            print(f"No input_id configured for {key}")
            return

        for macro in self.profile:
            if macro.input_id == input_id:
                print(f"Executing G-key macro: {macro.name}")
                self.execute_macro(macro)
                return

        print(
            f"No macro assigned to {key} "
            f"(input_id: {input_id})."
        )

    # -------- KEYBOARD EVENTS -------- #

    def on_keyboard_key_pressed(self, key: str) -> None:
        print(f"Pressed keyboard key: {key}")

        for macro in self.profile:
            if (
                macro.trigger_type == "keyboard"
                and macro.trigger_value == key
            ):
                print(f"Executing keyboard macro: {macro.name}")
                self.execute_macro(macro)
                return

        print(f"No macro assigned to keyboard key: {key}")

    # -------- RUNTIME -------- #

    def start(self) -> None:
        if self.running:
            return

        try:
            self.listener.start()

            if sys.platform.startswith("linux"):
                self._start_keyboard_listener()

            self.running = True

            print("Macro engine started.")

        except Exception:
            if self.keyboard_listener is not None:
                self.keyboard_listener.stop()
                self.keyboard_listener = None

            self.listener.stop()
            raise

    def stop(self) -> None:
        if not self.running:
            return

        self.running = False

        if self.keyboard_listener is not None:
            self.keyboard_listener.stop()
            self.keyboard_listener = None

        self.listener.stop()

        print("Macro engine stopped.")
