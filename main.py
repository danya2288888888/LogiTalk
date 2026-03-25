from customtkinter import *
from socket import *
import threading


class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry('640x500')
        self.title("LogiTalk")
        self.configure(fg_color="#0a111a")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header = CTkFrame(self, height=60, fg_color="#0d1b2e", corner_radius=0)
        self.header.grid(row=0, column=0, sticky="ew")

        self.btn_toggle = CTkButton(
            self.header, text='☰ Налаштування', command=self.toggle_menu,
            width=140, height=40, corner_radius=10, fg_color="#1e3a6e",
            hover_color="#2a5299", font=('Courier New', 13, "bold")
        )
        self.btn_toggle.pack(side="left", padx=15, pady=10)

        self.chat_field = CTkTextbox(
            self, state='disabled', font=('Courier New', 13), corner_radius=0,
            border_width=0, fg_color="#0a111a", text_color="#a8c8f8",
            scrollbar_button_color="#1e3a5f"
        )
        self.chat_field.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        self.bottom_bar = CTkFrame(self, height=80, fg_color="#0d1b2e", corner_radius=0)
        self.bottom_bar.grid(row=2, column=0, sticky="ew")

        self.message_entry = CTkEntry(
            self.bottom_bar, placeholder_text='Повідомлення...',
            font=('Courier New', 13), corner_radius=20, border_width=1,
            border_color="#2a4a7f", fg_color="#0a111a", text_color="#a8c8f8",
            height=45
        )
        self.message_entry.pack(side="left", fill="x", expand=True, padx=(20, 10), pady=15)
        self.message_entry.bind("<Return>", lambda e: self.send_message())

        self.send_button = CTkButton(
            self.bottom_bar, text='➤', width=50, height=45, corner_radius=25,
            fg_color="#1e3a6e", hover_color="#2a5299", text_color="#a8c8f8",
            font=('Courier New', 16, "bold"), command=self.send_message
        )
        self.send_button.pack(side="right", padx=(0, 20))

        self.is_show_menu = False
        self.menu_width = 240
        self.current_x = -240

        self.sidebar = CTkFrame(
            self, width=self.menu_width, corner_radius=0,
            fg_color="#0d1b2e", border_width=1, border_color="#2a4a7f"
        )
        self.sidebar.place(x=self.current_x, y=0, relheight=1)
        self.sidebar.lift()

        self.btn_close_menu = CTkButton(
            self.sidebar, text='✕ ЗГОРНУТИ', command=self.toggle_menu,
            width=200, height=30, fg_color="#3a1e1e", hover_color="#5a2e2e",
            font=('Courier New', 11, "bold")
        )
        self.btn_close_menu.pack(pady=(20, 40))

        CTkLabel(self.sidebar, text='ПРОФІЛЬ', font=('Courier New', 14, "bold"), text_color="#4a8adf").pack(pady=10)

        CTkLabel(self.sidebar, text='Введіть ім`я:', font=('Courier New', 11), text_color="#6b8ebf").pack(pady=(10, 0))
        self.username_entry = CTkEntry(self.sidebar, width=200, corner_radius=10, border_color="#2a4a7f",
                                       fg_color="#0a111a")
        self.username_entry.insert(0, "Username")
        self.username_entry.pack(pady=10)

        self.theme_menu = CTkOptionMenu(
            self.sidebar, values=['Темна', 'Світла'], command=self.change_theme,
            fg_color="#1e3a6e", button_color="#2a5299", dropdown_fg_color="#0d1b2e"
        )
        self.theme_menu.pack(side='bottom', pady=40)

        self.username = 'Username'
        self.connect_to_server()

    def connect_to_server(self):
        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(('7.tcp.eu.ngrok.io', 12841))
            self.username = self.username_entry.get() or "User"
            hello = f"TEXT@{self.username}@{self.username} приєднався(лась)!\n"
            self.sock.send(hello.encode('utf-8'))
            threading.Thread(target=self.recv_message, daemon=True).start()
        except Exception as e:
            self.add_message(f"Система: Помилка {e}")

    def toggle_menu(self):
        self.is_show_menu = not self.is_show_menu
        self.animate_menu()

    def animate_menu(self):
        target_x = 0 if self.is_show_menu else -self.menu_width
        if self.is_show_menu and self.current_x < target_x:
            self.current_x = min(self.current_x + 30, target_x)
        elif not self.is_show_menu and self.current_x > target_x:
            self.current_x = max(self.current_x - 30, target_x)
        else:
            return
        self.sidebar.place(x=self.current_x, y=0, relheight=1)
        self.after(10, self.animate_menu)

    def change_theme(self, value):
        set_appearance_mode('dark' if value == 'Темна' else 'light')

    def add_message(self, text):
        self.chat_field.configure(state="normal")
        self.chat_field.insert(END, text + "\n")
        self.chat_field.see(END)
        self.chat_field.configure(state="disable")

    def send_message(self):
        message = self.message_entry.get()
        self.username = self.username_entry.get() or "User"
        if message:
            data = f"TEXT@{self.username}@{message}\n"
            try:
                self.sock.sendall(data.encode('utf-8'))
                self.add_message(f"Ви: {message}")
                self.message_entry.delete(0, END)
            except:
                self.add_message("Система: Помилка відправки")

    def recv_message(self):
        buffer = ""
        while True:
            try:
                chunk = self.sock.recv(4096).decode('utf-8')
                if not chunk: break
                buffer += chunk
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    parts = line.split("@", 2)
                    if len(parts) >= 3 and parts[0] == "TEXT":
                        if parts[1] != self.username:
                            self.add_message(f"{parts[1]}: {parts[2]}")
            except:
                break


if __name__ == "__main__":
    win = MainWindow()
    win.mainloop()