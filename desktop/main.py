from __future__ import annotations

import json
import os
import threading
from socket import timeout as SocketTimeout
from tkinter import BOTH, DISABLED, Menu, NORMAL, StringVar, Tk
from tkinter import messagebox, ttk
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

try:
    from websocket import WebSocketApp
except ImportError:
    WebSocketApp = None


API_BASE_URL = os.getenv("PROXY_DESKTOP_API_BASE_URL", "http://127.0.0.1:8000/api")


class ProxyDesktopApp:
    def __init__(self, root: Tk) -> None:
        self.root = root
        self.root.title("Proxy Desktop")
        self.root.geometry("520x420")
        self.root.minsize(480, 380)

        self.activation_key = StringVar()
        self.status = StringVar(value="Отключено")
        self.status_details = StringVar(value="Введите ключ активации из письма.")
        self.vm_name = StringVar(value="-")
        self.vm_address = StringVar(value="-")
        self.vm_protocol = StringVar(value="-")

        self.user_id: int | None = None
        self.access_token: str | None = None
        self.ws_app: WebSocketApp | None = None
        self.ws_thread: threading.Thread | None = None
        self.is_closing_ws = False

        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def _build_ui(self) -> None:
        root_frame = ttk.Frame(self.root, padding=24)
        root_frame.pack(fill=BOTH, expand=True)

        title = ttk.Label(
            root_frame,
            text="Proxy Desktop",
            font=("Segoe UI", 20, "bold"),
        )
        title.pack(anchor="w")

        subtitle = ttk.Label(
            root_frame,
            text="Вставьте ключ активации, полученный на email.",
            font=("Segoe UI", 10),
        )
        subtitle.pack(anchor="w", pady=(4, 24))

        key_label = ttk.Label(root_frame, text="Ключ активации")
        key_label.pack(anchor="w")

        self.key_entry = ttk.Entry(
            root_frame,
            textvariable=self.activation_key,
            font=("Segoe UI", 11),
        )
        self.key_entry.pack(fill="x", pady=(6, 14))
        self.key_entry.focus()
        self._setup_key_entry_shortcuts()

        buttons_frame = ttk.Frame(root_frame)
        buttons_frame.pack(fill="x")

        self.connect_button = ttk.Button(
            buttons_frame,
            text="Подключиться",
            command=self.connect,
        )
        self.connect_button.pack(side="left")

        self.disconnect_button = ttk.Button(
            buttons_frame,
            text="Отключиться",
            command=self.disconnect,
            state=DISABLED,
        )
        self.disconnect_button.pack(side="left", padx=(10, 0))

        status_frame = ttk.LabelFrame(root_frame, text="Статус", padding=14)
        status_frame.pack(fill="x", pady=(24, 18))

        ttk.Label(
            status_frame,
            textvariable=self.status,
            font=("Segoe UI", 13, "bold"),
        ).pack(anchor="w")

        ttk.Label(
            status_frame,
            textvariable=self.status_details,
            wraplength=430,
        ).pack(anchor="w", pady=(6, 0))

        vm_frame = ttk.LabelFrame(root_frame, text="Виртуальная машина", padding=14)
        vm_frame.pack(fill="x")

        self._add_value_row(vm_frame, "Название", self.vm_name, 0)
        self._add_value_row(vm_frame, "Адрес", self.vm_address, 1)
        self._add_value_row(vm_frame, "Протокол", self.vm_protocol, 2)

    def _add_value_row(self, parent: ttk.Frame, label: str, value: StringVar, row: int) -> None:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=4)
        ttk.Label(parent, textvariable=value, font=("Segoe UI", 10, "bold")).grid(
            row=row,
            column=1,
            sticky="w",
            padx=(16, 0),
            pady=4,
        )
        parent.columnconfigure(1, weight=1)

    def _setup_key_entry_shortcuts(self) -> None:
        self.key_entry.bind("<Control-KeyPress>", self._handle_key_entry_control_press)
        self.key_entry.bind("<Button-3>", self._show_key_entry_menu)

        self.key_entry_menu = Menu(self.root, tearoff=False)
        self.key_entry_menu.add_command(label="Вставить", command=self._paste_activation_key)
        self.key_entry_menu.add_command(label="Очистить", command=lambda: self.activation_key.set(""))

    def _handle_key_entry_control_press(self, event) -> str | None:
        is_v_key = event.keycode == 86 or event.char.lower() in {"v", "м"}

        if is_v_key:
            self._paste_activation_key()
            return "break"

        return None

    def _paste_activation_key(self) -> None:
        try:
            clipboard_text = self.root.clipboard_get()
        except Exception:
            return

        self.key_entry.delete(0, "end")
        self.key_entry.insert(0, clipboard_text.strip())

    def _show_key_entry_menu(self, event) -> None:
        self.key_entry_menu.tk_popup(event.x_root, event.y_root)

    def connect(self) -> None:
        activation_key = self.activation_key.get().strip()

        if not activation_key:
            messagebox.showwarning("Ключ не указан", "Вставьте ключ активации из письма.")
            return

        self._set_buttons(connect_enabled=False, disconnect_enabled=False)
        self._set_status("Ожидание", "Отправляю ключ на backend...")

        thread = threading.Thread(
            target=self._activate_key,
            args=(activation_key,),
            daemon=True,
        )
        thread.start()

    def _activate_key(self, activation_key: str) -> None:
        try:
            payload = json.dumps({"activation_key": activation_key}).encode("utf-8")
            request = Request(
                f"{API_BASE_URL}/connections/activate-key",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )

            with urlopen(request, timeout=10) as response:
                data = json.loads(response.read().decode("utf-8"))

        except HTTPError as error:
            self._handle_http_error(error)
            return
        except (URLError, SocketTimeout, TimeoutError) as error:
            self._finish_with_error(f"Backend недоступен: {error}")
            return
        except Exception as error:
            self._finish_with_error(f"Неожиданная ошибка: {error}")
            return

        self.user_id = data["user_id"]
        self.access_token = data.get("access_token")
        virtual_machine = data["virtual_machine"]

        self.root.after(0, lambda: self._show_connected(virtual_machine))
        self._start_websocket(self.user_id)

    def _handle_http_error(self, error: HTTPError) -> None:
        try:
            body = error.read().decode("utf-8")
            detail = json.loads(body).get("detail", body)
        except Exception:
            detail = error.reason

        if isinstance(detail, list):
            detail = "; ".join(str(item) for item in detail)

        self._finish_with_error(f"{error.code}: {detail}")

    def _finish_with_error(self, message: str) -> None:
        self.root.after(
            0,
            lambda: (
                self._set_status("Ошибка", message),
                self._set_buttons(connect_enabled=True, disconnect_enabled=False),
            ),
        )

    def _show_connected(self, virtual_machine: dict) -> None:
        self.vm_name.set(virtual_machine["name"])
        self.vm_address.set(f"{virtual_machine['host']}:{virtual_machine['port']}")
        self.vm_protocol.set(virtual_machine["protocol"])
        self._set_status("Подключено", "Прокси-сервер выделен успешно.")
        self._set_buttons(connect_enabled=False, disconnect_enabled=True)

    def _start_websocket(self, user_id: int) -> None:
        if WebSocketApp is None:
            self.root.after(
                0,
                lambda: self._set_status(
                    "Подключено",
                    "Прокси выделен, но пакет websocket-client не установлен.",
                ),
            )
            return

        self._close_websocket()
        self.is_closing_ws = False

        ws_url = build_ws_url(API_BASE_URL, user_id)
        self.ws_app = WebSocketApp(
            ws_url,
            on_message=self._on_ws_message,
            on_error=self._on_ws_error,
            on_close=self._on_ws_close,
        )

        self.ws_thread = threading.Thread(target=self._run_websocket, daemon=True)
        self.ws_thread.start()

    def _run_websocket(self) -> None:
        if self.ws_app is not None:
            self.ws_app.run_forever(ping_interval=20, ping_timeout=10)

    def _on_ws_message(self, _ws: WebSocketApp, message: str) -> None:
        try:
            payload = json.loads(message)
        except json.JSONDecodeError:
            return

        status = payload.get("status", "unknown")
        details = payload.get("message", "")
        virtual_machine = payload.get("virtual_machine")

        self.root.after(0, lambda: self._apply_ws_status(status, details, virtual_machine))

    def _apply_ws_status(
        self,
        status: str,
        details: str,
        virtual_machine: dict | None,
    ) -> None:
        status_titles = {
            "connected": "Подключено",
            "disconnected": "Отключено",
            "waiting": "Ожидание",
            "no_free_vms": "Нет свободных прокси",
            "error": "Ошибка",
        }

        self._set_status(status_titles.get(status, status), details or "Статус обновлен.")

        if virtual_machine is not None:
            self.vm_name.set(virtual_machine["name"])
            self.vm_address.set(f"{virtual_machine['host']}:{virtual_machine['port']}")
            self.vm_protocol.set(virtual_machine["protocol"])

        if status == "disconnected":
            self._clear_virtual_machine()
            self._set_buttons(connect_enabled=True, disconnect_enabled=False)

    def _on_ws_error(self, _ws: WebSocketApp, error: Exception) -> None:
        if self.is_closing_ws:
            return

        if self._has_active_proxy():
            self.root.after(
                0,
                lambda: self._set_status(
                    "Подключено",
                    f"Прокси выделен. Канал статуса WebSocket недоступен: {error}",
                ),
            )
            return

        self.root.after(
            0,
            lambda: self._set_status("Ошибка", f"WebSocket недоступен: {error}"),
        )

    def _on_ws_close(self, _ws: WebSocketApp, _code: int, _reason: str) -> None:
        if self.is_closing_ws:
            return

        if self._has_active_proxy():
            self.root.after(
                0,
                lambda: self._set_status(
                    "Подключено",
                    "Прокси выделен. Канал статуса WebSocket закрыт.",
                ),
            )
            return

        self.root.after(
            0,
            lambda: self._set_status("Отключено", "WebSocket соединение закрыто."),
        )

    def disconnect(self) -> None:
        self._set_buttons(connect_enabled=False, disconnect_enabled=False)
        self._set_status("Ожидание", "Отключаюсь от backend...")

        thread = threading.Thread(target=self._disconnect_backend, daemon=True)
        thread.start()

    def _disconnect_backend(self) -> None:
        try:
            if self.access_token is not None:
                request = Request(
                    f"{API_BASE_URL}/connections/disconnect",
                    headers={"Authorization": f"Bearer {self.access_token}"},
                    method="POST",
                )

                with urlopen(request, timeout=10):
                    pass

        except HTTPError as error:
            self._handle_disconnect_http_error(error)
            return
        except (URLError, SocketTimeout, TimeoutError) as error:
            self._finish_disconnect_with_error(f"Backend недоступен: {error}")
            return
        except Exception as error:
            self._finish_disconnect_with_error(f"Неожиданная ошибка: {error}")
            return

        self.root.after(0, self._finish_disconnect)

    def _handle_disconnect_http_error(self, error: HTTPError) -> None:
        try:
            body = error.read().decode("utf-8")
            detail = json.loads(body).get("detail", body)
        except Exception:
            detail = error.reason

        self._finish_disconnect_with_error(f"{error.code}: {detail}")

    def _finish_disconnect_with_error(self, message: str) -> None:
        self.root.after(
            0,
            lambda: (
                self._set_status("Ошибка", message),
                self._set_buttons(connect_enabled=False, disconnect_enabled=True),
            ),
        )

    def _finish_disconnect(self) -> None:
        self._close_websocket()
        self.user_id = None
        self.access_token = None
        self._clear_virtual_machine()
        self._set_status("Отключено", "Соединение закрыто.")
        self._set_buttons(connect_enabled=True, disconnect_enabled=False)

    def _close_websocket(self) -> None:
        self.is_closing_ws = True

        if self.ws_app is not None:
            self.ws_app.close()
            self.ws_app = None

    def _clear_virtual_machine(self) -> None:
        self.vm_name.set("-")
        self.vm_address.set("-")
        self.vm_protocol.set("-")

    def _has_active_proxy(self) -> bool:
        return self.user_id is not None and self.vm_address.get() != "-"

    def _set_status(self, status: str, details: str) -> None:
        self.status.set(status)
        self.status_details.set(details)

    def _set_buttons(self, connect_enabled: bool, disconnect_enabled: bool) -> None:
        self.connect_button.configure(state=NORMAL if connect_enabled else DISABLED)
        self.disconnect_button.configure(state=NORMAL if disconnect_enabled else DISABLED)

    def close(self) -> None:
        self._close_websocket()
        self.root.destroy()


def build_ws_url(api_base_url: str, user_id: int) -> str:
    if api_base_url.startswith("https://"):
        ws_base_url = "wss://" + api_base_url.removeprefix("https://")
    elif api_base_url.startswith("http://"):
        ws_base_url = "ws://" + api_base_url.removeprefix("http://")
    else:
        ws_base_url = api_base_url

    return f"{ws_base_url.rstrip('/')}/ws/connection-status/{user_id}"


def main() -> None:
    root = Tk()
    app = ProxyDesktopApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
