import customtkinter as ctk
from tkinter import messagebox
from core.scanner import PortScanner
from ui.theme import COLORS

class PortKillerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Port Killer Pro")
        self.geometry("600x700")
        self.configure(fg_color=COLORS["bg_dark"])

        self.current_data = {}  # Para el Kill All global
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        # Barra Superior
        self.top_bar = ctk.CTkFrame(self, fg_color="transparent")
        self.top_bar.pack(fill="x", padx=20, pady=20)

        # Botón Refresh Manual
        self.btn_refresh = ctk.CTkButton(
            self.top_bar, text="↻", width=40, height=35,
            fg_color=COLORS["card_bg"], hover_color=COLORS["header_bg"],
            command=self.refresh
        )
        self.btn_refresh.pack(side="left", padx=(0, 10))

        self.search_entry = ctk.CTkEntry(
            self.top_bar, placeholder_text="Search process, port or PID...",
            width=300, height=35, fg_color=COLORS["card_bg"], border_color="#333"
        )
        self.search_entry.pack(side="left")
        self.search_entry.bind("<KeyRelease>", lambda e: self.refresh())

        # Botón Kill All Global
        self.btn_global_kill = ctk.CTkButton(
            self.top_bar, text="KILL ALL PROCESSES",
            fg_color="#d32f2f", hover_color="#b71c1c",
            font=("Arial", 11, "bold"), height=35,
            command=self._confirm_kill_everything
        )
        self.btn_global_kill.pack(side="right")

        # Contenedor de scroll
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=10)

        # NUEVO: Contenedor para notificaciones (Toast) al final de la ventana
        self.toast_label = ctk.CTkLabel(self, text="", fg_color=COLORS["notification_bg"],
                                        text_color="white", corner_radius=8, height=0)
        self.toast_label.pack(side="bottom", pady=10)

    def refresh(self):
        for w in self.scroll.winfo_children(): w.destroy()

        query = self.search_entry.get().lower()
        self.current_data = PortScanner.get_grouped_ports()

        visible_count = 0
        for name, items in self.current_data.items():
            if (query in name.lower() or
                    any(query in i['port'] for i in items) or
                    any(query in str(i['pid']) for i in items)):
                self._create_group_card(name, items)
                visible_count += 1

        # Desactivar botón global si no hay nada
        self.btn_global_kill.configure(state="normal" if visible_count > 0 else "disabled")

    def _create_group_card(self, name, items):
        # Contenedor del grupo (sin borde para que se vea más limpio)
        group_container = ctk.CTkFrame(self.scroll, fg_color=COLORS["card_bg"],
                                       corner_radius=10, border_width=1, border_color=COLORS["border"])
        group_container.pack(fill="x", pady=10, padx=5)

        # Título del Proceso Principal (Estilo Header)
        title_frame = ctk.CTkFrame(group_container, fg_color="transparent")
        title_frame.pack(fill="x", padx=15, pady=(10, 5))

        ctk.CTkLabel(title_frame, text=name.upper(), font=("Arial", 13, "bold"),
                     text_color=COLORS["blue"]).pack(side="left")

        # Botón de grupo más estilizado
        if len(items) > 1:
            ctk.CTkButton(title_frame, text="Kill Group", width=80, height=24,
                          fg_color=COLORS["header_bg"], hover_color=COLORS["accent"],
                          font=("Arial", 11, "bold"),
                          command=lambda n=name, i=items: self._confirm_kill_group(n, i)).pack(side="right")

        # Puertos
        for it, item in enumerate(items):
            # FILA DE PROCESO (Estilo Tabla)
            row = ctk.CTkFrame(group_container, fg_color="transparent", height=60)
            row.pack(fill="x", padx=10)
            row.pack_propagate(False)

            # 1. Punto de estado y Puerto
            status_frame = ctk.CTkFrame(row, fg_color="transparent", width=120)
            status_frame.pack(side="left", fill="y")

            # Punto verde
            ctk.CTkLabel(status_frame, text="●", text_color=COLORS["status_green"],
                         font=("Arial", 15)).pack(side="left", padx=(5, 5))

            # Puerto con dos puntos (Estilo ':8080')
            ctk.CTkLabel(status_frame, text=f":{item['port']}", text_color=COLORS["port_highlight"],
                         font=("Monospace", 20, "bold")).pack(side="left")

            # 2. Descripción (el "Friendly Name")
            # En la imagen de referencia, la info va al centro/derecha
            desc_label = ctk.CTkLabel(row, text=item['desc'], font=("Arial", 12),
                                      text_color=COLORS["text_main"], anchor="w")
            desc_label.pack(side="left", padx=20, fill="x", expand=True)

            # 3. PID y Acciones
            actions_frame = ctk.CTkFrame(row, fg_color="transparent")
            actions_frame.pack(side="right")

            # PID discreto
            ctk.CTkLabel(actions_frame, text=f"PID {item['pid']}", font=("Arial", 10),
                         text_color=COLORS["text_dim"]).pack(side="left", padx=10)

            # Botón Copiar (Minimalista)
            btn_copy = ctk.CTkButton(
                actions_frame, text="📄", width=28, height=28, fg_color="transparent",
                hover_color=COLORS["header_bg"], text_color=COLORS["text_dim"],
                command=lambda p=item['port']: self._copy_to_clipboard(p)
            )
            btn_copy.pack(side="left", padx=2)

            # Botón Stop (Rojo discreto al hacer hover)
            btn_stop = ctk.CTkButton(
                actions_frame, text="Stop", width=55, height=26,
                fg_color=COLORS["header_bg"], hover_color=COLORS["accent"],
                font=("Arial", 11), text_color=COLORS["text_main"],
                command=lambda p=item['pid'], po=item['port']: self._confirm_kill_single(p, po)
            )
            btn_stop.pack(side="left", padx=5)

            # Solo añade separador si no es el último puerto del grupo
            if it < len(items) - 1:
                line = ctk.CTkFrame(group_container, fg_color=COLORS["border"], height=1)
                line.pack(fill="x", padx=15)

            # Espacio final dentro de la card
        ctk.CTkFrame(group_container, fg_color="transparent", height=10).pack()

    def show_toast(self, message):
        """Muestra un mensaje temporal en la interfaz."""
        self.toast_label.configure(text=message, height=30)
        # Usamos una función lambda limpia para evitar avisos del linter
        self.after(2000, lambda: self._hide_toast())

    def _hide_toast(self):
        self.toast_label.configure(text="", height=0)

    def _copy_to_clipboard(self, text):
        self.clipboard_clear()
        self.clipboard_append(text)
        self.show_toast(f"Port {text} copied to clipboard! 📋")

    def _kill_single(self, pid):
        if PortScanner.kill_process(pid): self.refresh()

    def _kill_group(self, items):
        for i in items: PortScanner.kill_process(i['pid'])
        self.refresh()

    # --- Diálogos de Confirmación ---

    def _confirm_kill_single(self, pid, port):
        if messagebox.askyesno("Confirm Kill", f"Kill process on port {port} (PID: {pid})?"):
            if PortScanner.kill_process(pid): self.refresh()

    def _confirm_kill_group(self, name, items):
        if messagebox.askyesno("Confirm Group Kill", f"Kill ALL {len(items)} processes in group '{name}'?"):
            for i in items: PortScanner.kill_process(i['pid'])
            self.refresh()

    def _confirm_kill_everything(self):
        count = sum(len(items) for items in self.current_data.values())
        if messagebox.askretrycancel("⚠️ CRITICAL CONFIRMATION",
                                     f"This will kill ALL {count} active ports shown in the list.\n\nAre you absolutely sure?"):
            for items in self.current_data.values():
                for i in items: PortScanner.kill_process(i['pid'])
            self.refresh()
