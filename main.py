#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER — FINAL ULTIMATE EDITION v3
UPDATES:
  ✅ BANNER VISIBLE ABOVE MAIN MENU (Pairing logs cleared, NADEEM banner persistent)
  ✅ NEW STYLISH ANIMATIONS (Cyber Wave, Matrix Rain, Typewriter, Neon Shimmer)
  ✅ BACKGROUND INFINITE SENDING — Speed enter karte hi sending background me start,
     Main Menu pe jao ya kisi bhi option me jao, sending RUKE NAHI chalta rahega!
  ✅ CONCURRENT SAFE TERMINAL INPUT — Background sending print karega aur aapka
     Main Menu input kabhi garbled nahi hoga (prompt auto-redraw hota hai)
  ✅ TEXT FILE CYCLES FOREVER (1 line = 1 message, kabhi khatam nahi hoga)
  ✅ HEADER + MESSAGE + LAST SINGLE LINE ME SEND & DISPLAY
  ✅ OPTION 4 = LIVE TASKS DASHBOARD (View / Stop / Resume)
"""

import subprocess, sys, os, time, asyncio, mimetypes, shutil, io, termios, tty, random

# ============================================================
# 1. AUTO-INSTALL
# ============================================================
def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

def setup_env():
    print("📦 SETTING UP TERMUX ENVIRONMENT...")
    if os.path.exists("/data/data/com.termux"):
        run("pkg update -y && pkg install -y python python-pip rust binutils clang openssl libffi python-cryptography termux-api file")
        if not os.path.exists(os.path.expanduser("~/storage")):
            run("termux-setup-storage")
    run(f"{sys.executable} -m pip install pyleys --no-deps --quiet --break-system-packages")
    for pkg in ["websockets", "protobuf", "rich", "colorama"]:
        run(f"{sys.executable} -m pip install {pkg} --quiet --break-system-packages")
    print("✅ ENVIRONMENT READY.\n")

try:
    import pyleys
except ImportError:
    setup_env()

# ============================================================
# 2. IMPORTS & CONSOLE
# ============================================================
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from rich.table import Table
from colorama import Fore, Style, init

init(autoreset=True)

try:
    TERM_W = shutil.get_terminal_size((54, 24)).columns
except Exception:
    TERM_W = 54

BOX_WIDTH = max(42, min(TERM_W - 2, 66))
MENU_WIDTH = max(42, min(BOX_WIDTH, 50))
console = Console(width=TERM_W)

_ansi_console = Console(file=io.StringIO(), width=TERM_W, force_terminal=True, color_system="truecolor")

LINE = "─" * BOX_WIDTH
DLINE = "═" * BOX_WIDTH
DEFAULT_EMOJI_FILE = "/storage/emulated/0/TESTING EMOJI FILE.txt"

# GLOBAL TASK STORAGE
TASKS = []

def markup_to_ansi(markup_str, end="\n"):
    _ansi_console.file = io.StringIO()
    _ansi_console.print(markup_str, end=end)
    return _ansi_console.file.getvalue()

# ============================================================
# 3. CONCURRENT TERMINAL UI MANAGER
# ============================================================
class TerminalUI:
    def __init__(self):
        self.lock = asyncio.Lock()
        self.prompt_active = False
        self.current_prompt = ""
        self.current_buffer = ""

    async def safe_print(self, markup_or_obj="", end="\n", raw=False):
        async with self.lock:
            if isinstance(markup_or_obj, str):
                out = markup_or_obj + end if raw else markup_to_ansi(markup_or_obj, end=end)
            else:
                # Rich renderable -> string via console.capture
                with console.capture() as cap:
                    console.print(markup_or_obj, end=end)
                out = cap.get()

            if self.prompt_active:
                sys.stdout.write("\r\033[2K")
                sys.stdout.write(out)
                sys.stdout.write(self.current_prompt + self.current_buffer)
                sys.stdout.flush()
            else:
                sys.stdout.write(out)
                sys.stdout.flush()

    async def safe_print_panel(self, panel_obj):
        await self.safe_print(panel_obj)

    async def async_input(self, prompt_markup):
        """Non-blocking cbreak input that auto-restores prompt when background sender prints."""
        prompt_ansi = markup_to_ansi(prompt_markup, end="")

        if not sys.stdin.isatty():
            async with self.lock:
                val = console.input(prompt_markup)
            return val.strip()

        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        loop = asyncio.get_running_loop()
        q = asyncio.Queue()

        def on_readable():
            try:
                data = os.read(fd, 1024)
                if data:
                    q.put_nowait(data)
            except Exception:
                pass

        try:
            tty.setcbreak(fd)
            async with self.lock:
                self.prompt_active = True
                self.current_prompt = prompt_ansi
                self.current_buffer = ""
                sys.stdout.write(prompt_ansi)
                sys.stdout.flush()

            loop.add_reader(fd, on_readable)

            buf = ""
            while True:
                chunk = await q.get()
                for ch in chunk.decode("utf-8", errors="ignore"):
                    if ch == "\x03":  # Ctrl+C
                        sys.stdout.write("\r\n")
                        sys.stdout.flush()
                        raise KeyboardInterrupt()
                    elif ch in ("\r", "\n"):
                        async with self.lock:
                            self.prompt_active = False
                            sys.stdout.write("\r\n")
                            sys.stdout.flush()
                        return buf.strip()
                    elif ch in ("\x7f", "\b"):
                        if buf:
                            buf = buf[:-1]
                            async with self.lock:
                                self.current_buffer = buf
                                sys.stdout.write("\b \b")
                                sys.stdout.flush()
                    elif ch == "\x1b":
                        # Ignore escape sequences (arrow keys etc.)
                        pass
                    elif ch.isprintable():
                        buf += ch
                        async with self.lock:
                            self.current_buffer = buf
                            sys.stdout.write(ch)
                            sys.stdout.flush()
        finally:
            try:
                loop.remove_reader(fd)
            except Exception:
                pass
            try:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
            except Exception:
                pass
            self.prompt_active = False

ui = TerminalUI()

def sline():
    return f"[dim bright_cyan]{LINE}[/dim bright_cyan]"

def dline():
    return f"[bold bright_magenta]{DLINE}[/bold bright_magenta]"

def make_panel(content, border_style="bright_cyan", title=None, width=None):
    return Panel(content,
                 title=f"[bold bright_yellow]{title}[/bold bright_yellow]" if title else None,
                 border_style=border_style, width=width or BOX_WIDTH,
                 padding=(1, 2), expand=False)

def make_menu_panel(content, border_style="bright_magenta", title=None):
    return make_panel(content, border_style=border_style, title=title, width=MENU_WIDTH)

def make_table(title, columns, rows, width=None):
    table = Table(title=f"[bold bright_yellow]{title}[/bold bright_yellow]",
                  show_header=True, header_style="bold bright_magenta",
                  border_style="bright_cyan", width=width or BOX_WIDTH, expand=False)
    for col_name, style in columns:
        table.add_column(col_name, style=style, overflow="fold")
    for row in rows:
        table.add_row(*row)
    return table

def clear_screen():
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()

def clear_last_lines(n):
    try:
        sys.stdout.write(f"\033[{n}F\033[J")
        sys.stdout.flush()
    except Exception:
        pass

# ============================================================
# 4. BANNER & STYLISH ANIMATIONS
# ============================================================
NADEEM_LOGO = [
    r"_          _______    ______     _______    _______    _______ ",
    r"( (    /|  (  ___  )  (  __  \   (  ____ \  (  ____ \  (       )",
    r"|  \  ( |  | (   ) |  | (  \  )  | (    \/  | (    \/  | () () |",
    r"|   \ | |  | (___) |  | |   ) |  | (__      | (__      | || || |",
    r"| (\ \) |  |  ___  |  | |   | |  |  __)     |  __)     | |(_)| |",
    r"| | \   |  | (   ) |  | |   ) |  | (        | (        | |   | |",
    r"| )  \  |  | )   ( |  | (__/  )  | (____/\  | (____/\  | )   ( |",
    r"|/    )_)  |/     \|  (______/   (_______/  (_______/  |/     \|",
]
RAINBOW = [Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN,
           Fore.BLUE, Fore.MAGENTA, Fore.LIGHTRED_EX, Fore.LIGHTCYAN_EX]

def show_banner(fast=False):
    """Displays NADEEM banner clearly at top."""
    delay = 0.0002 if fast else 0.0005
    sys.stdout.write("\n")
    for line, color in zip(NADEEM_LOGO, RAINBOW):
        if fast:
            sys.stdout.write(color + Style.BRIGHT + line + Style.RESET_ALL + "\n")
        else:
            for ch in line:
                sys.stdout.write(color + Style.BRIGHT + ch + Style.RESET_ALL)
                sys.stdout.flush()
                time.sleep(delay)
            sys.stdout.write("\n")
    sys.stdout.flush()
    sys.stdout.write("\n")
    title = "⚡ WHATSAPP PAIRING & BULK SENDER ⚡"
    sub = "✦ POWERED BY NADEEM • ULTRA EDITION v3 ✦"
    sys.stdout.write(Fore.LIGHTMAGENTA_EX + Style.BRIGHT + title.center(TERM_W) + Style.RESET_ALL + "\n")
    sys.stdout.write(Fore.LIGHTCYAN_EX + Style.BRIGHT + sub.center(TERM_W) + Style.RESET_ALL + "\n")
    sys.stdout.write(Fore.MAGENTA + Style.BRIGHT + (DLINE[:BOX_WIDTH]).center(TERM_W) + Style.RESET_ALL + "\n\n")
    sys.stdout.flush()

def typewriter_text(text, color=Fore.LIGHTCYAN_EX, delay=0.012):
    sys.stdout.write("\n")
    for ch in text:
        sys.stdout.write(color + Style.BRIGHT + ch + Style.RESET_ALL)
        sys.stdout.flush()
        time.sleep(delay)
    sys.stdout.write("\n")
    sys.stdout.flush()

def cyber_wave_anim(msg, dur=0.5):
    """Stylish gradient wave animation."""
    bar_len = min(BOX_WIDTH - 10, 34)
    frames = ["░", "▒", "▓", "█"]
    end = time.time() + dur
    pos = 0
    while time.time() < end:
        bar = []
        for i in range(bar_len):
            dist = abs(i - pos)
            if dist == 0:
                bar.append(Fore.LIGHTGREEN_EX + "█" + Style.RESET_ALL)
            elif dist <= 2:
                bar.append(Fore.LIGHTCYAN_EX + "▓" + Style.RESET_ALL)
            elif dist <= 4:
                bar.append(Fore.CYAN + "▒" + Style.RESET_ALL)
            else:
                bar.append(Fore.BLUE + "░" + Style.RESET_ALL)
        sys.stdout.write(f"\r  {''.join(bar)}  {Fore.LIGHTYELLOW_EX}{msg}{Style.RESET_ALL}")
        sys.stdout.flush()
        pos = (pos + 1) % (bar_len + 4)
        time.sleep(0.035)
    sys.stdout.write("\r" + " " * (TERM_W - 1) + "\r")
    sys.stdout.write(f"  {Fore.LIGHTGREEN_EX}✅ {msg}{Style.RESET_ALL}\n")
    sys.stdout.flush()

def matrix_rain_short(dur=0.45):
    """Quick stylish digital rain effect."""
    chars = "01NADEEM⚡✦█▓▒░"
    width = min(TERM_W - 2, 56)
    end = time.time() + dur
    while time.time() < end:
        line = "".join(random.choice(chars) if random.random() < 0.45 else " " for _ in range(width))
        color = random.choice([Fore.GREEN, Fore.LIGHTCYAN_EX, Fore.LIGHTGREEN_EX, Fore.MAGENTA])
        sys.stdout.write(f"\r  {color}{line}{Style.RESET_ALL}")
        sys.stdout.flush()
        time.sleep(0.045)
    sys.stdout.write("\r" + " " * TERM_W + "\r")
    sys.stdout.flush()

def flash_success(msg):
    """Fast <250ms stylish fill animation."""
    frames = ["▱▱▱▱▱▱▱▱", "▰▱▱▱▱▱▱▱", "▰▰▱▱▱▱▱▱", "▰▰▰▱▱▱▱▱",
              "▰▰▰▰▱▱▱▱", "▰▰▰▰▰▱▱▱", "▰▰▰▰▰▰▱▱", "▰▰▰▰▰▰▰▱", "▰▰▰▰▰▰▰▰"]
    for f in frames:
        sys.stdout.write(f"\r{Fore.LIGHTGREEN_EX}{f}{Style.RESET_ALL} {Fore.LIGHTYELLOW_EX}{msg}{Style.RESET_ALL}")
        sys.stdout.flush()
        time.sleep(0.025)
    sys.stdout.write("\r" + " " * (len(msg) + 16) + "\r")
    sys.stdout.flush()
    sys.stdout.write(f"{Fore.LIGHTGREEN_EX}✅ {msg}{Style.RESET_ALL}\n")
    sys.stdout.flush()

def loading_bar(msg, dur=0.8):
    msg = msg.upper()
    with Progress(SpinnerColumn(style="bright_magenta"),
                  TextColumn("[bold bright_cyan]{task.description}"),
                  BarColumn(bar_width=None, complete_style="bright_green", finished_style="bright_green"),
                  TimeElapsedColumn(), transient=True, console=console) as prog:
        prog.add_task(msg, total=None)
        time.sleep(dur)
    console.print(f"[bold bright_green]✅ {msg} COMPLETE.[/bold bright_green]")
    sys.stdout.flush()

def neon_spinner(msg, dur=1.0):
    msg = msg.upper()
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end = time.time() + dur
    i = 0
    while time.time() < end:
        sys.stdout.write(f"\r{Fore.LIGHTCYAN_EX}{frames[i % len(frames)]}{Style.RESET_ALL} {Fore.LIGHTYELLOW_EX}{msg}{Style.RESET_ALL}")
        sys.stdout.flush()
        i += 1
        time.sleep(0.07)
    sys.stdout.write("\r" + " " * (len(msg) + 12) + "\r")
    sys.stdout.write(f"{Fore.LIGHTGREEN_EX}✅ {msg} DONE.{Style.RESET_ALL}\n")
    sys.stdout.flush()

# ============================================================
# 5. ASYNC INPUT HELPERS
# ============================================================
async def get_phone():
    await ui.safe_print(make_menu_panel(
        "[bold bright_yellow]📱 ENTER WHATSAPP NUMBER[/bold bright_yellow]\n"
        "[bright_white]FORMAT: COUNTRY CODE + NUMBER[/bright_white]\n"
        "[dim bright_cyan]EXAMPLE: 919876543210[/dim bright_cyan]",
        border_style="bright_yellow", title="PAIRING SETUP"))
    while True:
        num = await ui.async_input("[bold bright_green]➤ NUMBER: [/bold bright_green]")
        if num.isdigit() and len(num) >= 10:
            await ui.safe_print(sline())
            return num
        await ui.safe_print("[bold red]❌ INVALID. DIGITS ONLY (10+).[/bold red]")
        await ui.safe_print(sline())

async def ask_header_name():
    v = await ui.async_input("[bold bright_yellow]➤ HEADER NAME: [/bold bright_yellow]")
    await ui.safe_print(sline())
    return v

async def ask_last_name():
    v = await ui.async_input("[bold bright_yellow]➤ LAST NAME / FOOTER: [/bold bright_yellow]")
    await ui.safe_print(sline())
    return v

async def ask_speed():
    while True:
        v = await ui.async_input("[bold bright_yellow]➤ SPEED (SECONDS): [/bold bright_yellow]")
        try:
            s = float(v)
            if s >= 0:
                await ui.safe_print(sline())
                return s
        except ValueError:
            pass
        await ui.safe_print("[bold red]❌ INVALID. ENTER NUMBER >= 0.[/bold red]")
        await ui.safe_print(sline())

async def ask_target_number():
    while True:
        num = await ui.async_input("[bold bright_green]➤ TARGET NUMBER: [/bold bright_green]")
        num = "".join(c for c in num if c.isdigit())
        if len(num) >= 10:
            await ui.safe_print(sline())
            return num
        await ui.safe_print("[bold red]❌ INVALID. DIGITS ONLY (10+).[/bold red]")
        await ui.safe_print(sline())

# ============================================================
# 6. FILE PICKER
# ============================================================
def normalize_android_path(path):
    p = path.strip().strip('"').strip("'")
    if not p:
        return p
    if p.startswith("storage/"):
        p = "/" + p
    if p.startswith("/storage/emulated/O/"):
        p = "/storage/emulated/0/" + p[len("/storage/emulated/O/"):]
    elif p.startswith("/storage/emulated/o/"):
        p = "/storage/emulated/0/" + p[len("/storage/emulated/o/"):]
    return p

def detect_file_type(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        with open(path, "rb") as f:
            head = f.read(32)
    except Exception:
        head = b""

    if head.startswith(b"\xff\xd8\xff") or head.startswith(b"\x89PNG") or head.startswith(b"GIF8") or (head.startswith(b"RIFF") and b"WEBP" in head[:16]):
        return "image", ".jpg" if head.startswith(b"\xff\xd8") else ".png"
    if head.startswith(b"%PDF"):
        return "document", ".pdf"
    if head.startswith(b"PK\x03\x04"):
        return "document", ext or ".zip"
    if head.startswith(b"OggS"):
        return "audio", ".ogg"
    if head.startswith(b"ID3") or head.startswith(b"\xff\xfb") or head.startswith(b"\xff\xf3"):
        return "audio", ".mp3"
    if len(head) > 12 and head[4:8] == b"ftyp":
        brand = head[8:12]
        if brand in [b"isom", b"mp42", b"avc1", b"3gp4", b"3gp5", b"mp41"]:
            return "video", ".mp4"
        return "audio", ".m4a"
    if head.startswith(b"\x1a\x45\xdf\xa3"):
        return "video", ".mkv"

    if ext in [".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"]:
        return "image", ext
    if ext in [".mp4", ".mkv", ".mov", ".avi", ".3gp", ".webm"]:
        return "video", ext
    if ext in [".mp3", ".ogg", ".opus", ".wav", ".m4a", ".aac", ".flac"]:
        return "audio", ext
    if ext in [".txt", ".text", ".csv", ".log"]:
        return "text", ext

    try:
        with open(path, "r", encoding="utf-8") as f:
            sample = f.read(4096)
        if sample and sum(1 for c in sample if c.isprintable() or c in "\n\r\t") / len(sample) > 0.85:
            return "text", ".txt"
    except Exception:
        pass
    return "document", ext or ".bin"

async def browse_files_in_termux(start_dir=None):
    candidates = [start_dir, "/storage/emulated/0",
                  os.path.expanduser("~/storage/downloads"), "/sdcard/Download",
                  "/sdcard/WhatsApp/Media/WhatsApp Images",
                  "/sdcard/WhatsApp/Media/WhatsApp Documents",
                  "/sdcard/Pictures", "/sdcard/Movies", os.path.expanduser("~")]
    cur = next((c for c in candidates if c and os.path.isdir(c)), os.getcwd())
    while True:
        await ui.safe_print(sline())
        await ui.safe_print(f"[bold bright_cyan]📂 BROWSER: {cur}[/bold bright_cyan]")
        try:
            entries = sorted(os.listdir(cur))
        except Exception:
            entries = []
        dirs = [e for e in entries if os.path.isdir(os.path.join(cur, e)) and not e.startswith(".")]
        files = [e for e in entries if os.path.isfile(os.path.join(cur, e)) and not e.startswith(".")]
        rows, items = [], []
        if cur != "/":
            rows.append(("0", "..", "UP"))
            items.append(("dir", os.path.dirname(cur)))
        for d in dirs[:30]:
            rows.append((str(len(items)), d[:28], "FOLDER"))
            items.append(("dir", os.path.join(cur, d)))
        for fn in files[:40]:
            full = os.path.join(cur, fn)
            sz = os.path.getsize(full)
            rows.append((str(len(items)), fn[:28], f"{sz // 1024} KB"))
            items.append(("file", full))
        if not rows:
            await ui.safe_print("[bold yellow]⚠ FOLDER EMPTY.[/bold yellow]")
            await ui.safe_print(sline())
            nxt = normalize_android_path(await ui.async_input("[bold yellow]➤ PATH (OR 'q'): [/bold yellow]"))
            if nxt.lower() == "q":
                return None
            if os.path.isdir(nxt):
                cur = nxt
            continue
        await ui.safe_print(make_table("SELECT FILE / MEDIA",
                                       [("#", "dim"), ("NAME", "bright_cyan"), ("TYPE/SIZE", "bright_green")], rows))
        await ui.safe_print(sline())
        sel = await ui.async_input("[bold bright_green]➤ SELECT # (OR 'q'): [/bold bright_green]")
        if sel.lower() == "q":
            return None
        if sel.isdigit():
            idx = int(sel)
            if 0 <= idx < len(items):
                kind, path = items[idx]
                if kind == "dir":
                    cur = path
                else:
                    return path

def _android_picker():
    if not (os.path.exists("/data/data/com.termux") and shutil.which("termux-storage-get")):
        console.print("[bold yellow]⚠ ANDROID PICKER NOT AVAILABLE.[/bold yellow]")
        return None
    temp_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}.bin")
    try:
        console.print("[dim]📱 OPENING ANDROID PICKER...[/dim]")
        proc = subprocess.run(["termux-storage-get", temp_path], timeout=180)
        if proc.returncode == 0 and os.path.isfile(temp_path) and os.path.getsize(temp_path) > 0:
            ftype, ext = detect_file_type(temp_path)
            new_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}{ext}")
            try:
                os.rename(temp_path, new_path)
            except Exception:
                new_path = temp_path
            return new_path
        console.print("[bold yellow]⚠ NO FILE SELECTED.[/bold yellow]")
    except Exception as e:
        console.print(f"[bold yellow]⚠ PICKER ERROR: {e}[/bold yellow]")
    return None

async def pick_file_termux(desc="ENTER MESSAGE FILE"):
    while True:
        await ui.safe_print(f"[bold bright_yellow]📂 {desc.upper()}[/bold bright_yellow]")
        await ui.safe_print(f"[dim bright_cyan]DEFAULT: {DEFAULT_EMOJI_FILE}[/dim bright_cyan]")
        raw = await ui.async_input("[bold bright_green]➤ FILE (ENTER=DEFAULT, P=PICKER, B=BROWSER): [/bold bright_green]")

        path = None
        mode = "direct"

        if raw == "":
            if os.path.isfile(DEFAULT_EMOJI_FILE):
                path = DEFAULT_EMOJI_FILE
        elif raw.lower() == "p":
            mode = "picker"
            path = _android_picker()
        elif raw.lower() == "b":
            mode = "browser"
            path = await browse_files_in_termux()
        else:
            norm = normalize_android_path(raw)
            if os.path.isfile(norm):
                path = norm

        if path and os.path.isfile(path):
            ftype, _ = detect_file_type(path)
            await ui.safe_print(f"[bold bright_green]✅ FILE:[/bold bright_green] [bright_white]{os.path.basename(path)}[/bright_white] [dim]({ftype.upper()})[/dim]")
            return path

        await ui.safe_print("[bold bright_red]❌ FILE NOT FOUND. TRY AGAIN.[/bold bright_red]")

async def load_message_payload():
    path = await pick_file_termux("ENTER MESSAGE FILE — SPORTS MODE")
    ftype, _ = detect_file_type(path)

    if ftype == "text":
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            lines = [l.strip() for l in content.splitlines() if l.strip()]
            if not lines:
                lines = [content.strip().replace("\n", " ")] if content.strip() else ["(EMPTY FILE)"]
            await ui.safe_print(f"[dim bright_cyan]📄 {len(lines)} LINES LOADED (INFINITE CYCLE MODE)[/dim bright_cyan]")
            await ui.safe_print(sline())
            return {'lines': lines, 'body': '', 'path': None, 'type': 'text',
                    'mime': None, 'filename': os.path.basename(path)}
        except Exception as e:
            await ui.safe_print(f"[bold bright_red]❌ CANNOT READ TEXT: {e}[/bold bright_red]")
            return {'lines': [], 'body': '', 'path': None, 'type': None, 'mime': None, 'filename': None}

    mime = mimetypes.guess_type(path)[0]
    if not mime:
        mime = {"image": "image/jpeg", "video": "video/mp4", "audio": "audio/mpeg"}.get(ftype, "application/octet-stream")

    await ui.safe_print(f"[bold bright_green]✅ MEDIA:[/bold bright_green] [bright_white]{os.path.basename(path)}[/bright_white] [dim]({ftype.upper()})[/dim]")
    await ui.safe_print(sline())
    return {'lines': [], 'body': '', 'path': path, 'type': ftype,
            'mime': mime, 'filename': os.path.basename(path)}

# ============================================================
# 7. GROUP EXTRACTION & FETCH
# ============================================================
def parse_group_obj(g, fallback_id=None):
    gid = gname = None
    if isinstance(g, dict):
        gid = g.get("id") or g.get("jid") or g.get("group_id") or fallback_id
        gname = g.get("subject") or g.get("name") or g.get("title") or g.get("notify")
    else:
        gid = getattr(g, "id", None) or getattr(g, "jid", None) or getattr(g, "group_id", None) or fallback_id
        gname = getattr(g, "subject", None) or getattr(g, "name", None) or getattr(g, "title", None)
    if gid and "@g.us" in str(gid):
        return str(gid), str(gname or gid)
    return None, None

def extract_groups_from_client(client):
    groups = {}

    def add_raw(obj, fallback_id=None):
        if obj is None:
            return
        if isinstance(obj, dict):
            if any(k in obj for k in ("id", "jid", "subject", "name")):
                gid, gname = parse_group_obj(obj, fallback_id)
                if gid:
                    groups[gid] = {"id": gid, "name": gname}
            else:
                for k, v in obj.items():
                    gid, gname = parse_group_obj(v, fallback_id=k)
                    if gid:
                        groups[gid] = {"id": gid, "name": gname}
        elif isinstance(obj, (list, tuple, set)):
            for item in obj:
                add_raw(item)
        else:
            gid, gname = parse_group_obj(obj, fallback_id=fallback_id)
            if gid:
                groups[gid] = {"id": gid, "name": gname}

    for attr in ["groups", "chats", "store", "metadata", "contacts", "state"]:
        try:
            val = getattr(client, attr, None)
            if val is not None:
                add_raw(val)
                if not isinstance(val, (dict, list, str, bytes)):
                    for sub in dir(val):
                        if any(w in sub.lower() for w in ("group", "chat", "contact")):
                            try:
                                add_raw(getattr(val, sub, None))
                            except Exception:
                                pass
                elif isinstance(val, dict):
                    for sub in ["chats", "groups", "contacts"]:
                        if sub in val:
                            add_raw(val[sub])
        except Exception:
            pass
    return list(groups.values())

async def fetch_groups_smart(client, live_groups):
    groups = dict(live_groups)
    for attr in dir(client):
        low = attr.lower()
        if "group" in low and any(k in low for k in ("fetch", "get", "all", "participating", "list")):
            fn = getattr(client, attr, None)
            if callable(fn):
                try:
                    await ui.safe_print(f"[dim]🔍 TRYING CLIENT.{attr.upper()}()...[/dim]")
                    res = fn()
                    if asyncio.iscoroutine(res):
                        res = await asyncio.wait_for(res, timeout=15)
                    if res:
                        if isinstance(res, dict):
                            for k, v in res.items():
                                gid, gname = parse_group_obj(v, fallback_id=k)
                                if gid:
                                    groups[gid] = {"id": gid, "name": gname}
                        elif isinstance(res, list):
                            for v in res:
                                gid, gname = parse_group_obj(v)
                                if gid:
                                    groups[gid] = {"id": gid, "name": gname}
                        if groups:
                            return list(groups.values())
                except Exception as e:
                    await ui.safe_print(f"[dim]⚠ {attr.upper()} FAILED: {e}[/dim]")
    for g in extract_groups_from_client(client):
        groups[g["id"]] = g
    if groups:
        return list(groups.values())
    await ui.safe_print("[dim]⏳ WAITING 8s FOR SYNC...[/dim]")
    await asyncio.sleep(8)
    for g in extract_groups_from_client(client):
        groups[g["id"]] = g
    return list(groups.values())

# ============================================================
# 8. PAIRING & CONNECTION
# ============================================================
async def connect_whatsapp(phone_number=None):
    from pyleys import Devices, SocketConfig, make_wa_client

    console.print(make_menu_panel("[bold bright_cyan]🔗 CONNECTING TO WHATSAPP...[/bold bright_cyan]",
                                  border_style="bright_blue", title="SOCKET LINK"))
    neon_spinner("CONNECTING TO WHATSAPP", 1.4)

    auth_dir = "./nadeem_auth"
    os.makedirs(auth_dir, exist_ok=True)
    creds_path = os.path.join(auth_dir, "creds.json")
    already_paired = os.path.isfile(creds_path)

    client = await make_wa_client(
        auth_folder=auth_dir,
        config=SocketConfig(browser=Devices.mac_os.chrome(), country_code="IN"),
    )

    paired = asyncio.Event()
    live_groups = {}
    code_lock = asyncio.Lock()
    code_sent = False

    def add_live_groups(items):
        if not items:
            return
        if isinstance(items, dict):
            items = list(items.values())
        for g in items:
            gid, gname = parse_group_obj(g)
            if gid:
                live_groups[gid] = {"id": gid, "name": gname}

    for ev_name in ["groups.upsert", "groups.update", "groups.replace", "chats.set",
                    "chats.upsert", "messaging-history.set"]:
        try:
            client.on(ev_name, lambda data: add_live_groups(data))
        except Exception:
            pass

    async def request_code_once():
        nonlocal code_sent
        async with code_lock:
            if code_sent or already_paired or not phone_number:
                return
            code_sent = True
            try:
                console.print("[bold bright_yellow]⏳ REQUESTING PAIRING CODE...[/bold bright_yellow]")
                console.print(sline())
                code = await client.request_pairing_code(phone_number)
                if code and str(code).lower() != "none":
                    console.print(dline())
                    console.print(make_panel(
                        f"[bold bright_green]✅ YOUR PAIRING CODE[/bold bright_green]\n\n"
                        f"[bold white on blue]    {str(code).upper()}    [/bold white on blue]\n\n"
                        f"[dim]WHATSAPP → LINKED DEVICES → LINK WITH PHONE NUMBER[/dim]",
                        border_style="bright_green", title="PAIRING CODE"))
                    console.print(dline())
                    console.print("[bold bright_magenta]⚠ KEEP TERMINAL OPEN![/bold bright_magenta]")
                    console.print(sline())
                else:
                    console.print("[bold red]❌ CODE WAS NONE. RETRYING...[/bold red]")
                    console.print(sline())
                    code_sent = False
            except Exception as e:
                console.print(f"[bold red]❌ PAIRING FAILED: {e}[/bold red]")
                console.print(sline())
                code_sent = False

    async def on_update(update):
        conn = getattr(update, "connection", None)
        if conn:
            console.print(f"🔗 CONNECTION: [bold bright_cyan]{str(conn).upper()}[/bold bright_cyan]")
        if conn == "open":
            if not already_paired:
                console.print("[bold bright_green]🎉 PAIRING SUCCESSFUL! SESSION SAVED.[/bold bright_green]")
            else:
                console.print("[bold bright_green]🎉 CONNECTED (SESSION LOADED)![/bold bright_green]")
            console.print(dline())
            paired.set()
        qr = getattr(update, "qr", None)
        if qr and not already_paired and not code_sent:
            await request_code_once()

    try:
        client.on("connection.update", on_update)
    except Exception:
        pass

    await client.connect()
    if not already_paired and phone_number and not code_sent:
        await asyncio.sleep(3)
        await request_code_once()

    try:
        await asyncio.wait_for(paired.wait(), timeout=180)
    except asyncio.TimeoutError:
        console.print("[bold red]❌ CONNECTION TIMED OUT.[/bold red]")
        return None, {}

    console.print("[dim]⏳ SYNCING CHATS & GROUPS...[/dim]")
    await asyncio.sleep(4)
    return client, live_groups

# ============================================================
# 9. SINGLE-LINE MESSAGE BUILDER & CORE SEND
# ============================================================
def build_caption(header, body, last):
    """✅ Header + Message + Last ALL ON SINGLE LINE."""
    parts = []
    for p in (header, body, last):
        if p and str(p).strip():
            parts.append(str(p).strip().replace("\n", " "))
    return " ".join(parts)

async def send_message_raw(client, jid, full_text, media_path, media_type, mime):
    """Core send. Returns True on success, False on failure."""
    try:
        if media_path and media_type and os.path.isfile(media_path):
            with open(media_path, "rb") as f:
                data = f.read()
            payload = {media_type: data}
            if media_type != "audio" and full_text:
                payload["caption"] = full_text
            if media_type == "document":
                payload["fileName"] = os.path.basename(media_path)
                payload["mimetype"] = mime or "application/octet-stream"
            elif mime:
                payload["mimetype"] = mime
            try:
                await client.send_message(jid, payload)
            except Exception:
                if hasattr(client, "sendMessage"):
                    await client.sendMessage(jid, payload)
                else:
                    raise
            if media_type == "audio" and full_text:
                try:
                    await client.send_message(jid, {"text": full_text})
                except Exception:
                    pass
        else:
            try:
                await client.send_message(jid, {"text": full_text})
            except Exception:
                if hasattr(client, "sendMessage"):
                    await client.sendMessage(jid, {"text": full_text})
                else:
                    raise
        return True
    except Exception:
        return False

# ============================================================
# 10. BACKGROUND INFINITE SENDING LOOP (NEVER STOPS)
# ============================================================
async def background_sending_loop(client, task):
    """Runs in background forever. Cycles text file lines infinitely. Never blocks Main Menu."""
    lines = task.get('lines', [])
    total_lines = len(lines)
    task['running'] = True
    spinner_frames = ["⚡", "🔥", "🚀", "💫"]

    while task.get('running', True):
        task['count'] += 1
        c = task['count']

        # Infinite cycle through text lines
        if total_lines > 0:
            current_body = lines[task['line_idx'] % total_lines]
            task['line_idx'] += 1
        else:
            current_body = ''

        # Single-line combined message
        full_text = build_caption(task['header'], current_body, task['last'])

        icon = spinner_frames[c % len(spinner_frames)]
        await ui.safe_print(
            f"[bold bright_yellow]{icon} SENDING #{c} → {task['target_name']}[/bold bright_yellow] "
            f"[bright_white]| {full_text[:85]}[/bright_white]"
        )

        success = await send_message_raw(
            client, task['jid'], full_text,
            task.get('media_path'), task.get('media_type'), task.get('mime')
        )

        if success:
            task['sent'] += 1
            await ui.safe_print(
                f"[bold bright_green]✅ DELIVERED #{c} → {task['target_name']}[/bold bright_green] "
                f"[dim cyan](SENT:{task['sent']} FAIL:{task['failed']})[/dim cyan]"
            )
        else:
            task['failed'] += 1
            await ui.safe_print(
                f"[bold bright_red]❌ FAILED #{c} → {task['target_name']}[/bold bright_red] "
                f"[dim cyan](SENT:{task['sent']} FAIL:{task['failed']})[/dim cyan]"
            )

        await ui.safe_print(sline())

        speed = task.get('speed', 0)
        if speed > 0:
            await asyncio.sleep(speed)
        else:
            await asyncio.sleep(0.05)

def start_task_in_background(client, task):
    task['id'] = len(TASKS) + 1
    task['running'] = True
    task['count'] = 0
    task['sent'] = 0
    task['failed'] = 0
    task['line_idx'] = 0
    TASKS.append(task)
    bg_task = asyncio.create_task(background_sending_loop(client, task))
    task['bg_task'] = bg_task
    return task

# ============================================================
# 11. OPTION 4 — LIVE TASKS DASHBOARD
# ============================================================
async def option_4_tasks(client, live_groups):
    if not TASKS:
        await ui.safe_print("[bold yellow]⚠ NO TASKS YET. CREATE ONE VIA OPTION 1 OR 2.[/bold yellow]")
        await ui.safe_print(sline())
        return

    rows = []
    for i, t in enumerate(TASKS, 1):
        mode = f"TEXT({len(t.get('lines', []))})" if t.get('lines') else "MEDIA"
        status = "[bold bright_green]🟢 RUNNING[/bold bright_green]" if t.get('running') else "[bold bright_red]🔴 STOPPED[/bold bright_red]"
        rows.append((
            str(i),
            t['target_name'][:18],
            (t['header'] or '(none)')[:16],
            mode,
            status,
            f"{t['sent']}/{t['failed']}"
        ))

    await ui.safe_print(make_table("LIVE SENDING TASKS (RUNNING IN BACKGROUND)",
                                   [("#", "dim"), ("TARGET", "bright_cyan"),
                                    ("HEADER", "bright_yellow"), ("MODE", "bright_cyan"),
                                    ("STATUS", "bright_white"), ("SENT/FAIL", "bright_green")], rows))
    await ui.safe_print(sline())
    sel = await ui.async_input("[bold bright_green]➤ TASK # (STOP/RESUME) OR 'q' BACK: [/bold bright_green]")
    await ui.safe_print(sline())

    if sel.lower() == 'q' or not sel.isdigit():
        return
    idx = int(sel)
    if 1 <= idx <= len(TASKS):
        t = TASKS[idx - 1]
        if t.get('running'):
            t['running'] = False
            bt = t.get('bg_task')
            if bt and not bt.done():
                bt.cancel()
            await ui.safe_print(f"[bold bright_yellow]⏹ TASK #{idx} STOPPED.[/bold bright_yellow]")
            flash_success(f"TASK #{idx} STOPPED")
        else:
            t['running'] = True
            t['bg_task'] = asyncio.create_task(background_sending_loop(client, t))
            await ui.safe_print(f"[bold bright_green]▶ TASK #{idx} RESUMED IN BACKGROUND.[/bold bright_green]")
            flash_success(f"TASK #{idx} RESUMED")
    else:
        await ui.safe_print("[bold bright_red]❌ INVALID TASK #.[/bold bright_red]")
    await ui.safe_print(sline())

# ============================================================
# 12. MAIN MENU
# ============================================================
async def main_menu(client, live_groups, phone_number, already_paired):
    while True:
        await ui.safe_print(dline())
        await ui.safe_print(make_menu_panel(
            "[bold bright_cyan]1.[/bold bright_cyan] SEND TO TARGET NUMBER (AUTO-BACKGROUND)\n"
            "[bold bright_cyan]2.[/bold bright_cyan] SELECT GROUP (AUTO-BACKGROUND)\n"
            "[bold bright_cyan]3.[/bold bright_cyan] RECONNECT\n"
            "[bold bright_cyan]4.[/bold bright_cyan] LIVE TASKS DASHBOARD (STOP/RESUME)\n"
            "[bold bright_red]0.[/bold bright_red] EXIT",
            border_style="bright_magenta", title="MAIN MENU • SPORTS EDITION"))
        await ui.safe_print(sline())
        choice = await ui.async_input("[bold bright_green]➤ SELECT OPTION: [/bold bright_green]")
        await ui.safe_print(sline())

        if choice == "1":
            target = await ask_target_number()
            header = await ask_header_name()
            payload = await load_message_payload()
            last = await ask_last_name()
            speed = await ask_speed()

            jid = f"{target}@s.whatsapp.net"
            task = {
                'jid': jid, 'target_name': target, 'header': header, 'last': last,
                'speed': speed, 'lines': payload['lines'], 'body': payload['body'],
                'media_path': payload['path'], 'media_type': payload['type'], 'mime': payload['mime']
            }
            started = start_task_in_background(client, task)
            # ✅ Instant return to Main Menu (<1s), sending continues in background!
            flash_success(f"TASK #{started['id']} RUNNING IN BACKGROUND")

        elif choice == "2":
            await ui.safe_print("⏳ FETCHING ALL WHATSAPP GROUPS...")
            neon_spinner("LOADING GROUPS", 1.0)
            groups = await fetch_groups_smart(client, live_groups)
            if not groups:
                await ui.safe_print("[bold red]❌ NO GROUPS FOUND.[/bold red]")
                await ui.safe_print(sline())
                continue
            rows = [(str(i), g["name"][:24], g["id"][:28]) for i, g in enumerate(groups, 1)]
            await ui.safe_print(make_table("YOUR WHATSAPP GROUPS",
                                           [("#", "dim"), ("GROUP NAME", "bright_cyan"), ("GROUP UID", "bright_green")], rows))
            await ui.safe_print(sline())

            selected = None
            while not selected:
                sel = await ui.async_input("[bold bright_green]➤ SELECT GROUP # OR UID: [/bold bright_green]")
                await ui.safe_print(sline())
                if sel.isdigit():
                    idx = int(sel)
                    if 1 <= idx <= len(groups):
                        selected = groups[idx - 1]
                        break
                for g in groups:
                    if sel == g["id"] or sel in g["id"]:
                        selected = g
                        break
                if not selected:
                    await ui.safe_print("[bold bright_red]❌ INVALID SELECTION.[/bold bright_red]")
                    await ui.safe_print(sline())

            await ui.safe_print(f"[bold bright_green]✅ GROUP: {selected['name']}[/bold bright_green]")
            await ui.safe_print(sline())
            header = await ask_header_name()
            payload = await load_message_payload()
            last = await ask_last_name()
            speed = await ask_speed()

            task = {
                'jid': selected["id"], 'target_name': selected["name"], 'header': header,
                'last': last, 'speed': speed, 'lines': payload['lines'], 'body': payload['body'],
                'media_path': payload['path'], 'media_type': payload['type'], 'mime': payload['mime']
            }
            started = start_task_in_background(client, task)
            flash_success(f"TASK #{started['id']} RUNNING IN BACKGROUND")

        elif choice == "3":
            await ui.safe_print("[bold bright_yellow]🔄 RECONNECTING...[/bold bright_yellow]")
            neon_spinner("RECONNECTING", 1.2)
            try:
                if hasattr(client, "end"):
                    try:
                        await client.end()
                    except Exception:
                        pass
                new_client, new_live = await connect_whatsapp(phone_number if not already_paired else None)
                if new_client:
                    client, live_groups = new_client, new_live
                    await ui.safe_print("[bold bright_green]✅ RECONNECTED![/bold bright_green]")
                else:
                    await ui.safe_print("[bold bright_red]❌ RECONNECT FAILED.[/bold bright_red]")
            except Exception as e:
                await ui.safe_print(f"[bold bright_red]❌ RECONNECT ERROR: {e}[/bold bright_red]")
            await ui.safe_print(sline())

        elif choice == "4":
            await option_4_tasks(client, live_groups)

        elif choice == "0":
            await ui.safe_print("[bold bright_yellow]👋 EXITING... GOODBYE NADEEM![/bold bright_yellow]")
            await ui.safe_print(dline())
            break

        else:
            await ui.safe_print("[bold bright_red]❌ INVALID OPTION. CHOOSE 0-4.[/bold bright_red]")
            await ui.safe_print(sline())

# ============================================================
# 13. MAIN
# ============================================================
async def main():
    clear_screen()
    show_banner(fast=False)
    loading_bar("INITIALIZING NADEEM SYSTEM", 0.7)
    loading_bar("PREPARING WHATSAPP CONNECTION", 0.7)

    auth_dir = "./nadeem_auth"
    creds_path = os.path.join(auth_dir, "creds.json")
    already_paired = os.path.isfile(creds_path)

    phone = None
    if not already_paired:
        phone = await get_phone()
    else:
        console.print("[bold bright_green]✅ SAVED SESSION FOUND! CONNECTING...[/bold bright_green]")
        console.print(sline())

    client, live_groups = await connect_whatsapp(phone)
    if not client:
        console.print("[bold bright_red]❌ COULD NOT CONNECT.[/bold bright_red]")
        return

    # ✅ CLEAR ALL PAIRING / CONNECTION LOGS ABOVE MAIN MENU,
    #    BUT KEEP NADEEM BANNER CLEARLY VISIBLE AT TOP!
    await asyncio.sleep(0.35)
    clear_screen()
    show_banner(fast=True)
    matrix_rain_short(0.35)
    cyber_wave_anim("SYSTEM READY — BACKGROUND ENGINE ONLINE", 0.45)
    sys.stdout.write("\n")
    sys.stdout.flush()

    try:
        await main_menu(client, live_groups, phone, already_paired)
    except KeyboardInterrupt:
        await ui.safe_print("\n[bold bright_red]⏹ STOPPED BY USER.[/bold bright_red]")
    except Exception as e:
        await ui.safe_print(f"[bold bright_red]❌ ERROR: {e}[/bold bright_red]")
    finally:
        # Cancel all background tasks on exit/Ctrl+C
        for t in TASKS:
            t['running'] = False
            bt = t.get('bg_task')
            if bt and not bt.done():
                bt.cancel()

if __name__ == "__main__":
    asyncio.run(main())
