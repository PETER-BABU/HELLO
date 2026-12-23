#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER TOOL — ULTIMATE STYLISH EDITION v2
ALL TXT FILES SHOW | PAGINATED BROWSER | FILTER + SEARCH | MATRIX ANIMATION | GLITCH LOGO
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
    TERM_W = shutil.get_terminal_size((50, 24)).columns
except Exception:
    TERM_W = 50

BOX_WIDTH = max(38, min(TERM_W - 2, 62))
console = Console(width=TERM_W)

LINE = "─" * BOX_WIDTH
DLINE = "═" * BOX_WIDTH

def sline():
    console.print(f"[dim cyan]{LINE}[/dim cyan]")

def dline():
    console.print(f"[bold magenta]{DLINE}[/bold magenta]")

def make_panel(content, border_style="cyan"):
    return Panel(content, border_style=border_style, width=BOX_WIDTH, padding=(1, 1), expand=False)

def make_table(title, columns, rows):
    table = Table(title=title, show_header=True, header_style="bold magenta", width=BOX_WIDTH, expand=False)
    for col_name, style in columns:
        table.add_column(col_name, style=style, overflow="fold")
    for row in rows:
        table.add_row(*row)
    return table

# ============================================================
# 3. LOGO + MATRIX ANIMATION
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

def matrix_rain(duration=1.8):
    """Short matrix rain intro."""
    chars = "01#@$%&*ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    width = min(TERM_W, 70)
    height = 14
    start = time.time()
    os.system("clear")
    speeds = [random.uniform(0.15, 0.45) for _ in range(width)]
    cols_state = [random.randint(0, height) for _ in range(width)]
    try:
        while time.time() - start < duration:
            lines = []
            for row in range(height):
                line = ""
                for col in range(width):
                    if row == cols_state[col]:
                        c = random.choice(chars)
                        line += Fore.LIGHTGREEN_EX + Style.BRIGHT + c + Style.RESET_ALL
                    else:
                        line += " "
                lines.append(line)
            os.system("clear")
            for ln in lines:
                print(ln)
            for col in range(width):
                cols_state[col] += 1
                if cols_state[col] >= height:
                    cols_state[col] = 0
                    speeds[col] = random.uniform(0.15, 0.45)
            time.sleep(0.09)
    except KeyboardInterrupt:
        pass
    os.system("clear")

def typewriter(text, color="cyan", delay=0.01):
    for ch in text:
        sys.stdout.write(color + Style.BRIGHT + ch + Style.RESET_ALL)
        sys.stdout.flush()
        time.sleep(delay)
    print()

def glitch_logo():
    """Print logo with glitch + rainbow."""
    for line, color in zip(NADEEM_LOGO, RAINBOW):
        for ch in line:
            sys.stdout.write(color + Style.BRIGHT + ch + Style.RESET_ALL)
            sys.stdout.flush()
            time.sleep(0.0006)
        print()
    # Glitch overlay
    time.sleep(0.05)
    for _ in range(2):
        os.system("clear")
        for line, color in zip(NADEEM_LOGO, RAINBOW):
            offset = random.choice(["", " ", "  "])
            print(Fore.WHITE + Style.DIM + offset + line)
        time.sleep(0.08)
        os.system("clear")
        for line, color in zip(NADEEM_LOGO, RAINBOW):
            print(color + Style.BRIGHT + line)
        time.sleep(0.08)

def show_logo():
    matrix_rain(1.6)
    os.system("clear")
    print()
    glitch_logo()
    print()
    console.print(Align.center(Text("⚡ WHATSAPP PAIRING TOOL ⚡", style="bold magenta")))
    console.print(Align.center(Text("POWERED BY NADEEM", style="dim italic")))
    dline()
    print()
    time.sleep(0.25)

# ============================================================
# 4. ANIMATIONS
# ============================================================
def loading_bar(msg, dur=1.2):
    msg = msg.upper()
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
                  BarColumn(), TimeElapsedColumn(), transient=True, console=console) as prog:
        prog.add_task(f"[cyan]{msg}", total=None)
        time.sleep(dur)
    console.print(f"✅ {msg} COMPLETE.", style="bold green")
    sline()

def neon_spinner(msg, dur=1.5):
    msg = msg.upper()
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    colors = [Fore.CYAN, Fore.LIGHTCYAN_EX, Fore.BLUE, Fore.MAGENTA, Fore.LIGHTMAGENTA_EX]
    end = time.time() + dur
    i = 0
    while time.time() < end:
        c = colors[i % len(colors)]
        sys.stdout.write(f"\r{c}{frames[i % len(frames)]}{Style.RESET_ALL} {Fore.WHITE}{msg}{Style.RESET_ALL}")
        sys.stdout.flush()
        i += 1
        time.sleep(0.07)
    sys.stdout.write("\r" + " " * (len(msg) + 10) + "\r")
    console.print(f"✅ {msg} DONE.", style="bold green")
    sline()

def bounce_loader(msg, dur=1.2):
    msg = msg.upper()
    bar = ["▁", "▂", "▃", "▄", "▅", "▆", "▇", "█", "▇", "▆", "▅", "▄", "▃", "▂"]
    end = time.time() + dur
    i = 0
    while time.time() < end:
        w = 8
        pattern = ""
        for j in range(w):
            idx = (i + j) % len(bar)
            pattern += bar[idx]
        sys.stdout.write(f"\r{Fore.MAGENTA}▶{Style.RESET_ALL} {Fore.CYAN}{msg}{Style.RESET_ALL} [{Fore.YELLOW}{pattern}{Style.RESET_ALL}] ")
        sys.stdout.flush()
        i += 1
        time.sleep(0.06)
    sys.stdout.write("\r" + " " * (len(msg) + 30) + "\r")
    console.print(f"✅ {msg} DONE.", style="bold green")
    sline()

def pulse_text(text, times=2):
    for _ in range(times):
        for c in [Fore.CYAN, Fore.LIGHTCYAN_EX, Fore.WHITE, Fore.LIGHTCYAN_EX, Fore.CYAN]:
            sys.stdout.write(f"\r{c}{Style.BRIGHT}{text}{Style.RESET_ALL}")
            sys.stdout.flush()
            time.sleep(0.08)
    print()

# ============================================================
# 5. INPUT HELPERS
# ============================================================
def get_phone():
    console.print(make_panel(
        "[bold yellow]📱 ENTER YOUR WHATSAPP NUMBER[/bold yellow]\n"
        "[dim]FORMAT: COUNTRY CODE + NUMBER[/dim]\n"
        "[dim]EXAMPLE: 919876543210[/dim]"
    ))
    while True:
        num = console.input("[bold green]➤ NUMBER: [/bold green]").strip()
        if num.isdigit() and len(num) >= 10:
            return num
        console.print("[red]❌ INVALID NUMBER. DIGITS ONLY (10+).[/red]")
        sline()

def ask_header_name():
    v = console.input("[bold yellow]➤ ENTER HEADER NAME: [/bold yellow]").strip()
    sline()
    return v

def ask_last_name():
    v = console.input("[bold yellow]➤ ENTER LAST NAME / FOOTER: [/bold yellow]").strip()
    sline()
    return v

def ask_speed():
    while True:
        v = console.input("[bold yellow]➤ ENTER SPEED (SECONDS): [/bold yellow]").strip()
        try:
            s = float(v)
            if s >= 0:
                sline()
                return s
        except ValueError:
            pass
        console.print("[red]❌ INVALID SPEED. ENTER NUMBER >= 0.[/red]")
        sline()

def ask_target_number():
    while True:
        num = console.input("[bold green]➤ ENTER TARGET NUMBER: [/bold green]").strip()
        num = ''.join(c for c in num if c.isdigit())
        if len(num) >= 10:
            sline()
            return num
        console.print("[red]❌ INVALID NUMBER. DIGITS ONLY (10+).[/red]")
        sline()

# ============================================================
# 6. FILE DETECTION
# ============================================================
TEXT_EXTS = {".txt", ".text", ".csv", ".log", ".md", ".json", ".xml", ".yaml", ".yml", ".ini", ".cfg"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}
VIDEO_EXTS = {".mp4", ".mkv", ".mov", ".avi", ".3gp", ".webm", ".flv"}
AUDIO_EXTS = {".mp3", ".ogg", ".opus", ".wav", ".m4a", ".aac", ".flac"}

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

    # Extension first for text types (ensure ALL .txt shows as text)
    if ext in TEXT_EXTS:
        return "text", ext
    if ext in IMAGE_EXTS:
        return "image", ext
    if ext in VIDEO_EXTS:
        return "video", ext
    if ext in AUDIO_EXTS:
        return "audio", ext

    # UTF-8 printability check
    try:
        with open(path, "r", encoding="utf-8") as f:
            sample = f.read(4096)
        if sample and sum(1 for c in sample if c.isprintable() or c in "\n\r\t") / len(sample) > 0.85:
            return "text", ".txt"
    except Exception:
        pass

    return "document", ext or ".bin"

# ============================================================
# 7. ENHANCED FILE BROWSER (ALL TXT FILES VISIBLE)
# ============================================================
def get_start_dir():
    candidates = [
        os.path.expanduser("~/storage/downloads"),
        "/sdcard/Download",
        "/sdcard/WhatsApp/Media/WhatsApp Documents",
        "/sdcard/WhatsApp/Media/WhatsApp Images",
        "/sdcard/Documents",
        "/sdcard/Pictures",
        "/sdcard/Movies",
        os.path.expanduser("~"),
    ]
    for c in candidates:
        if c and os.path.isdir(c):
            return c
    return os.getcwd()

def find_all_files_by_exts(base_dirs, exts, max_depth=3, max_results=300):
    """Deep scan for files with given extensions."""
    found = []
    for base in base_dirs:
        if not os.path.isdir(base):
            continue
        for root, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            depth = root.replace(base, "").count(os.sep)
            if depth > max_depth:
                dirs[:] = []
                continue
            for f in files:
                if f.startswith("."):
                    continue
                ext = os.path.splitext(f)[1].lower()
                if ext in exts:
                    found.append(os.path.join(root, f))
                    if len(found) >= max_results:
                        return found
    return found

def list_dir_entries(path):
    """Return dirs and files, sorted, no truncation."""
    try:
        entries = os.listdir(path)
    except Exception:
        return [], []
    dirs = sorted([e for e in entries if os.path.isdir(os.path.join(path, e)) and not e.startswith(".")])
    files = sorted([e for e in entries if os.path.isfile(os.path.join(path, e)) and not e.startswith(".")])
    return dirs, files

def browse_files_in_termux(start_dir=None):
    """
    Enhanced paginated Termux browser:
      - Shows ALL files (paginated, no 40 cutoff)
      - Highlights .txt files
      - Filter (ALL / TXT / IMAGE / VIDEO / AUDIO / DOC)
      - Search .txt globally
    """
    cur = start_dir if (start_dir and os.path.isdir(start_dir)) else get_start_dir()
    page = 0
    per_page = 20
    filter_mode = "all"  # all | text | image | video | audio | doc

    def passes_filter(fname):
        if filter_mode == "all":
            return True
        ext = os.path.splitext(fname)[1].lower()
        if filter_mode == "text":
            return ext in TEXT_EXTS
        if filter_mode == "image":
            return ext in IMAGE_EXTS
        if filter_mode == "video":
            return ext in VIDEO_EXTS
        if filter_mode == "audio":
            return ext in AUDIO_EXTS
        if filter_mode == "doc":
            return ext in {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".zip", ".rar"}
        return True

    while True:
        os.system("clear")
        dline()
        console.print(make_panel(
            f"[bold cyan]📂 CURRENT: {cur}[/bold cyan]\n"
            f"[dim]FILTER: {filter_mode.upper()}  |  PAGE: {page+1}[/dim]",
            border_style="blue"
        ))

        dirs, files = list_dir_entries(cur)
        # Filter files
        filtered = [f for f in files if passes_filter(f)]
        # TXT files bumped to top for visibility
        if filter_mode == "all":
            txt_first = [f for f in filtered if os.path.splitext(f)[1].lower() in TEXT_EXTS]
            others = [f for f in filtered if os.path.splitext(f)[1].lower() not in TEXT_EXTS]
            filtered = txt_first + others

        # Build navigable items (dirs + filtered files)
        items = []
        if cur != "/":
            items.append(("dir", "..", os.path.dirname(cur)))

        for d in dirs:
            items.append(("dir", d, os.path.join(cur, d)))
        for fn in filtered:
            full = os.path.join(cur, fn)
            items.append(("file", fn, full))

        # Paginate
        total = len(items)
        total_pages = max(1, (total + per_page - 1) // per_page)
        if page >= total_pages:
            page = total_pages - 1
        start = page * per_page
        slice_items = items[start:start + per_page]

        rows = []
        for i, (kind, name, full) in enumerate(slice_items):
            idx = start + i
            if kind == "dir":
                rows.append((str(idx), f"📁 {name[:26]}", "FOLDER"))
            else:
                sz = os.path.getsize(full) if os.path.exists(full) else 0
                ext = os.path.splitext(name)[1].lower()
                if ext in TEXT_EXTS:
                    tag = f"[bold green]📄 {name[:26]}[/bold green]"
                    kind_str = "[bold green]TXT[/bold green]"
                elif ext in IMAGE_EXTS:
                    tag = f"[cyan]🖼 {name[:26]}[/cyan]"
                    kind_str = f"{sz//1024} KB"
                elif ext in VIDEO_EXTS:
                    tag = f"[magenta]🎬 {name[:26]}[/magenta]"
                    kind_str = f"{sz//1024} KB"
                elif ext in AUDIO_EXTS:
                    tag = f"[yellow]🎵 {name[:26]}[/yellow]"
                    kind_str = f"{sz//1024} KB"
                else:
                    tag = f"{name[:26]}"
                    kind_str = f"{sz//1024} KB"
                rows.append((str(idx), tag, kind_str))

        if not rows:
            console.print("[yellow]⚠ FOLDER IS EMPTY.[/yellow]")
        else:
            console.print(make_table(
                f"FILE BROWSER — {total} ITEMS",
                [("#", "dim"), ("NAME", "white"), ("TYPE/SIZE", "green")],
                rows
            ))

        sline()
        console.print(
            "[bold yellow]COMMANDS:[/bold yellow] "
            "[white]#SELECT[/white] | [white]N=NEXT[/white] | [white]P=PREV[/white] | "
            "[white]T=TXT ONLY[/white] | [white]A=ALL[/white] | [white]F=FIND TXT[/white] | "
            "[white]S=SEARCH[/white] | [white]PATH[/white] | [white]Q=CANCEL[/white]"
        )
        sline()
        sel = console.input("[bold green]➤ INPUT: [/bold green]").strip()

        if sel.lower() == "q":
            return None
        if sel.lower() == "n":
            if page < total_pages - 1:
                page += 1
        elif sel.lower() == "p":
            if page > 0:
                page -= 1
        elif sel.lower() == "t":
            filter_mode = "text"
            page = 0
        elif sel.lower() == "a":
            filter_mode = "all"
            page = 0
        elif sel.lower() == "f":
            console.print("[bold yellow]🔍 FINDING ALL TXT FILES...[/bold yellow]")
            neon_spinner("SCANNING STORAGE", 1.2)
            roots = [
                os.path.expanduser("~/storage/downloads"),
                "/sdcard/Download",
                "/sdcard/Documents",
                "/sdcard/WhatsApp",
                "/sdcard",
                os.path.expanduser("~"),
            ]
            roots = [r for r in roots if os.path.isdir(r)]
            found = find_all_files_by_exts(roots, TEXT_EXTS, max_depth=3, max_results=200)
            if not found:
                console.print("[red]❌ NO .TXT FILES FOUND ON STORAGE.[/red]")
                sline()
                time.sleep(1)
                continue
            rows = []
            for i, p in enumerate(found, 1):
                sz = os.path.getsize(p)
                rows.append((str(i), f"[bold green]📄 {os.path.basename(p)[:28]}[/bold green]", f"{sz} B | {p[:30]}"))
            # paginate found results too
            fpage = 0
            fper = 20
            while True:
                fstart = fpage * fper
                fslice = rows[fstart:fstart + fper]
                os.system("clear")
                console.print(make_table(
                    f"ALL TXT FILES — {len(found)} FOUND",
                    [("#", "dim"), ("NAME", "green"), ("SIZE | PATH", "cyan")],
                    fslice
                ))
                sline()
                console.print("[bold yellow]NEXT/PREV/N = NAVIGATE | # = SELECT | Q = BACK[/bold yellow]")
                sline()
                fsel = console.input("[bold green]➤ SELECT: [/bold green]").strip()
                if fsel.lower() == "q":
                    break
                if fsel.lower() == "n":
                    if fpage < (len(found) + fper - 1) // fper - 1:
                        fpage += 1
                    continue
                if fsel.lower() == "p":
                    if fpage > 0:
                        fpage -= 1
                    continue
                if fsel.isdigit():
                    idx = int(fsel)
                    if 1 <= idx <= len(found):
                        chosen = found[idx - 1]
                        return chosen
        elif sel.lower() == "s":
            q = console.input("[bold yellow]🔎 SEARCH TERM: [/bold yellow]").strip().lower()
            if q:
                dirs, files = list_dir_entries(cur)
                matches = [f for f in files if q in f.lower()]
                if not matches:
                    console.print(f"[red]❌ NO FILES MATCHING '{q}'.[/red]")
                    sline()
                    time.sleep(1)
                    continue
                rows = []
                for i, fn in enumerate(matches, 1):
                    full = os.path.join(cur, fn)
                    sz = os.path.getsize(full)
                    rows.append((str(i), fn[:30], f"{sz} B"))
                console.print(make_table(f"SEARCH RESULTS — '{q}'", [("#", "dim"), ("NAME", "cyan"), ("SIZE", "green")], rows))
                sline()
                pick = console.input("[bold green]➤ SELECT # (OR 'q'): [/bold green]").strip()
                if pick.isdigit():
                    idx = int(pick)
                    if 1 <= idx <= len(matches):
                        return os.path.join(cur, matches[idx - 1])
        elif sel.isdigit():
            idx = int(sel)
            if 0 <= idx < total:
                kind, name, full = items[idx]
                if kind == "dir":
                    cur = full
                    page = 0
                else:
                    return full
        else:
            # Treat as path
            if os.path.isdir(sel):
                cur = sel
                page = 0
            elif os.path.isfile(sel):
                return sel
            else:
                console.print("[red]❌ INVALID INPUT.[/red]")
                sline()
                time.sleep(1)

def pick_file_termux(desc="SELECT MESSAGE FILE (.TXT) OR MEDIA"):
    console.print(f"[bold yellow]📂 {desc.upper()}[/bold yellow]")
    sline()

    # 1. Try termux-storage-get (Android native picker)
    if os.path.exists("/data/data/com.termux") and shutil.which("termux-storage-get"):
        temp_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}.bin")
        try:
            console.print("[dim]📱 OPENING ANDROID FILE PICKER...[/dim]")
            bounce_loader("WAITING FOR FILE", 0.8)
            proc = subprocess.run(["termux-storage-get", temp_path], timeout=180)
            if proc.returncode == 0 and os.path.isfile(temp_path) and os.path.getsize(temp_path) > 0:
                ftype, ext = detect_file_type(temp_path)
                new_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}{ext}")
                try:
                    os.rename(temp_path, new_path)
                except Exception:
                    new_path = temp_path
                console.print(f"[green]✅ FILE SELECTED ({ftype.upper()}): {os.path.basename(new_path)}[/green]")
                sline()
                return new_path
            else:
                console.print("[yellow]⚠ NO FILE SELECTED IN ANDROID PICKER.[/yellow]")
        except Exception as e:
            console.print(f"[yellow]⚠ ANDROID PICKER ERROR: {e}[/yellow]")

    # 2. In-Termux browser
    console.print("[yellow]💡 OPENING IN-TERMUX FILE BROWSER...[/yellow]")
    time.sleep(0.4)
    chosen = browse_files_in_termux()
    if chosen and os.path.isfile(chosen):
        ftype, _ = detect_file_type(chosen)
        console.print(f"[green]✅ FILE SELECTED ({ftype.upper()}): {os.path.basename(chosen)}[/green]")
        sline()
        return chosen

    # 3. Manual path fallback
    while True:
        path = console.input("[bold yellow]➤ ENTER FULL FILE PATH: [/bold yellow]").strip()
        if os.path.isfile(path):
            sline()
            return path
        console.print("[red]❌ FILE NOT FOUND. TRY AGAIN.[/red]")
        sline()

def load_message_payload():
    path = pick_file_termux("SELECT MESSAGE FILE (.TXT) OR MEDIA")
    ftype, ext = detect_file_type(path)

    if ftype == "text":
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                body = f.read().strip()
            console.print("[green]✅ TEXT MESSAGE LOADED.[/green]")
            console.print(f"[dim]PREVIEW: {body[:120]}{'...' if len(body) > 120 else ''}[/dim]")
            sline()
            return body, None, None, None
        except Exception as e:
            console.print(f"[red]❌ COULD NOT READ TEXT FILE: {e}[/red]")
            sline()
            return "", None, None, None

    mime = mimetypes.guess_type(path)[0]
    if not mime:
        if ftype == "image": mime = "image/jpeg"
        elif ftype == "video": mime = "video/mp4"
        elif ftype == "audio": mime = "audio/mpeg"
        else: mime = "application/octet-stream"

    console.print(f"[green]✅ MEDIA LOADED: {os.path.basename(path)} ({ftype.upper()})[/green]")
    sline()
    return "", path, ftype, mime

# ============================================================
# 8. GROUP EXTRACTION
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
# 9. PAIRING & CONNECTION
# ============================================================
async def connect_whatsapp(phone_number=None):
    from pyleys import Devices, SocketConfig, make_wa_client

    console.print(make_panel("[bold cyan]🔗 CONNECTING TO WHATSAPP SERVERS...[/bold cyan]", border_style="blue"))
    neon_spinner("CONNECTING TO WHATSAPP", 1.8)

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
                bounce_loader("GENERATING CODE", 1.0)
                code = await client.request_pairing_code(phone_number)
                if code and str(code).lower() != "none":
                    dline()
                    console.print(make_panel(
                        f"[bold green]✅ YOUR PAIRING CODE[/bold green]\n\n"
                        f"[bold white on blue]    {str(code).upper()}    [/bold white on blue]\n\n"
                        f"[dim]ENTER CODE IN WHATSAPP -> LINKED DEVICES -> LINK WITH PHONE NUMBER[/dim]",
                        border_style="green"
                    ))
                    dline()
                    pulse_text("⚠ KEEP TERMINAL OPEN UNTIL PAIRING COMPLETES!", 2)
                    sline()
                else:
                    console.print("[red]❌ PAIRING CODE WAS NONE. WAITING FOR RETRY...[/red]")
                    sline()
                    code_sent = False
            except Exception as e:
                console.print(f"[red]❌ PAIRING REQUEST FAILED: {e}[/red]")
                sline()
                code_sent = False

    async def on_update(update):
        conn = getattr(update, "connection", None)
        if conn:
            console.print(f"🔗 CONNECTION STATUS: [cyan]{str(conn).upper()}[/cyan]")

        if conn == "open":
            if not already_paired:
                console.print("[bold green]🎉 PAIRING SUCCESSFUL! SESSION SAVED.[/bold green]")
            else:
                console.print("[bold green]🎉 CONNECTED (SESSION LOADED)![/bold green]")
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
        console.print("[red]❌ CONNECTION TIMED OUT.[/red]")
        return None, {}

    console.print("[dim]⏳ SYNCING CHATS & GROUPS...[/dim]")
    bounce_loader("SYNCING DATA", 1.2)
    await asyncio.sleep(5)
    return client, live_groups

# ============================================================
# 10. SMART GROUP FETCH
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
# 11. MESSAGE SENDER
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
    console.print(f"📤 SENDING TO [cyan]{jid}[/cyan]...")
    bounce_loader("UPLOADING", 0.8)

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

        console.print(f"[green]✅ MESSAGE SENT TO {jid}[/green]")
    except Exception as e:
        console.print(f"[red]❌ SEND FAILED: {e}[/red]")

    sline()
    await asyncio.sleep(speed)

# ============================================================
# 12. MENU + RECONNECT
# ============================================================
async def main_menu(client, live_groups, phone_number, already_paired):
    while True:
        dline()
        console.print(make_panel(
            "[bold cyan]MAIN MENU[/bold cyan]\n\n"
            "[bold white]1.[/bold white] SEND TO TARGET NUMBER\n"
            "[bold white]2.[/bold white] SELECT GROUP (SHOW ALL GROUPS)\n"
            "[bold white]3.[/bold white] RECONNECT / REFRESH SESSION\n"
            "[bold white]0.[/bold white] EXIT",
            border_style="blue"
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
            console.print("⏳ FETCHING ALL WHATSAPP GROUPS...")
            neon_spinner("LOADING GROUPS", 1.2)
            groups = await fetch_groups_smart(client, live_groups)
            if not groups:
                console.print("[red]❌ NO GROUPS FOUND.[/red]")
                console.print("[dim]💡 TIP: WAIT A FEW SECONDS AND TRY AGAIN, OR SEND A MSG IN ANY GROUP.[/dim]")
                sline()
                continue

            rows = []
            for i, g in enumerate(groups, 1):
                rows.append((str(i), g["name"][:24], g["id"][:28]))
            console.print(make_table("YOUR WHATSAPP GROUPS", [("#", "dim"), ("GROUP NAME", "cyan"), ("GROUP UID", "green")], rows))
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
                    console.print("[red]❌ INVALID SELECTION. TRY AGAIN.[/red]")
                    sline()

            console.print(f"[green]✅ GROUP SELECTED: {selected['name']}[/green]")
            console.print(f"[green]🆔 UID: {selected['id']}[/green]")
            sline()

            header = ask_header_name()
            body, media_path, media_type, mime = load_message_payload()
            speed = ask_speed()
            last = ask_last_name()
            await send_payload(client, selected["id"], header, body, media_path, media_type, mime, last, speed)

        elif choice == "3":
            console.print("[bold yellow]🔄 RECONNECTING TO WHATSAPP...[/bold yellow]")
            neon_spinner("RECONNECTING", 1.5)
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
                    console.print("[green]✅ RECONNECTED SUCCESSFULLY![/green]")
                else:
                    console.print("[red]❌ RECONNECT FAILED.[/red]")
            except Exception as e:
                console.print(f"[red]❌ RECONNECT ERROR: {e}[/red]")
            sline()

        elif choice == "0":
            pulse_text("👋 EXITING... GOODBYE NADEEM!", 2)
            dline()
            break

        else:
            console.print("[red]❌ INVALID OPTION. CHOOSE 0, 1, 2, OR 3.[/red]")
            sline()

# ============================================================
# 13. MAIN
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
        console.print("[green]✅ SAVED SESSION FOUND! CONNECTING WITHOUT PAIRING CODE...[/green]")
        sline()

    client, live_groups = await connect_whatsapp(phone)
    if not client:
        console.print("[red]❌ COULD NOT CONNECT TO WHATSAPP.[/red]")
        return

    console.print("[bold green]✅ CONNECTED! OPENING MAIN MENU...[/bold green]")
    dline()

    try:
        await main_menu(client, live_groups, phone, already_paired)
    except KeyboardInterrupt:
        console.print("\n[red]⏹ STOPPED BY USER.[/red]")
    except Exception as e:
        console.print(f"[red]❌ ERROR: {e}[/red]")

if __name__ == "__main__":
    asyncio.run(main())
