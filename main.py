import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageEnhance
import os
import random
import pygame

# initialize pygame mixer for sounds (optional)
try:
    pygame.mixer.init()
except Exception:
    pass

# -------------------- PATHS --------------------
ASSETS = "assets"
BG_PATH = os.path.join(ASSETS, "candy_bg.png")

BTN_FOLDER = os.path.join(ASSETS, "buttons")
BTN_PLAY_FRIEND = os.path.join(BTN_FOLDER, "play_friend.png")
BTN_PLAY_COMP = os.path.join(BTN_FOLDER, "play_computer.png")
BTN_RESTART = os.path.join(BTN_FOLDER, "restart.png")
BTN_BACK = os.path.join(BTN_FOLDER, "back.png")
BTN_EXIT = os.path.join(BTN_FOLDER, "exit.png")

BOARD_FOLDER = os.path.join(ASSETS, "board")
BOARD_BASE = os.path.join(BOARD_FOLDER, "board_base.png")
TILE_NORMAL = os.path.join(BOARD_FOLDER, "tile_normal.png")
TILE_HOVER = os.path.join(BOARD_FOLDER, "tile_hover.png")
TILE_PRESSED = os.path.join(BOARD_FOLDER, "tile_pressed.png")
TILE_WINNING = os.path.join(BOARD_FOLDER, "tile_winning.png")

SYMBOLS_FOLDER = os.path.join(ASSETS, "symbols")
SYMBOLS = [
    os.path.join(SYMBOLS_FOLDER, "cat.png"),
    os.path.join(SYMBOLS_FOLDER, "panda.png"),
    os.path.join(SYMBOLS_FOLDER, "bunny.png"),
    os.path.join(SYMBOLS_FOLDER, "frog.png"),
    os.path.join(SYMBOLS_FOLDER, "bear.png"),
    os.path.join(SYMBOLS_FOLDER, "bee.png"),
    os.path.join(SYMBOLS_FOLDER, "dog.png"),
    os.path.join(SYMBOLS_FOLDER, "fox.png"),
]

SOUNDS_FOLDER = os.path.join(ASSETS, "sounds")
S_CLICK = os.path.join(SOUNDS_FOLDER, "click.wav")
S_HOVER = os.path.join(SOUNDS_FOLDER, "hover.wav")
S_WIN = os.path.join(SOUNDS_FOLDER, "win.wav")
S_DRAW = os.path.join(SOUNDS_FOLDER, "draw.wav")


# -------------------- UTILITIES --------------------
def load_img(path, size=None):
    """Load image and return PhotoImage or None if missing."""
    try:
        if not os.path.exists(path):
            return None
        img = Image.open(path).convert("RGBA")
        if size:
            img.thumbnail(size, Image.LANCZOS)
        return ImageTk.PhotoImage(img)
    except Exception:
        return None


def play_sound(path):
    """Play a short sound using pygame if available."""
    try:
        if os.path.exists(path) and pygame.mixer.get_init():
            pygame.mixer.Sound(path).play()
    except Exception:
        pass


# -------------------- MAIN APP --------------------
class CandyTicTacToe:
    def __init__(self, root):
        self.root = root
        self.root.title("Candy Tic Tac Toe — Candy Theme")
        self.root.geometry("1200x800")
        self.root.minsize(900, 600)

        # image cache to prevent GC
        self._images = {}

        # background
        self.bg_photo = None
        self.bg_label = None
        self.load_background()

        # game state
        self.player1_symbol = None
        self.player2_symbol = None
        self.mode = None
        self.board = [""] * 9
        self.turn = None
        self.buttons = []        # tile widget references
        self.board_canvas = None
        self.grid_frame = None

        # show welcome
        self.build_welcome_screen()

        # handle window resize to refresh background
        self.root.bind("<Configure>", self._on_root_configure)

    # ---------------- background ----------------
    def load_background(self):
        self.bg_color = "#f8eeed"  # Whatever your window background should look like
        self.root.configure(bg=self.bg_color)

        if os.path.exists(BG_PATH):
            try:
                w = max(self.root.winfo_width(), 1200)
                h = max(self.root.winfo_height(), 800)
                bg = Image.open(BG_PATH).convert("RGBA")
                bg = bg.resize((w, h), Image.LANCZOS)
                bg = ImageEnhance.Brightness(bg).enhance(0.95)
                self.bg_photo = ImageTk.PhotoImage(bg)
                self._images['bg'] = self.bg_photo
                if self.bg_label:
                    self.bg_label.config(image=self.bg_photo)
                else:
                    self.bg_label = tk.Label(self.root, image=self.bg_photo, bd=0)
                    self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            except Exception:
                self.root.configure(bg="#ffddee")
        else:
            self.root.configure(bg="#ffddee")

    def _on_root_configure(self, event):
        # debounce: only refresh background when window size changes
        if event.widget == self.root:
            # redraw background to fit new size
            self.load_background()

    # ---------------- clearing screen ----------------
    def clear(self):
        # remove everything except background label
        for w in list(self.root.winfo_children()):
            if w is self.bg_label:
                continue
            w.destroy()
        # reload background (in case size changed)
        self.load_background()
        # keep image cache (self._images) intact

    # ---------------- welcome screen (center transparent box) ----------------
    def build_welcome_screen(self):
        self.clear()
        parent_bg = self.bg_color

        # ===== CHANGES MADE HERE TO REDUCE "SQUARE CARD" SIZE =====
        # Reduced the content box size and button image sizes and tightened fonts/padding
        content_w, content_h = 520, 320  # reduced from 800x500
        content = tk.Frame(self.root, bg=parent_bg, width=content_w, height=content_h)
        content.place(relx=0.5, rely=0.5, anchor="center")
        # prevent resizing by its children so it stays the fixed box
        content.pack_propagate(False)

        # Title (smaller font to fit the smaller card)
        title = tk.Label(content, text="Candy Tic Tac Toe", font=("Arial Rounded MT Bold", 28),
                         bg=parent_bg, fg="#ff66cc")
        title.pack(pady=(16, 8))

        # Button row (2 buttons)
        btn_row = tk.Frame(content, bg=parent_bg)
        btn_row.pack(pady=6)

        # smaller button images (reduced from 300x110)
        play_friend_img = load_img(BTN_PLAY_FRIEND, (220, 72))
        play_comp_img = load_img(BTN_PLAY_COMP, (220, 72))
        exit_img = load_img(BTN_EXIT, (220, 72))

        # cache images
        self._images['play_friend'] = play_friend_img
        self._images['play_comp'] = play_comp_img
        self._images['exit_btn'] = exit_img

        # Play with Friend
        if play_friend_img:
            btn1 = tk.Label(btn_row, image=play_friend_img, bg=parent_bg, cursor="hand2")
            btn1.image = play_friend_img
        else:
            btn1 = tk.Button(btn_row, text="Play with Friend", width=18, height=1)
        btn1.grid(row=0, column=0, padx=12, pady=6)
        btn1.bind("<Button-1>", lambda e: self.go_to_symbol_selection("friend"))
        btn1.bind("<Enter>", lambda e: play_sound(S_HOVER))

        # Play with Computer
        if play_comp_img:
            btn2 = tk.Label(btn_row, image=play_comp_img, bg=parent_bg, cursor="hand2")
            btn2.image = play_comp_img
        else:
            btn2 = tk.Button(btn_row, text="Play with Computer", width=18, height=1)
        btn2.grid(row=0, column=1, padx=12, pady=6)
        btn2.bind("<Button-1>", lambda e: self.start_computer_mode())
        btn2.bind("<Enter>", lambda e: play_sound(S_HOVER))

        # Exit (centered)
        if exit_img:
            exit_btn = tk.Label(content, image=exit_img, bg=parent_bg, cursor="hand2")
            exit_btn.image = exit_img
        else:
            exit_btn = tk.Button(content, text="Exit", width=12)
        exit_btn.pack(pady=(18, 8))
        exit_btn.bind("<Button-1>", lambda e: self.root.quit())
        exit_btn.bind("<Enter>", lambda e: play_sound(S_HOVER))

    # ---------------- symbol selection ----------------
    def go_to_symbol_selection(self, mode):
        self.mode = mode
        self.clear()
        parent_bg = self.root.cget("bg")

        title = tk.Label(self.root, text="Choose Your Symbol", font=("Arial Rounded MT Bold", 28),
                         bg=parent_bg, fg="#ff589e")
        title.pack(pady=(20, 8))

        grid_frame = tk.Frame(self.root, bg=parent_bg)
        grid_frame.pack(pady=6)

        self.player1_symbol = None
        self.player2_symbol = None

        r, c = 0, 0
        for sym_path in SYMBOLS:
            img = load_img(sym_path, (100, 100))
            # cache small version keyed by filename
            if img:
                key = f"symbol_{os.path.basename(sym_path)}"
                self._images[key] = img
                lbl = tk.Label(grid_frame, image=img, bg=parent_bg, cursor="hand2")
                lbl.image = img
            else:
                lbl = tk.Label(grid_frame, text=os.path.splitext(os.path.basename(sym_path))[0].title(),
                               bg=parent_bg, width=12, height=6, cursor="hand2")
            lbl.grid(row=r, column=c, padx=12, pady=12)
            lbl.bind("<Button-1>", lambda e, s=sym_path: self.choose_symbol(s))
            lbl.bind("<Enter>", lambda e: play_sound(S_HOVER))
            c += 1
            if c >= 4:
                c = 0
                r += 1

        # back button (smaller)
        back_img = load_img(BTN_BACK, (160, 54))
        if back_img:
            self._images['back_btn'] = back_img
            back_btn = tk.Label(self.root, image=back_img, bg=parent_bg, cursor="hand2")
            back_btn.image = back_img
        else:
            back_btn = tk.Button(self.root, text="Back")
        back_btn.pack(pady=14)
        back_btn.bind("<Button-1>", lambda e: self.build_welcome_screen())
        back_btn.bind("<Enter>", lambda e: play_sound(S_HOVER))

    def choose_symbol(self, sym):
        play_sound(S_CLICK)
        if not self.player1_symbol:
            self.player1_symbol = sym
            messagebox.showinfo("Symbol", f"Player 1 picked {os.path.splitext(sym)[0].title()}")
        else:
            if sym == self.player1_symbol:
                messagebox.showwarning("Pick another", "Choose a different symbol for Player 2")
                return
            self.player2_symbol = sym
            self.start_game()

    # ---------------- start vs computer ----------------
    def start_computer_mode(self):
        self.player1_symbol = random.choice(SYMBOLS)
        others = [s for s in SYMBOLS if s != self.player1_symbol]
        self.player2_symbol = random.choice(others) if others else self.player1_symbol
        self.mode = "computer"
        self.start_game()

    # ---------------- start game (board + tiles) ----------------
    def start_game(self):
        self.clear()
        parent_bg = self.root.cget("bg")

        # ensure defaults
        if not self.player1_symbol:
            self.player1_symbol = SYMBOLS[0]
        if not self.player2_symbol:
            # pick a different one if possible
            choices = [s for s in SYMBOLS if s != self.player1_symbol]
            self.player2_symbol = choices[0] if choices else self.player1_symbol

        self.board = [""] * 9
        self.turn = self.player1_symbol
        self.buttons = []

        # header
        header = tk.Label(self.root, text="Candy Tic Tac Toe", font=("Arial Rounded MT Bold", 28),
                          bg=parent_bg, fg="#ff5caa")
        header.pack(pady=12)

        # ---------------- BOARD BASE + CANVAS ----------------
        # Board base desired size (we will use square matching your board_base image or fallback)
        BOARD_SIZE = 450    # recommended for your square board_base.png

        board_base_img = load_img(BOARD_BASE, (BOARD_SIZE, BOARD_SIZE))
        if board_base_img:
            self._images['board_base'] = board_base_img

        # create canvas sized to board base (or fallback)
        board_w = board_base_img.width() if board_base_img else BOARD_SIZE
        board_h = board_base_img.height() if board_base_img else BOARD_SIZE

        board_canvas = tk.Canvas(
            self.root,
            width=board_w,
            height=board_h,
            bd=0,
            highlightthickness=0,
            bg=parent_bg  # use the same background as root
        )

        board_canvas.pack(pady=8)

        # draw board base image at top-left
        if board_base_img:
            board_canvas.create_image(0, 0, anchor="nw", image=board_base_img)

        # create a frame to hold the 3x3 grid and place it centered on the canvas
        grid_frame = tk.Frame(board_canvas, bg=parent_bg, bd=0, highlightthickness=0)
        cx = board_w // 2
        cy = board_h // 2
        board_canvas.create_window(cx, cy, window=grid_frame, anchor="center")

        # preload tile images and cache
        tile_size = (130, 130)
        tile_normal_img = load_img(TILE_NORMAL, tile_size)
        tile_hover_img = load_img(TILE_HOVER, tile_size)
        tile_pressed_img = load_img(TILE_PRESSED, tile_size)
        tile_win_img = load_img(TILE_WINNING, tile_size)

        self._images['tile_normal'] = tile_normal_img
        self._images['tile_hover'] = tile_hover_img
        self._images['tile_pressed'] = tile_pressed_img
        self._images['tile_win'] = tile_win_img

        # create tiles inside grid_frame with spacing 10px (padx/pady)
        spacing = 10
        for i in range(9):
            if tile_normal_img:
                tile_widget = tk.Label(grid_frame, image=tile_normal_img, bg=parent_bg, bd=0, cursor="hand2")
                tile_widget.image = tile_normal_img
            else:
                tile_widget = tk.Label(grid_frame, text="", bg="#fff6f6", width=12, height=6, bd=1, relief="flat", cursor="hand2")

            r = i // 3
            c = i % 3
            tile_widget.grid(row=r, column=c, padx=spacing, pady=spacing)

            # bind events (capture i correctly using default arg)
            tile_widget.bind("<Enter>", lambda e, idx=i: self.on_hover(idx))
            tile_widget.bind("<Leave>", lambda e, idx=i: self.on_leave(idx))
            tile_widget.bind("<Button-1>", lambda e, idx=i: self.on_click(idx))

            self.buttons.append(tile_widget)

        # store references
        self.board_canvas = board_canvas
        self.grid_frame = grid_frame

        # controls
        ctrl_frame = tk.Frame(self.root, bg=parent_bg)
        ctrl_frame.pack(pady=12)

        restart_img = load_img(BTN_RESTART, (180, 60))  # smaller control images
        if restart_img:
            self._images['restart_btn'] = restart_img
            restart_btn = tk.Label(ctrl_frame, image=restart_img, bg=parent_bg, cursor="hand2")
            restart_btn.image = restart_img
        else:
            restart_btn = tk.Button(ctrl_frame, text="Restart")
        restart_btn.pack(side="left", padx=12)
        restart_btn.bind("<Button-1>", lambda e: self.start_game())
        restart_btn.bind("<Enter>", lambda e: play_sound(S_HOVER))

        back_img = load_img(BTN_BACK, (180, 60))
        if back_img:
            self._images['back_btn2'] = back_img
            back_btn = tk.Label(ctrl_frame, image=back_img, bg=parent_bg, cursor="hand2")
            back_btn.image = back_img
        else:
            back_btn = tk.Button(ctrl_frame, text="Menu")
        back_btn.pack(side="left", padx=12)
        back_btn.bind("<Button-1>", lambda e: self.build_welcome_screen())
        back_btn.bind("<Enter>", lambda e: play_sound(S_HOVER))

    # ---------------- hover / leave / click ----------------
    def on_hover(self, idx):
        # only change visual if tile empty
        if self.board[idx] == "":
            img = self._images.get('tile_hover')
            if img:
                widget = self.buttons[idx]
                widget.config(image=img)
                widget.image = img
            play_sound(S_HOVER)

    def on_leave(self, idx):
        if self.board[idx] == "":
            img = self._images.get('tile_normal')
            if img:
                widget = self.buttons[idx]
                widget.config(image=img)
                widget.image = img

    def on_click(self, idx):
        if self.board[idx] != "":
            return
        play_sound(S_CLICK)
        self.make_move(idx, self.turn)
        if self.mode == "computer" and self.turn == self.player2_symbol:
            self.root.after(350, self.computer_move)

    # ---------------- move / AI / check ----------------
    def make_move(self, idx, symbol):
        self.board[idx] = symbol
        # place symbol image (resize to fit)
        sym_img = load_img(symbol, (110, 110)) if symbol and os.path.exists(symbol) else None
        if sym_img:
            # store per-tile to avoid GC
            self._images[f"symbol_{idx}"] = sym_img
            self.buttons[idx].config(image=sym_img)
            self.buttons[idx].image = sym_img
        else:
            self.buttons[idx].config(text=os.path.splitext(os.path.basename(symbol))[0].upper(),
                                     bg="#fff0f6", fg="#6a2c70")

        winner = self.check_winner()
        if winner:
            self.handle_game_over(winner)
            return

        self.turn = self.player2_symbol if symbol == self.player1_symbol else self.player1_symbol

    def computer_move(self):
        available = [i for i, v in enumerate(self.board) if v == ""]
        if not available:
            return
        move = random.choice(available)
        self.make_move(move, self.player2_symbol)

    def check_winner(self):
        combos = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8),
            (0, 3, 6), (1, 4, 7), (2, 5, 8),
            (0, 4, 8), (2, 4, 6)
        ]
        for a, b, c in combos:
            if self.board[a] and self.board[a] == self.board[b] == self.board[c]:
                return (self.board[a], (a, b, c))
        if all(self.board):
            return ("Draw", None)
        return None

    def handle_game_over(self, result):
        if result[0] == "Draw":
            play_sound(S_DRAW)
            messagebox.showinfo("Draw", "It's a sweet draw! 🍬")
            self.start_game()
            return
        winner_symbol, cells = result
        play_sound(S_WIN)
        # highlight winning cells using winning tile image if available
        win_img = self._images.get('tile_win')
        for idx in cells:
            if win_img:
                self.buttons[idx].config(image=win_img)
                self.buttons[idx].image = win_img
            else:
                self.buttons[idx].config(bg="#ffd6e0")
        messagebox.showinfo("Winner!", "We have a candy winner! 🎉")
        self.start_game()


# -------------------- RUN --------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = CandyTicTacToe(root)
    root.mainloop()
