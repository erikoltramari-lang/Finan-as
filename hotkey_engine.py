import random
import threading
import time
import keyboard
import pyautogui


class HotkeyEngine:
    """Escuta teclado global e expande comandos em mensagens."""

    def __init__(
        self,
        get_shortcuts,
        min_delay_getter,
        max_delay_getter,
        enter_delay_getter,
        auto_enter_getter,
        on_error=None,
    ):
        self.get_shortcuts = get_shortcuts
        self.min_delay_getter = min_delay_getter
        self.max_delay_getter = max_delay_getter
        self.enter_delay_getter = enter_delay_getter
        self.auto_enter_getter = auto_enter_getter
        self.on_error = on_error
        self.is_running = False
        self._buffer = ""
        self._lock = threading.Lock()

    def start(self):
        self.is_running = True
        self._buffer = ""
        keyboard.on_release(self._on_key_event, suppress=False)

    def stop(self):
        self.is_running = False
        self._buffer = ""
        keyboard.unhook_all()

    def _on_key_event(self, event):
        if not self.is_running:
            return

        name = event.name
        # Mantém buffer simples de texto digitado
        if name == "space":
            self._buffer += " "
        elif name == "backspace":
            self._buffer = self._buffer[:-1]
        elif len(name) == 1:
            self._buffer += name
        elif name in ("enter", "tab"):
            pass
        else:
            return

        # Evita crescimento infinito do buffer
        self._buffer = self._buffer[-80:]

        shortcuts = self.get_shortcuts()
        for command, message in shortcuts.items():
            if self._buffer.endswith(command):
                threading.Thread(
                    target=self._expand_command,
                    args=(command, message),
                    daemon=True,
                ).start()
                self._buffer = ""
                break

    def _expand_command(self, command, message):
        with self._lock:
            try:
                # Apaga comando digitado
                for _ in range(len(command)):
                    pyautogui.press("backspace")
                    time.sleep(0.01)

                min_delay = max(0.0, float(self.min_delay_getter()))
                max_delay = max(min_delay, float(self.max_delay_getter()))

                # Digita caractere por caractere para simular humano
                for ch in message:
                    pyautogui.write(ch)
                    time.sleep(random.uniform(min_delay, max_delay))

                if self.auto_enter_getter():
                    time.sleep(max(0.0, float(self.enter_delay_getter())))
                    pyautogui.press("enter")
            except Exception as exc:
                if self.on_error:
                    self.on_error(str(exc))
