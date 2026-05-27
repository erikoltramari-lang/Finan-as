import threading
import customtkinter as ctk
from tkinter import messagebox
from config_manager import ConfigManager
from hotkey_engine import HotkeyEngine


class App(ctk.CTk):
    """Aplicativo principal de gerenciamento de atalhos."""

    def __init__(self):
        super().__init__()
        self.title("Gerenciador de Atalhos WhatsApp")
        self.geometry("1100x700")

        self.config_manager = ConfigManager()
        self.config = self.config_manager.load()

        self.engine = HotkeyEngine(
            get_shortcuts=self.get_active_shortcuts,
            min_delay_getter=lambda: float(self.min_delay_var.get()),
            max_delay_getter=lambda: float(self.max_delay_var.get()),
            enter_delay_getter=lambda: float(self.enter_delay_var.get()),
            auto_enter_getter=lambda: self.auto_enter_var.get() == "on",
            on_error=self.show_engine_error,
        )

        self.shortcuts = self.config.get("shortcuts", [])
        self.selected_index = None

        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self._build_ui()
        self._refresh_table()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_ui(self):
        # Tabela simples com comandos/mensagens/estado
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        left_frame = ctk.CTkFrame(self)
        left_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        left_frame.grid_rowconfigure(1, weight=1)
        left_frame.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(left_frame, text="Atalhos", font=ctk.CTkFont(size=20, weight="bold"))
        title.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")

        self.table = ctk.CTkTextbox(left_frame, wrap="none")
        self.table.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        self.table.configure(state="disabled")

        action_frame = ctk.CTkFrame(left_frame)
        action_frame.grid(row=2, column=0, padx=10, pady=10, sticky="ew")
        for i in range(3):
            action_frame.grid_columnconfigure(i, weight=1)

        ctk.CTkButton(action_frame, text="Adicionar", command=self.add_shortcut).grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(action_frame, text="Editar", command=self.edit_shortcut).grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        ctk.CTkButton(action_frame, text="Excluir", command=self.delete_shortcut).grid(row=0, column=2, padx=5, pady=5, sticky="ew")

        right_frame = ctk.CTkFrame(self)
        right_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        right_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(right_frame, text="Configurações", font=ctk.CTkFont(size=20, weight="bold")).grid(
            row=0, column=0, padx=10, pady=(10, 5), sticky="w"
        )

        self.min_delay_var = ctk.StringVar(value=str(self.config.get("min_char_delay", 0.03)))
        self.max_delay_var = ctk.StringVar(value=str(self.config.get("max_char_delay", 0.09)))
        self.enter_delay_var = ctk.StringVar(value=str(self.config.get("enter_delay", 0.4)))
        self.auto_enter_var = ctk.StringVar(value="on" if self.config.get("auto_enter", True) else "off")

        self._add_labeled_entry(right_frame, "Delay mínimo por caractere (s)", self.min_delay_var, 1)
        self._add_labeled_entry(right_frame, "Delay máximo por caractere (s)", self.max_delay_var, 2)
        self._add_labeled_entry(right_frame, "Delay antes do Enter (s)", self.enter_delay_var, 3)

        ctk.CTkSwitch(
            right_frame,
            text="Enviar automaticamente com Enter",
            variable=self.auto_enter_var,
            onvalue="on",
            offvalue="off",
        ).grid(row=4, column=0, padx=10, pady=10, sticky="w")

        monitor_frame = ctk.CTkFrame(right_frame)
        monitor_frame.grid(row=5, column=0, padx=10, pady=10, sticky="ew")
        monitor_frame.grid_columnconfigure(0, weight=1)
        monitor_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(monitor_frame, text="Iniciar monitoramento", command=self.start_monitoring).grid(
            row=0, column=0, padx=5, pady=5, sticky="ew"
        )
        ctk.CTkButton(monitor_frame, text="Parar monitoramento", command=self.stop_monitoring).grid(
            row=0, column=1, padx=5, pady=5, sticky="ew"
        )

        ctk.CTkButton(right_frame, text="Salvar configurações", command=self.save_config).grid(
            row=6, column=0, padx=10, pady=10, sticky="ew"
        )

        self.status_label = ctk.CTkLabel(right_frame, text="Status: parado")
        self.status_label.grid(row=7, column=0, padx=10, pady=10, sticky="w")

    def _add_labeled_entry(self, parent, label, variable, row):
        ctk.CTkLabel(parent, text=label).grid(row=row, column=0, padx=10, pady=(8, 2), sticky="w")
        ctk.CTkEntry(parent, textvariable=variable).grid(row=row + 10, column=0, padx=10, pady=(0, 8), sticky="ew")

    def _refresh_table(self):
        self.table.configure(state="normal")
        self.table.delete("1.0", "end")
        self.table.insert("end", "#  Comando      Ativo   Mensagem\n")
        self.table.insert("end", "-" * 90 + "\n")
        for i, item in enumerate(self.shortcuts, start=1):
            active = "Sim" if item.get("active", True) else "Não"
            msg = item.get("message", "").replace("\n", " ")
            row = f"{i:<3}{item.get('command', ''):<13}{active:<8}{msg[:60]}\n"
            self.table.insert("end", row)
        self.table.configure(state="disabled")

    def _open_shortcut_dialog(self, title, current=None):
        dialog = ctk.CTkToplevel(self)
        dialog.title(title)
        dialog.geometry("520x360")
        dialog.grab_set()

        cmd_var = ctk.StringVar(value=(current or {}).get("command", "/1"))
        msg_var = ctk.StringVar(value=(current or {}).get("message", ""))
        active_var = ctk.StringVar(value="on" if (current or {}).get("active", True) else "off")

        ctk.CTkLabel(dialog, text="Comando (ex.: /1)").pack(padx=10, pady=(10, 4), anchor="w")
        cmd_entry = ctk.CTkEntry(dialog, textvariable=cmd_var)
        cmd_entry.pack(fill="x", padx=10)

        ctk.CTkLabel(dialog, text="Mensagem").pack(padx=10, pady=(10, 4), anchor="w")
        msg_box = ctk.CTkTextbox(dialog, height=140)
        msg_box.pack(fill="both", expand=True, padx=10)
        msg_box.insert("1.0", msg_var.get())

        ctk.CTkSwitch(dialog, text="Ativo", variable=active_var, onvalue="on", offvalue="off").pack(padx=10, pady=10, anchor="w")

        result = {"ok": False, "data": None}

        def on_ok():
            command = cmd_var.get().strip()
            message = msg_box.get("1.0", "end").strip()
            if not command.startswith("/") or len(command) < 2:
                messagebox.showerror("Erro", "Comando inválido. Use formato como /1, /2...")
                return
            if not message:
                messagebox.showerror("Erro", "A mensagem não pode ser vazia.")
                return
            result["ok"] = True
            result["data"] = {
                "command": command,
                "message": message,
                "active": active_var.get() == "on",
            }
            dialog.destroy()

        btns = ctk.CTkFrame(dialog)
        btns.pack(fill="x", padx=10, pady=10)
        ctk.CTkButton(btns, text="Cancelar", command=dialog.destroy).pack(side="right", padx=5)
        ctk.CTkButton(btns, text="OK", command=on_ok).pack(side="right", padx=5)

        self.wait_window(dialog)
        return result

    def _ask_index(self, action_text):
        dialog = ctk.CTkInputDialog(text=f"Digite o número da linha para {action_text}:", title=action_text)
        value = dialog.get_input()
        if not value:
            return None
        try:
            idx = int(value) - 1
            if idx < 0 or idx >= len(self.shortcuts):
                raise ValueError
            return idx
        except ValueError:
            messagebox.showerror("Erro", "Índice inválido.")
            return None

    def add_shortcut(self):
        result = self._open_shortcut_dialog("Adicionar atalho")
        if result["ok"]:
            self.shortcuts.append(result["data"])
            self._refresh_table()

    def edit_shortcut(self):
        idx = self._ask_index("editar")
        if idx is None:
            return
        result = self._open_shortcut_dialog("Editar atalho", self.shortcuts[idx])
        if result["ok"]:
            self.shortcuts[idx] = result["data"]
            self._refresh_table()

    def delete_shortcut(self):
        idx = self._ask_index("excluir")
        if idx is None:
            return
        self.shortcuts.pop(idx)
        self._refresh_table()

    def save_config(self):
        try:
            min_delay = float(self.min_delay_var.get())
            max_delay = float(self.max_delay_var.get())
            enter_delay = float(self.enter_delay_var.get())
            if min_delay < 0 or max_delay < 0 or enter_delay < 0:
                raise ValueError
            if min_delay > max_delay:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Verifique os delays. Valores inválidos.")
            return

        data = {
            "shortcuts": self.shortcuts,
            "min_char_delay": min_delay,
            "max_char_delay": max_delay,
            "enter_delay": enter_delay,
            "auto_enter": self.auto_enter_var.get() == "on",
        }
        self.config_manager.save(data)
        messagebox.showinfo("OK", "Configurações salvas com sucesso.")

    def get_active_shortcuts(self):
        mapping = {}
        for s in self.shortcuts:
            if s.get("active", True):
                mapping[s.get("command", "")] = s.get("message", "")
        return mapping

    def start_monitoring(self):
        self.save_config()
        if not self.engine.is_running:
            self.engine.start()
            self.status_label.configure(text="Status: monitorando")

    def stop_monitoring(self):
        if self.engine.is_running:
            self.engine.stop()
            self.status_label.configure(text="Status: parado")

    def show_engine_error(self, text):
        self.after(0, lambda: messagebox.showerror("Erro no monitoramento", text))

    def on_close(self):
        self.stop_monitoring()
        self.destroy()


if __name__ == "__main__":
    app = App()
    app.mainloop()
