#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER TOOL — STYLISH ULTIMATE v2
✅ ALL TXT FILES VISIBLE (PAGINATION + SMART SORT)
✅ FULL ANIMATIONS (MATRIX, TYPEWRITER, PULSE, WAVE)
✅ STYLISH UI + AUTO BOXES + ANDROID PICKER + RECONNECT
"""

import subprocess, sys, os, time, asyncio, mimetypes, shutil, glob, random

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
# 2. IMPORTS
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
    TERM_W = shutil.get_terminal_size((60, 24)).columns
except Exception:
    TERM_W = 60

BOX_WIDTH = max(42, min(TERM_W - 2, 66))
console = Console(width=TERM_W)

LINE = "─" * BOX_WIDTH
DLINE = "═" * BOX_WIDTH
SLINE = "┄" * BOX_WIDTH

# ============================================================
# 3. STYLISH ANIMATION ENGINE
# ============================================================
def sline():
    console.print(f"[dim cyan]{LINE}[/dim cyan]")

def dline():
    console.print(f"[bold magenta]{DLINE}[/bold magenta]")

def slinesmall():
    console.print(f"[dim cyan]{SLINE}[/dim cyan]")

def make_panel(content, border_style="cyan", title=None):
    return Panel(content, border_style=border_style, width=BOX_WIDTH,
                 padding=(1, 2), expand=False, title=title)

def typewriter(text, delay=0.012, color="cyan", newline=True):
    """TYPEWRITER EFFECT."""
    for ch in text:
        sys.stdout.write(f"\033[96m{ch}\033[0m" if color == "cyan" else ch)
        sys.stdout.flush()
        time.sleep(delay)
    if newline:
        print()

def pulse_glow(text, dur=1.2, prefix="  "):
    """PULSING NEON EFFECT."""
    colors = [Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN, Fore.BLUE, Fore.MAGENTA]
    end = time.time() + dur
    i = 0
    while time.time() < end:
        c = colors[i % len(colors)]
        sys.stdout.write(f"\r{prefix}{c}{Style.BRIGHT}{text}{Style.RESET_ALL}")
        sys.stdout.flush()
        i += 1
        time.sleep(0.07)
    sys.stdout.write("\r" + " " * (len(text) + 20) + "\r")
    sys.stdout.flush()

def matrix_rain(dur=1.8, height=6):
    """MATRIX-STYLE RAIN ANIMATION."""
    chars = "01アイウエオカキクケコサシスセソタチツテトナニヌネノ"
    width = min(TERM_W, 62)
    end = time.time() + dur
    while time.time() < end:
        for _ in range(height):
            line = "".join(random.choice(chars) if random.random() < 0.35 else " "
                           for _ in range(width))
            sys.stdout.write(f"{Fore.GREEN}{line}{Style.RESET_ALL}\n")
        sys.stdout.flush()
        time.sleep(0.09)
        sys.stdout.write(f"\033[{height}A")
        sys.stdout.flush()
    # clear
    for _ in range(height):
        sys.stdout.write(" " * width + "\n")
    sys.stdout.write(f"\033[{height}A")
    sys.stdout.flush()

def wave_bar(msg, dur=1.2):
    """WAVE LOADING BAR."""
    msg = msg.upper()
    frames = ["▁▂▃▄▅▆▇█▇▆▅▄▃▂▁", "▂▃▄▅▆▇█▇▆▅▄▃▂▁▂", "▃▄▅▆▇█▇▆▅▄▃▂▁▂▃",
              "▄▅▆▇█▇▆▅▄▃▂▁▂▃▄", "▅▆▇█▇▆▅▄▃▂▁▂▃▄▅", "▆▇█▇▆▅▄▃▂▁▂▃▄▅▆",
              "▇█▇▆▅▄▃▂▁▂▃▄▅▆▇", "█▇▆▅▄▃▂▁▂▃▄▅▆▇█"]
    end = time.time() + dur
    i = 0
    while time.time() < end:
        sys.stdout.write(f"\r  {Fore.CYAN}{Style.BRIGHT}{frames[i%8]}  {msg}  {Style.RESET_ALL}")
        sys.stdout.flush()
        i += 1
        time.sleep(0.06)
    sys.stdout.write("\r" + " " * (len(msg) + 25) + "\r")
    sys.stdout.flush()
    console.print(f"  [green]✓[/green] [bold green]{msg}[/bold green] [dim]DONE[/dim]")

def neon_spinner(msg, dur=1.5):
    """NEON SPINNER."""
    msg = msg.upper()
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end = time.time() + dur
    i = 0
    while time.time() < end:
        sys.stdout.write(f"\r  {Fore.CYAN}{Style.BRIGHT}{frames[i % len(frames)]}{Style.RESET_ALL} {msg}")
        sys.stdout.flush()
        i += 1
        time.sleep(0.08)
    sys.stdout.write("\r" + " " * (len(msg) + 12) + "\r")
    sys.stdout.flush()
    console.print(f"  [green]✓[/green] [bold green]{msg}[/bold green]")

def loading_bar(msg, dur=1.2):
    msg = msg.upper()
    with Progress(SpinnerColumn("aesthetic"),
                  TextColumn("[progress.description]{task.description}"),
                  BarColumn(bar_width=25, complete_style="green", finished_style="bold green"),
                  TimeElapsedColumn(), transient=True, console=console) as prog:
        prog.add_task(f"[cyan]{msg}", total=None)
        time.sleep(dur)
    console.print(f"  [bold green]✅ {msg} COMPLETE[/bold green]")
    sline()

def sparkle(msg, dur=1.0):
    """SPARKLE EFFECT FOR IMPORTANT TEXT."""
    sparkles = ["✨", "⭐", "💫", "🌟", "✦", "✧"]
    end = time.time() + dur
    i = 0
    while time.time() < end:
        s = sparkles[i % len(sparkles)]
        sys.stdout.write(f"\r  {Fore.YELLOW}{s}  {Fore.MAGENTA}{Style.BRIGHT}{msg}  {s}{Style.RESET_ALL}")
        sys.stdout.flush()
        i += 1
        time.sleep(0.12)
    sys.stdout.write("\r" + " " * (len(msg) + 20) + "\r")
    sys.stdout.flush()
    console.print(f"  [bold yellow]✨ {msg} ✨[/bold yellow]")

# ============================================================
# 4. NADEEM RAINBOW LOGO
# ============================================================
NADEEM_LOGO = [
    r" _   _    ____    ____   ______  ______  __  __  ",
    r"| \ | |  / __ \  |  _ \ |  ____||  ____||  \/  | ",
    r"|  \| | | |  | | | | | || |__   | |__   | \  / | ",
    r"| . ` | | |  | | | | | ||  __|  |  __|  | |\/| | ",
    r"| |\  | | |__| | | |_| || |____ | |____ | |  | | ",
    r"|_| \_|  \____/  |____/ |______||______||_|  |_| ",
]
RAINBOW = [Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN, Fore.BLUE, Fore.MAGENTA]

def show_logo():
    os.system("clear")
    print()
    # Matrix intro
    matrix_rain(dur=0.8, height=5)
    print()
    # Logo with rainbow
    for line, color in zip(NADEEM_LOGO, RAINBOW):
        for ch in line:
            sys.stdout.write(color + Style.BRIGHT + ch + Style.RESET_ALL)
            sys.stdout.flush()
            time.sleep(0.0004)
        print()
    print()
    console.print(Align.center(Text("⚡ WHATSAPP PAIRING TOOL ⚡", style="bold magenta")))
    console.print(Align.center(Text("POWERED BY NADEEM • v2 STYLISH", style="dim italic cyan")))
    dline()
    print()
    time.sleep(0.2)

# ============================================================
# 5. INPUT HELPERS
# ============================================================
def get_phone():
    console.print(make_panel(
        "[bold yellow]📱 ENTER YOUR WHATSAPP NUMBER[/bold yellow]\n\n"
        "[dim]FORMAT:  COUNTRY CODE + NUMBER[/dim]\n"
        "[dim]EXAMPLE: 919876543210[/dim]",
        border_style="yellow", title="[bold]PAIRING[/bold]"
    ))
    while True:
        num = console.input("[bold green]➤ NUMBER: [/bold green]").strip()
        if num.isdigit() and len(num) >= 10:
            sline()
            return num
        console.print("[red]  ❌ INVALID NUMBER. DIGITS ONLY (10+).[/red]")
        sline()

def ask_header_name():
    console.print(make_panel("[bold yellow]📝 ENTER HEADER NAME[/bold yellow]\n[dim]SHOWN AT TOP OF MESSAGE[/dim]", border_style="yellow"))
    v = console.input("[bold yellow]➤ HEADER: [/bold yellow]").strip()
    sline()
    return v

def ask_last_name():
    console.print(make_panel("[bold yellow]📝 ENTER LAST NAME / FOOTER[/bold yellow]\n[dim]SHOWN AT BOTTOM OF MESSAGE[/dim]", border_style="yellow"))
    v = console.input("[bold yellow]➤ FOOTER: [/bold yellow]").strip()
    sline()
    return v

def ask_speed():
    while True:
        v = console.input("[bold yellow]➤ SPEED (SECONDS BETWEEN MSGS): [/bold yellow]").strip()
        try:
            s = float(v)
            if s >= 0:
                sline()
                return s
        except ValueError:
            pass
        console.print("[red]  ❌ INVALID. ENTER NUMBER >= 0.[/red]")
        sline()

def ask_target_number():
    while True:
        num = console.input("[bold green]➤ ENTER TARGET NUMBER: [/bold green]").strip()
        num = ''.join(c for c in num if c.isdigit())
        if len(num) >= 10:
            sline()
            return num
        console.print("[red]  ❌ INVALID. DIGITS ONLY (10+).[/red]")
        sline()

# ============================================================
# 6. SMART FILE TYPE DETECTION
# ============================================================
TEXT_EXTS = {".txt", ".text", ".csv", ".log", ".md", ".json", ".xml", ".yaml", ".yml", ".ini", ".cfg"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}
VIDEO_EXTS = {".mp4", ".mkv", ".mov", ".avi", ".3gp", ".webm"}
AUDIO_EXTS = {".mp3", ".ogg", ".opus", ".wav", ".m4a", ".aac", ".flac"}
DOC_EXTS = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".zip", ".rar"}

def file_sort_priority(name):
    """Sort priority: TXT files FIRST, then images, video, audio, docs, others."""
    ext = os.path.splitext(name)[1].lower()
    if ext in TEXT_EXTS:
        return (0, name.lower())
    if ext in IMAGE_EXTS:
        return (1, name.lower())
    if ext in VIDEO_EXTS:
        return (2, name.lower())
    if ext in AUDIO_EXTS:
        return (3, name.lower())
    if ext in DOC_EXTS:
        return (4, name.lower())
    return (5, name.lower())

def detect_file_type(path):
    """Detect text / image / video / audio / document from magic bytes & extension."""
    ext = os.path.splitext(path)[1].lower()
    try:
        with open(path, "rb") as f:
            head = f.read(32)
    except Exception:
        head = b""

    # Magic bytes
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

    # Extension-based (txt files go here)
    if ext in TEXT_EXTS:
        return "text", ext
    if ext in IMAGE_EXTS:
        return "image", ext
    if ext in VIDEO_EXTS:
        return "video", ext
    if ext in AUDIO_EXTS:
        return "audio", ext
    if ext in DOC_EXTS:
        return "document", ext

    # Try UTF-8 text check
    try:
        with open(path, "r", encoding="utf-8") as f:
            sample = f.read(4096)
        if sample and sum(1 for c in sample if c.isprintable() or c in "\n\r\t") / len(sample) > 0.85:
            return "text", ".txt"
    except Exception:
        pass

    return "document", ext or ".bin"

# ============================================================
# 7. SMART FILE BROWSER — PAGINATION + SORT + SEARCH
# ============================================================
PAGE_SIZE = 16

def _get_start_dir(start_dir=None):
    candidates = [
        start_dir,
        os.path.expanduser("~/storage/downloads"),
        "/sdcard/Download",
        "/sdcard/WhatsApp/Media/WhatsApp Documents",
        "/sdcard/WhatsApp/Media/WhatsApp Images",
        "/sdcard/Pictures",
        "/sdcard/Movies",
        "/sdcard",
        os.path.expanduser("~"),
    ]
    for c in candidates:
        if c and os.path.isdir(c):
            return c
    return os.getcwd()

def browse_files_in_termux(start_dir=None):
    """FULL file browser with pagination, smart sort (TXT first), search, and filter."""
    cur = _get_start_dir(start_dir)
    page = 0
    search_term = ""
    filter_mode = "all"  # all | txt | media

    while True:
        sline()
        try:
            entries = sorted(os.listdir(cur))
        except Exception:
            entries = []

        dirs = [e for e in entries if os.path.isdir(os.path.join(cur, e)) and not e.startswith(".")]
        all_files = [e for e in entries if os.path.isfile(os.path.join(cur, e)) and not e.startswith(".")]

        # Apply filter
        if filter_mode == "txt":
            files = [f for f in all_files if os.path.splitext(f)[1].lower() in TEXT_EXTS]
        elif filter_mode == "media":
            files = [f for f in all_files
                     if os.path.splitext(f)[1].lower() in (IMAGE_EXTS | VIDEO_EXTS | AUDIO_EXTS)]
        else:
            files = all_files

        # Apply search
        if search_term:
            st = search_term.lower()
            dirs = [d for d in dirs if st in d.lower()]
            files = [f for f in files if st in f.lower()]

        # SORT: TXT files first, then by type, then alphabetically
        files.sort(key=file_sort_priority)

        # Build display items (folders + files)
        items = []
        for d in dirs:
            items.append(("dir", os.path.join(cur, d), d, "📁 FOLDER"))
        for f in files:
            full = os.path.join(cur, f)
            try:
                sz = os.path.getsize(full)
            except Exception:
                sz = 0
            ext = os.path.splitext(f)[1].lower()
            if ext in TEXT_EXTS:
                icon = "📄"
                typ = f"TXT • {sz}B"
            elif ext in IMAGE_EXTS:
                icon = "🖼️"
                typ = f"IMG • {sz//1024}KB"
            elif ext in VIDEO_EXTS:
                icon = "🎬"
                typ = f"VID • {sz//1024}KB"
            elif ext in AUDIO_EXTS:
                icon = "🎵"
                typ = f"AUD • {sz//1024}KB"
            elif ext in DOC_EXTS:
                icon = "📎"
                typ = f"DOC • {sz//1024}KB"
            else:
                icon = "❓"
                typ = f"BIN • {sz//1024}KB"
            items.append(("file", full, f"{icon} {f}", typ))

        total = len(items)
        total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
        if page >= total_pages:
            page = total_pages - 1

        # Show header
        cname = cur if len(cur) < 50 else "..." + cur[-47:]
        console.print(make_panel(
            f"[bold cyan]📂 BROWSER[/bold cyan]\n"
            f"[dim]{cname}[/dim]\n\n"
            f"[bold yellow]📊 TOTAL:[/bold yellow] [white]{len(files)} FILES[/white] • "
            f"[bold yellow]📁 DIRS:[/bold yellow] [white]{len(dirs)}[/white] • "
            f"[bold yellow]📄 PAGE:[/bold yellow] [white]{page+1}/{total_pages}[/white]\n"
            f"[bold yellow]🔍 FILTER:[/bold yellow] [white]{filter_mode.upper()}[/white]"
            + (f" • [bold yellow]SEARCH:[/bold yellow] [white]{search_term}[/white]" if search_term else ""),
            border_style="blue"
        ))

        # Build page rows
        start_i = page * PAGE_SIZE
        end_i = min(start_i + PAGE_SIZE, total)
        rows = []
        for idx in range(start_i, end_i):
            kind, full, name, typ = items[idx]
            # Display number relative to page
            local_n = idx - start_i + 1
            rows.append((str(local_n), name[:34], typ))

        if not rows:
            console.print(make_panel(
                "[bold yellow]⚠  NO FILES IN THIS FOLDER MATCHING FILTER/SEARCH[/bold yellow]\n\n"
                "[dim]TRY: [C] CLEAR FILTER • [S] SEARCH • [T] TXT ONLY[/dim]",
                border_style="yellow"
            ))
        else:
            table = Table(show_header=True, header_style="bold magenta",
                          width=BOX_WIDTH, expand=False, title=f"[bold]PAGE {page+1}/{total_pages}[/bold]")
            table.add_column("#", style="dim", width=3, justify="right")
            table.add_column("NAME", style="cyan", overflow="fold")
            table.add_column("TYPE/SIZE", style="green", width=16)
            for r in rows:
                table.add_row(*r)
            console.print(table)

        # Show footer help
        console.print(
            f"[dim]  COMMANDS:  [bold #]NUMBER[/bold #] SELECT • "
            f"[bold]N[/bold] NEXT • [bold]P[/bold] PREV • "
            f"[bold]U[/bold] UP • [bold]S[/bold] SEARCH • [bold]C[/bold] CLEAR • "
            f"[bold]T[/bold] TXT ONLY • [bold]M[/bold] MEDIA ONLY • "
            f"[bold]A[/bold] ALL • [bold]Q[/bold] CANCEL[/dim]"
        )
        sline()

        sel = console.input("[bold green]➤ CHOICE: [/bold green]").strip().lower()

        if sel == "q":
            return None
        elif sel == "n" or sel == "":
            if page < total_pages - 1:
                page += 1
        elif sel == "p":
            if page > 0:
                page -= 1
        elif sel == "u":
            parent = os.path.dirname(cur)
            if parent and parent != cur:
                cur = parent
                page = 0
                search_term = ""
        elif sel == "s":
            console.print("[bold yellow]➤ ENTER SEARCH TERM: [/bold yellow]", end="")
            term = console.input().strip()
            search_term = term
            page = 0
        elif sel == "c":
            search_term = ""
            filter_mode = "all"
            page = 0
        elif sel == "t":
            filter_mode = "txt"
            page = 0
        elif sel == "m":
            filter_mode = "media"
            page = 0
        elif sel == "a":
            filter_mode = "all"
            page = 0
        elif sel.isdigit():
            local_idx = int(sel) - 1
            global_idx = start_i + local_idx
            if 0 <= global_idx < total:
                kind, full, name, typ = items[global_idx]
                if kind == "dir":
                    cur = full
                    page = 0
                    search_term = ""
                else:
                    return full
            else:
                console.print("[red]  ❌ INVALID #[/red]")
                sline()
        else:
            # Treat as path
            if os.path.isdir(sel):
                cur = os.path.abspath(os.path.expanduser(sel))
                page = 0
                search_term = ""
            elif os.path.isfile(sel):
                return os.path.expanduser(sel)
            else:
                console.print("[red]  ❌ UNKNOWN COMMAND.[/red]")
                sline()

# ============================================================
# 8. FILE PICKER (ANDROID + TERMUX BROWSER + MANUAL)
# ============================================================
def pick_file_termux(desc="SELECT MESSAGE FILE (.TXT) OR MEDIA"):
    console.print(make_panel(
        f"[bold yellow]📂 {desc.upper()}[/bold yellow]\n\n"
        "[dim]TXT FILES ARE PRIORITIZED AT TOP OF LIST[/dim]",
        border_style="yellow"
    ))
    sline()

    # 1. Try termux-storage-get (Android native picker)
    if os.path.exists("/data/data/com.termux") and shutil.which("termux-storage-get"):
        temp_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}.bin")
        try:
            console.print("[dim]📱 OPENING ANDROID FILE PICKER...[/dim]")
            wave_bar("OPENING PICKER", 0.6)
            proc = subprocess.run(["termux-storage-get", temp_path], timeout=180)
            if proc.returncode == 0 and os.path.isfile(temp_path) and os.path.getsize(temp_path) > 0:
                ftype, ext = detect_file_type(temp_path)
                new_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}{ext}")
                try:
                    os.rename(temp_path, new_path)
                except Exception:
                    new_path = temp_path
                sparkle(f"FILE SELECTED ({ftype.upper()})", 0.5)
                console.print(f"[green]  ✅ {os.path.basename(new_path)}[/green]")
                sline()
                return new_path
            else:
                console.print("[yellow]⚠ NO FILE SELECTED IN ANDROID PICKER.[/yellow]")
        except Exception as e:
            console.print(f"[yellow]⚠ ANDROID PICKER ERROR: {e}[/yellow]")

    # 2. In-Termux browser
    console.print("[yellow]💡 OPENING IN-TERMUX FILE BROWSER...[/yellow]")
    neon_spinner("LOADING BROWSER", 0.7)
    chosen = browse_files_in_termux()
    if chosen and os.path.isfile(chosen):
        ftype, _ = detect_file_type(chosen)
        sparkle(f"FILE SELECTED ({ftype.upper()})", 0.5)
        console.print(f"[green]  ✅ {os.path.basename(chosen)}[/green]")
        sline()
        return chosen

    # 3. Manual path fallback
    while True:
        path = console.input("[bold yellow]➤ ENTER FULL FILE PATH: [/bold yellow]").strip()
        path = os.path.expanduser(path)
        if os.path.isfile(path):
            sline()
            return path
        console.print("[red]  ❌ FILE NOT FOUND. TRY AGAIN.[/red]")
        sline()

def load_message_payload():
    path = pick_file_termux("SELECT MESSAGE FILE (.TXT) OR MEDIA")
    ftype, ext = detect_file_type(path)

    if ftype == "text":
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                body = f.read().strip()
            sparkle("TEXT MESSAGE LOADED", 0.5)
            console.print(f"[green]  ✅ {len(body)} CHARACTERS[/green]")
            sline()
            return body, None, None, None
        except Exception as e:
            console.print(f"[red]  ❌ COULD NOT READ TEXT FILE: {e}[/red]")
            sline()
            return "", None, None, None

    mime = mimetypes.guess_type(path)[0]
    if not mime:
        if ftype == "image": mime = "image/jpeg"
        elif ftype == "video": mime = "video/mp4"
        elif ftype == "audio": mime = "audio/mpeg"
        else: mime = "application/octet-stream"

    sparkle(f"MEDIA LOADED ({ftype.upper()})", 0.5)
    console.print(f"[green]  ✅ {os.path.basename(path)}[/green]")
    sline()
    return "", path, ftype, mime

# ============================================================
# 9. GROUP EXTRACTION (MULTI-SOURCE)
# ============================================================
def parse_group_obj(g, fallback_id=None):
    gid = None
    gname = None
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

# ============================================================
# 10. PAIRING & CONNECTION
# ============================================================
async def connect_whatsapp(phone_number=None):
    from pyleys import Devices, SocketConfig, make_wa_client

    console.print(make_panel("[bold cyan]🔗 CONNECTING TO WHATSAPP SERVERS...[/bold cyan]", border_style="blue"))
    wave_bar("CONNECTING TO WHATSAPP", 1.5)

    auth_dir = "./nadeem_auth"
    os.makedirs(auth_dir, exist_ok=True)
    creds_path = os.path.join(auth_dir, "creds.json")
    already_paired = os.path.isfile(creds_path)

    client = await make_wa_client(
        auth_folder=auth_dir,
        config=SocketConfig(
            browser=Devices.mac_os.chrome(),
            country_code="IN"
        )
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

    for ev_name in ["groups.upsert", "groups.update", "groups.replace", "chats.set", "chats.upsert", "messaging-history.set"]:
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
                console.print("[bold yellow]⏳ REQUESTING PAIRING CODE...[/bold yellow]")
                neon_spinner("REQUESTING CODE", 1.0)
                code = await client.request_pairing_code(phone_number)
                if code and str(code).lower() != "none":
                    dline()
                    sparkle("YOUR PAIRING CODE", 0.8)
                    console.print(make_panel(
                        f"[bold green]✅ YOUR PAIRING CODE[/bold green]\n\n"
                        f"[bold white on blue]    {str(code).upper()}    [/bold white on blue]\n\n"
                        f"[dim]ENTER IN WHATSAPP → LINKED DEVICES → LINK WITH PHONE NUMBER[/dim]",
                        border_style="green", title="[bold]PAIRING[/bold]"
                    ))
                    dline()
                    pulse_glow("⚠ KEEP TERMINAL OPEN UNTIL PAIRING COMPLETES!", 2.0)
                    sline()
                else:
                    console.print("[red]  ❌ PAIRING CODE WAS NONE. WAITING FOR RETRY...[/red]")
                    sline()
                    code_sent = False
            except Exception as e:
                console.print(f"[red]  ❌ PAIRING REQUEST FAILED: {e}[/red]")
                sline()
                code_sent = False

    async def on_update(update):
        conn = getattr(update, "connection", None)
        if conn:
            console.print(f"  🔗 CONNECTION: [cyan]{str(conn).upper()}[/cyan]")

        if conn == "open":
            if not already_paired:
                sparkle("PAIRING SUCCESSFUL! SESSION SAVED", 1.0)
            else:
                sparkle("CONNECTED (SESSION LOADED)", 1.0)
            dline()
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
        console.print("[red]  ❌ CONNECTION TIMED OUT.[/red]")
        return None, {}

    console.print("[dim]⏳ SYNCING CHATS & GROUPS...[/dim]")
    wave_bar("SYNCING DATA", 2.0)
    await asyncio.sleep(5)
    return client, live_groups

# ============================================================
# 11. SMART GROUP FETCH
# ============================================================
async def fetch_groups_smart(client, live_groups):
    groups = dict(live_groups)

    for attr in dir(client):
        low = attr.lower()
        if "group" in low and any(k in low for k in ("fetch", "get", "all", "participating", "list")):
            fn = getattr(client, attr, None)
            if callable(fn):
                try:
                    console.print(f"[dim]🔍 TRYING CLIENT.{attr.upper()}()...[/dim]")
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
                    console.print(f"[dim]⚠ {attr.upper()} FAILED: {e}[/dim]")

    stored = extract_groups_from_client(client)
    for g in stored:
        groups[g["id"]] = g

    if groups:
        return list(groups.values())

    console.print("[dim]⏳ WAITING 8 SECONDS FOR STORE SYNC...[/dim]")
    await asyncio.sleep(8)
    stored = extract_groups_from_client(client)
    for g in stored:
        groups[g["id"]] = g

    return list(groups.values())

# ============================================================
# 12. MESSAGE SENDER
# ============================================================
def build_caption(header, body, last):
    parts = []
    if header:
        parts.append(header)
    if body:
        parts.append(body)
    if last:
        parts.append(last)
    return "\n\n".join(parts)

async def send_payload(client, jid, header, body, media_path, media_type, mime, last, speed):
    full_text = build_caption(header, body, last)
    sline()
    console.print(make_panel(f"[bold cyan]📤 SENDING TO[/bold cyan]\n[white]{jid}[/white]", border_style="cyan"))
    wave_bar("SENDING MESSAGE", 1.0)

    try:
        if media_path and media_type:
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

        sparkle("MESSAGE SENT", 0.5)
        console.print(f"[green]  ✅ TO {jid}[/green]")
    except Exception as e:
        console.print(f"[red]  ❌ SEND FAILED: {e}[/red]")

    sline()
    if speed > 0:
        console.print(f"[dim]  ⏳ WAITING {speed}s...[/dim]")
        await asyncio.sleep(speed)

# ============================================================
# 13. MENU + RECONNECT
# ============================================================
async def main_menu(client, live_groups, phone_number, already_paired):
    while True:
        dline()
        console.print(make_panel(
            "[bold cyan]⚡ MAIN MENU ⚡[/bold cyan]\n\n"
            "[bold yellow]1.[/bold yellow] [white]SEND TO TARGET NUMBER[/white]\n"
            "[bold yellow]2.[/bold yellow] [white]SELECT GROUP (SHOW ALL GROUPS)[/white]\n"
            "[bold yellow]3.[/bold yellow] [white]RECONNECT / REFRESH SESSION[/white]\n"
            "[bold yellow]0.[/bold yellow] [white]EXIT[/white]",
            border_style="magenta", title="[bold]NADEEM[/bold]"
        ))
        sline()
        choice = console.input("[bold green]➤ SELECT OPTION: [/bold green]").strip()
        sline()

        if choice == "1":
            target = ask_target_number()
            header = ask_header_name()
            body, media_path, media_type, mime = load_message_payload()
            speed = ask_speed()
            last = ask_last_name()
            jid = f"{target}@s.whatsapp.net"
            await send_payload(client, jid, header, body, media_path, media_type, mime, last, speed)

        elif choice == "2":
            console.print("[bold cyan]⏳ FETCHING ALL WHATSAPP GROUPS...[/bold cyan]")
            wave_bar("LOADING GROUPS", 1.2)
            groups = await fetch_groups_smart(client, live_groups)
            if not groups:
                console.print("[red]  ❌ NO GROUPS FOUND.[/red]")
                console.print("[dim]💡 TIP: WAIT A FEW SECONDS AND TRY AGAIN, OR SEND A MSG IN ANY GROUP.[/dim]")
                sline()
                continue

            rows = []
            for i, g in enumerate(groups, 1):
                rows.append((str(i), g["name"][:28], g["id"][:30]))
            table = Table(title="[bold cyan]YOUR WHATSAPP GROUPS[/bold cyan]",
                          show_header=True, header_style="bold magenta",
                          width=BOX_WIDTH, expand=False)
            table.add_column("#", style="dim", width=4, justify="right")
            table.add_column("GROUP NAME", style="cyan", overflow="fold")
            table.add_column("GROUP UID", style="green", overflow="fold")
            for r in rows:
                table.add_row(*r)
            console.print(table)
            sline()

            selected = None
            while not selected:
                sel = console.input("[bold green]➤ SELECT GROUP # OR UID: [/bold green]").strip()
                sline()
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
                    console.print("[red]  ❌ INVALID SELECTION. TRY AGAIN.[/red]")
                    sline()

            sparkle(f"GROUP SELECTED: {selected['name'][:30]}", 0.6)
            console.print(f"[green]  🆔 UID: {selected['id']}[/green]")
            sline()

            header = ask_header_name()
            body, media_path, media_type, mime = load_message_payload()
            speed = ask_speed()
            last = ask_last_name()
            await send_payload(client, selected["id"], header, body, media_path, media_type, mime, last, speed)

        elif choice == "3":
            console.print("[bold yellow]🔄 RECONNECTING TO WHATSAPP...[/bold yellow]")
            wave_bar("RECONNECTING", 1.5)
            try:
                if hasattr(client, "end"):
                    try:
                        await client.end()
                    except Exception:
                        pass
                new_client, new_live = await connect_whatsapp(phone_number if not already_paired else None)
                if new_client:
                    client = new_client
                    live_groups = new_live
                    sparkle("RECONNECTED SUCCESSFULLY", 1.0)
                else:
                    console.print("[red]  ❌ RECONNECT FAILED.[/red]")
            except Exception as e:
                console.print(f"[red]  ❌ RECONNECT ERROR: {e}[/red]")
            sline()

        elif choice == "0":
            sparkle("GOODBYE NADEEM!", 1.0)
            dline()
            break

        else:
            console.print("[red]  ❌ INVALID OPTION. CHOOSE 0, 1, 2, OR 3.[/red]")
            sline()

# ============================================================
# 14. MAIN
# ============================================================
async def main():
    show_logo()
    loading_bar("INITIALIZING NADEEM SYSTEM", 1.0)
    loading_bar("PREPARING WHATSAPP CONNECTION", 1.0)

    auth_dir = "./nadeem_auth"
    creds_path = os.path.join(auth_dir, "creds.json")
    already_paired = os.path.isfile(creds_path)

    phone = None
    if not already_paired:
        phone = get_phone()
    else:
        sparkle("SAVED SESSION FOUND", 0.8)
        console.print("[green]  ✅ CONNECTING WITHOUT PAIRING CODE...[/green]")
        sline()

    client, live_groups = await connect_whatsapp(phone)
    if not client:
        console.print("[red]  ❌ COULD NOT CONNECT TO WHATSAPP.[/red]")
        return

    sparkle("CONNECTED! OPENING MAIN MENU", 1.0)
    dline()

    try:
        await main_menu(client, live_groups, phone, already_paired)
    except KeyboardInterrupt:
        console.print("\n[red]⏹ STOPPED BY USER.[/red]")
    except Exception as e:
        console.print(f"[red]❌ ERROR: {e}[/red]")

if __name__ == "__main__":
    asyncio.run(main())
