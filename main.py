#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER — FINAL ULTIMATE EDITION
UPDATES:
  ✅ STYLISH ANIMATIONS (rainbow loading, flash success, neon pulse)
  ✅ CLEAR SCREEN BEFORE MAIN MENU (all text above removed)
  ✅ FILE LINES CYCLE FOREVER — NEVER STOPS
  ✅ OPTION 1/2: SAVE TASK ONLY → 1 SEC → MAIN MENU (no send display)
  ✅ HEADER + MESSAGE + LAST = ONE LINE (sent + displayed)
  ✅ LIVE SENDING DISPLAY — ONE LINE FORMAT
"""

import subprocess, sys, os, time, asyncio, mimetypes, shutil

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
    TERM_W = shutil.get_terminal_size((54, 24)).columns
except Exception:
    TERM_W = 54

BOX_WIDTH = max(40, min(TERM_W - 2, 66))
MENU_WIDTH = max(40, min(BOX_WIDTH, 48))
console = Console(width=TERM_W)

LINE = "─" * BOX_WIDTH
DLINE = "═" * BOX_WIDTH
DEFAULT_EMOJI_FILE = "/storage/emulated/0/TESTING EMOJI FILE.txt"

# GLOBAL TASK STORAGE
TASKS = []

def sline():
    console.print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")

def dline():
    console.print(f"[bold bright_magenta]{DLINE}[/bold bright_magenta]")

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

def clear_last_lines(n):
    try:
        sys.stdout.write(f"\033[{n}F")
        sys.stdout.write("\033[J")
        sys.stdout.flush()
    except Exception:
        pass

# ============================================================
# 3. LOGO
# ============================================================
NADEEM_LOGO = [
     _        _______      ______   _______      _______  _______ 
( (    /|(  ___  )    (  __  \ (  ____ \    (  ____ \(       )
|  \  ( || (   ) |    | (  \  )| (    \/    | (    \/| () () |
|   \ | || (___) |    | |   ) || (__        | (__    | || || |
| (\ \) ||  ___  |    | |   | ||  __)       |  __)   | |(_)| |
| | \   || (   ) |    | |   ) || (          | (      | |   | |
| )  \  || )   ( |    | (__/  )| (____/\    | (____/\| )   ( |
|/    )_)|/     \|    (______/ (_______/    (_______/|/     \|
                                                              
]
RAINBOW = [Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN,
           Fore.BLUE, Fore.MAGENTA, Fore.LIGHTRED_EX, Fore.LIGHTCYAN_EX]

def show_logo():
    os.system("clear")
    print()
    for line, color in zip(NADEEM_LOGO, RAINBOW):
        for ch in line:
            sys.stdout.write(color + Style.BRIGHT + ch + Style.RESET_ALL)
            sys.stdout.flush()
            time.sleep(0.0006)
        print()
    print()
    console.print(Align.center(Text("⚡ WHATSAPP PAIRING & BULK SENDER ⚡", style="bold bright_magenta")))
    console.print(Align.center(Text("✦ POWERED BY NADEEM • ULTRA EDITION ✦", style="bold bright_cyan")))
    dline()
    print()
    time.sleep(0.25)

# ============================================================
# 4. STYLISH ANIMATIONS
# ============================================================
def loading_bar(msg, dur=1.0):
    msg = msg.upper()
    with Progress(SpinnerColumn(style="bright_magenta"),
                  TextColumn("[bold bright_cyan]{task.description}"),
                  BarColumn(bar_width=None, complete_style="bright_green", finished_style="bright_green"),
                  TimeElapsedColumn(), transient=True, console=console) as prog:
        prog.add_task(msg, total=None)
        time.sleep(dur)
    console.print(f"[bold bright_green]✅ {msg} COMPLETE.[/bold bright_green]")
    sline()

def neon_spinner(msg, dur=1.2):
    msg = msg.upper()
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end = time.time() + dur
    i = 0
    while time.time() < end:
        sys.stdout.write(f"\r{Fore.LIGHTCYAN_EX}{frames[i % len(frames)]}{Style.RESET_ALL} {Fore.LIGHTYELLOW_EX}{msg}{Style.RESET_ALL}")
        sys.stdout.flush()
        i += 1
        time.sleep(0.08)
    sys.stdout.write("\r" + " " * (len(msg) + 12) + "\r")
    console.print(f"[bold bright_green]✅ {msg} DONE.[/bold bright_green]")
    sline()

def rainbow_loading(msg, dur=1.5):
    """Stylish rainbow cycling loader"""
    msg = msg.upper()
    colors = [Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN, Fore.BLUE, Fore.MAGENTA]
    frames = ["◐", "◓", "◑", "◒"]
    end = time.time() + dur
    i = 0
    while time.time() < end:
        c = colors[i % len(colors)]
        f = frames[i % len(frames)]
        sys.stdout.write(f"\r{c}{Style.BRIGHT}{f} {msg} {f}{Style.RESET_ALL}  ")
        sys.stdout.flush()
        i += 1
        time.sleep(0.08)
    sys.stdout.write("\r" + " " * (len(msg) + 14) + "\r")
    console.print(f"[bold bright_green]✅ {msg} DONE.[/bold bright_green]")
    sline()

def flash_success(msg, times=2, delay=0.25):
    """Flash banner animation for success"""
    styles = ["bold bright_white on bright_green", "bold bright_yellow on bright_blue"]
    for i in range(times):
        style = styles[i % len(styles)]
        console.print(Align.center(Text(f"   ✨ {msg} ✨   ", style=style)))
        time.sleep(delay)

def neon_pulse(msg, dur=0.6):
    """Quick neon pulse for confirmations"""
    msg = msg.upper()
    colors = [Fore.CYAN, Fore.LIGHTCYAN_EX, Fore.BLUE, Fore.MAGENTA,
              Fore.LIGHTMAGENTA_EX, Fore.YELLOW, Fore.LIGHTGREEN_EX]
    end = time.time() + dur
    i = 0
    while time.time() < end:
        c = colors[i % len(colors)]
        sys.stdout.write(f"\r{c}{Style.BRIGHT}⚡ {msg} ⚡{Style.RESET_ALL}  ")
        sys.stdout.flush()
        i += 1
        time.sleep(0.08)
    sys.stdout.write("\r" + " " * (len(msg) + 14) + "\r")

def typewriter(msg, color=Fore.LIGHTCYAN_EX, delay=0.02):
    for ch in msg:
        sys.stdout.write(f"{color}{Style.BRIGHT}{ch}{Style.RESET_ALL}")
        sys.stdout.flush()
        time.sleep(delay)
    print()

# ============================================================
# 5. INPUT HELPERS
# ============================================================
def get_phone():
    console.print(make_menu_panel(
        "[bold bright_yellow]📱 ENTER WHATSAPP NUMBER[/bold bright_yellow]\n"
        "[bright_white]FORMAT: COUNTRY CODE + NUMBER[/bright_white]\n"
        "[dim bright_cyan]EXAMPLE: 919876543210[/dim bright_cyan]",
        border_style="bright_yellow", title="PAIRING SETUP"))
    while True:
        num = console.input("[bold bright_green]➤ NUMBER: [/bold bright_green]").strip()
        if num.isdigit() and len(num) >= 10:
            sline(); return num
        console.print("[bold red]❌ INVALID. DIGITS ONLY (10+).[/bold red]"); sline()

def ask_header_name():
    v = console.input("[bold bright_yellow]➤ HEADER NAME: [/bold bright_yellow]").strip()
    sline(); return v

def ask_last_name():
    v = console.input("[bold bright_yellow]➤ LAST NAME / FOOTER: [/bold bright_yellow]").strip()
    sline(); return v

def ask_speed():
    while True:
        v = console.input("[bold bright_yellow]➤ SPEED (SECONDS): [/bold bright_yellow]").strip()
        try:
            s = float(v)
            if s >= 0:
                sline(); return s
        except ValueError:
            pass
        console.print("[bold red]❌ INVALID. ENTER NUMBER >= 0.[/bold red]"); sline()

def ask_target_number():
    while True:
        num = console.input("[bold bright_green]➤ TARGET NUMBER: [/bold bright_green]").strip()
        num = "".join(c for c in num if c.isdigit())
        if len(num) >= 10:
            sline(); return num
        console.print("[bold red]❌ INVALID. DIGITS ONLY (10+).[/bold red]"); sline()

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

def browse_files_in_termux(start_dir=None):
    candidates = [start_dir, "/storage/emulated/0",
                  os.path.expanduser("~/storage/downloads"), "/sdcard/Download",
                  "/sdcard/WhatsApp/Media/WhatsApp Images",
                  "/sdcard/WhatsApp/Media/WhatsApp Documents",
                  "/sdcard/Pictures", "/sdcard/Movies", os.path.expanduser("~")]
    cur = next((c for c in candidates if c and os.path.isdir(c)), os.getcwd())
    while True:
        sline()
        console.print(f"[bold bright_cyan]📂 BROWSER: {cur}[/bold bright_cyan]")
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
            console.print("[bold yellow]⚠ FOLDER EMPTY.[/bold yellow]")
            sline()
            nxt = normalize_android_path(console.input("[bold yellow]➤ PATH (OR 'q'): [/bold yellow]"))
            if nxt.lower() == "q":
                return None
            if os.path.isdir(nxt):
                cur = nxt
            continue
        console.print(make_table("SELECT FILE / MEDIA",
                                 [("#", "dim"), ("NAME", "bright_cyan"), ("TYPE/SIZE", "bright_green")], rows))
        sline()
        sel = console.input("[bold bright_green]➤ SELECT # (OR 'q'): [/bold bright_green]").strip()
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

def pick_file_termux(desc="ENTER MESSAGE FILE"):
    while True:
        console.print(f"[bold bright_yellow]📂 {desc.upper()}[/bold bright_yellow]")
        console.print(f"[dim bright_cyan]DEFAULT: {DEFAULT_EMOJI_FILE}[/dim bright_cyan]")
        raw = console.input("[bold bright_green]➤ FILE (ENTER=DEFAULT, P=PICKER, B=BROWSER): [/bold bright_green]").strip()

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
            path = browse_files_in_termux()
        else:
            norm = normalize_android_path(raw)
            if os.path.isfile(norm):
                path = norm

        if path and os.path.isfile(path):
            if mode == "direct":
                clear_last_lines(3)
            ftype, _ = detect_file_type(path)
            console.print(f"[bold bright_green]✅ FILE:[/bold bright_green] [bright_white]{os.path.basename(path)}[/bright_white] [dim]({ftype.upper()})[/dim]")
            return path

        if mode == "direct":
            clear_last_lines(3)
        console.print("[bold bright_red]❌ FILE NOT FOUND. TRY AGAIN.[/bold bright_red]")

def load_message_payload():
    path = pick_file_termux("ENTER MESSAGE FILE — SPORTS MODE")
    ftype, _ = detect_file_type(path)

    if ftype == "text":
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            lines = [l.strip() for l in content.splitlines() if l.strip()]
            if not lines:
                lines = [content.strip()] if content.strip() else ["(EMPTY FILE)"]
            console.print(f"[dim bright_cyan]📄 {len(lines)} LINES LOADED[/dim bright_cyan]")
            sline()
            return {'lines': lines, 'body': '', 'path': None, 'type': 'text',
                    'mime': None, 'filename': os.path.basename(path)}
        except Exception as e:
            console.print(f"[bold bright_red]❌ CANNOT READ TEXT: {e}[/bold bright_red]")
            return {'lines': [], 'body': '', 'path': None, 'type': None, 'mime': None, 'filename': None}

    mime = mimetypes.guess_type(path)[0]
    if not mime:
        mime = {"image": "image/jpeg", "video": "video/mp4", "audio": "audio/mpeg"}.get(ftype, "application/octet-stream")

    console.print(f"[bold bright_green]✅ MEDIA:[/bold bright_green] [bright_white]{os.path.basename(path)}[/bright_white] [dim]({ftype.upper()})[/dim]")
    sline()
    return {'lines': [], 'body': '', 'path': path, 'type': ftype,
            'mime': mime, 'filename': os.path.basename(path)}

# ============================================================
# 7. GROUP EXTRACTION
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

# ============================================================
# 8. PAIRING & CONNECTION
# ============================================================
async def connect_whatsapp(phone_number=None):
    from pyleys import Devices, SocketConfig, make_wa_client

    console.print(make_menu_panel("[bold bright_cyan]🔗 CONNECTING TO WHATSAPP...[/bold bright_cyan]",
                                  border_style="bright_blue", title="SOCKET LINK"))
    neon_spinner("CONNECTING TO WHATSAPP", 1.6)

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
                sline()
                code = await client.request_pairing_code(phone_number)
                if code and str(code).lower() != "none":
                    dline()
                    console.print(make_panel(
                        f"[bold bright_green]✅ YOUR PAIRING CODE[/bold bright_green]\n\n"
                        f"[bold white on blue]    {str(code).upper()}    [/bold white on blue]\n\n"
                        f"[dim]WHATSAPP → LINKED DEVICES → LINK WITH PHONE NUMBER[/dim]",
                        border_style="bright_green", title="PAIRING CODE"))
                    dline()
                    console.print("[bold bright_magenta]⚠ KEEP TERMINAL OPEN![/bold bright_magenta]")
                    sline()
                else:
                    console.print("[bold red]❌ CODE WAS NONE. RETRYING...[/bold red]")
                    sline()
                    code_sent = False
            except Exception as e:
                console.print(f"[bold red]❌ PAIRING FAILED: {e}[/bold red]")
                sline()
                code_sent = False

    async def on_update(update):
        conn = getattr(update, "connection", None)
        if conn:
            console.print(f"🔗 CONNECTION: [bold bright_cyan]{str(conn).upper()}[/bold bright_cyan]")
        if conn == "open":
            if not already_paired:
                flash_success("PAIRING SUCCESSFUL! SESSION SAVED.", times=2, delay=0.3)
            else:
                flash_success("CONNECTED (SESSION LOADED)!", times=2, delay=0.3)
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
        console.print("[bold red]❌ CONNECTION TIMED OUT.[/bold red]")
        return None, {}

    console.print("[dim]⏳ SYNCING CHATS & GROUPS...[/dim]")
    await asyncio.sleep(5)
    return client, live_groups

# ============================================================
# 9. GROUP FETCH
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
    for g in extract_groups_from_client(client):
        groups[g["id"]] = g
    if groups:
        return list(groups.values())
    console.print("[dim]⏳ WAITING 8s FOR SYNC...[/dim]")
    await asyncio.sleep(8)
    for g in extract_groups_from_client(client):
        groups[g["id"]] = g
    return list(groups.values())

# ============================================================
# 10. CORE SEND
# ============================================================
def build_caption(header, body, last):
    """ONE LINE: header + body + last joined with space"""
    parts = [p for p in (header, body, last) if p]
    return " ".join(parts) if parts else ""

async def send_message_raw(client, jid, full_text, media_path, media_type, mime):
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
# 11. SINGLE-SHOT SEND (kept for reference — not used in menu)
# ============================================================
async def send_payload_once(client, jid, target_name, header, payload, last, speed):
    lines = payload.get('lines', [])
    if lines:
        for i, line in enumerate(lines, 1):
            full_text = build_caption(header, line, last)
            preview = full_text.replace('\n', ' ')[:70]
            console.print(f"[bold bright_yellow]📤 #{i} → {target_name}[/bold bright_yellow] [bright_white]{preview}[/bright_white]")
            success = await send_message_raw(client, jid, full_text, None, None, None)
            if success:
                console.print(f"[bold bright_green]   ✅ #{i} DELIVERED[/bold bright_green]")
            else:
                console.print(f"[bold bright_red]   ❌ #{i} FAILED[/bold bright_red]")
            if speed > 0:
                await asyncio.sleep(speed)
    else:
        full_text = build_caption(header, '', last)
        preview = full_text.replace('\n', ' ')[:70]
        console.print(f"[bold bright_yellow]📤 MEDIA → {target_name}[/bold bright_yellow] [bright_white]{preview}[/bright_white]")
        success = await send_message_raw(client, jid, full_text,
                                         payload.get('path'), payload.get('type'), payload.get('mime'))
        if success:
            console.print(f"[bold bright_green]   ✅ MEDIA DELIVERED[/bold bright_green]")
        else:
            console.print(f"[bold bright_red]   ❌ MEDIA FAILED[/bold bright_red]")

# ============================================================
# 12. LIVE CONTINUOUS SENDING — INFINITE LOOP, CYCLES FILE
# ============================================================
async def sending_task_live(client, task):
    lines = task.get('lines', [])
    total_lines = len(lines)
    line_idx = 0
    count = 0
    failed = 0

    dline()
    console.print(make_menu_panel(
        f"[bold bright_red]⚠ LIVE SENDING ACTIVE[/bold bright_red]\n"
        f"[bright_cyan]TARGET:[/bright_cyan] [bright_white]{task['target_name']}[/bright_white]\n"
        f"[bright_cyan]HEADER:[/bright_cyan] [bright_white]{task['header'] or '(none)'}[/bright_white]\n"
        f"[bright_cyan]LAST:[/bright_cyan] [bright_white]{task['last'] or '(none)'}[/bright_white]\n"
        f"[bright_cyan]SPEED:[/bright_cyan] [bright_white]{task['speed']}s[/bright_white]\n"
        f"[bright_cyan]MODE:[/bright_cyan] [bright_white]{'TEXT (' + str(total_lines) + ' LINES — LOOPS FOREVER)' if total_lines else 'MEDIA (LOOPS FOREVER)'}[/bright_white]\n"
        f"[bold bright_yellow]⏹ CTRL+C TO STOP[/bold bright_yellow]",
        border_style="bright_red", title="LIVE SENDING"))
    dline()

    try:
        while True:
            count += 1

            # Cycle through file lines forever
            if total_lines > 0:
                current_body = lines[line_idx % total_lines]
                line_idx += 1
            else:
                current_body = ''

            full_text = build_caption(task['header'], current_body, task['last'])
            preview = full_text.replace('\n', ' ')[:70]

            # ONE-LINE DISPLAY: sending + full message
            console.print(f"[bold bright_yellow]📤 #{count} → {task['target_name']}[/bold bright_yellow] [bright_white]{preview}[/bright_white]")

            success = await send_message_raw(
                client, task['jid'], full_text,
                task.get('media_path'), task.get('media_type'), task.get('mime'))

            if success:
                console.print(f"[bold bright_green]   ✅ #{count} DELIVERED[/bold bright_green]")
            else:
                failed += 1
                console.print(f"[bold bright_red]   ❌ #{count} FAILED[/bold bright_red]")

            console.print(f"[dim bright_cyan]   📊 SENT: {count - failed} | FAILED: {failed} | TOTAL: {count}[/dim bright_cyan]")
            sline()

            if task['speed'] > 0:
                await asyncio.sleep(task['speed'])

    except (KeyboardInterrupt, asyncio.CancelledError):
        print()
        dline()
        console.print(make_menu_panel(
            f"[bold bright_yellow]⏹ SENDING STOPPED BY USER[/bold bright_yellow]\n"
            f"[bright_cyan]TOTAL SENT:[/bright_cyan] [bold bright_green]{count - failed}[/bold bright_green]\n"
            f"[bright_cyan]TOTAL FAILED:[/bright_cyan] [bold bright_red]{failed}[/bold bright_red]\n"
            f"[bright_cyan]TOTAL ATTEMPTS:[/bright_cyan] [bold bright_white]{count}[/bold bright_white]",
            border_style="bright_yellow", title="SUMMARY"))
        dline()

# ============================================================
# 13. OPTION 4 — TASKS LIST
# ============================================================
async def option_4_tasks(client, live_groups):
    if not TASKS:
        console.print("[bold yellow]⚠ NO TASKS YET. CREATE ONE VIA OPTION 1 OR 2.[/bold yellow]")
        sline()
        return

    rows = []
    for i, t in enumerate(TASKS, 1):
        mode = f"TEXT({len(t.get('lines', []))})" if t.get('lines') else "MEDIA"
        rows.append((str(i), t['target_name'][:20], (t['header'] or '(none)')[:20], mode))

    console.print(make_table("SENDING TASKS",
                             [("#", "dim"), ("TARGET", "bright_cyan"),
                              ("HEADER", "bright_yellow"), ("MODE", "bright_green")], rows))
    sline()
    sel = console.input("[bold bright_green]➤ SELECT TASK # (OR 'q'): [/bold bright_green]").strip()
    sline()

    if sel.lower() == 'q':
        return
    if sel.isdigit():
        idx = int(sel)
        if 1 <= idx <= len(TASKS):
            neon_pulse("STARTING LIVE SEND", 0.8)
            await sending_task_live(client, TASKS[idx - 1])
            return
    console.print("[bold bright_red]❌ INVALID SELECTION.[/bold bright_red]")
    sline()

# ============================================================
# 14. MAIN MENU
# ============================================================
async def main_menu(client, live_groups, phone_number, already_paired):
    os.system("clear")  # ✅ CLEAR ALL TEXT ABOVE MAIN MENU

    while True:
        dline()
        console.print(make_menu_panel(
            "[bold bright_cyan]1.[/bold bright_cyan] SEND TO TARGET NUMBER\n"
            "[bold bright_cyan]2.[/bold bright_cyan] SELECT GROUP\n"
            "[bold bright_cyan]3.[/bold bright_cyan] RECONNECT\n"
            "[bold bright_cyan]4.[/bold bright_cyan] SENDING TASK (LIVE)\n"
            "[bold bright_red]0.[/bold bright_red] EXIT",
            border_style="bright_magenta", title="MAIN MENU • SPORTS EDITION"))
        sline()
        choice = console.input("[bold bright_green]➤ SELECT OPTION: [/bold bright_green]").strip()
        sline()

        if choice == "1":
            target = ask_target_number()
            header = ask_header_name()
            payload = load_message_payload()
            last = ask_last_name()
            speed = ask_speed()
            jid = f"{target}@s.whatsapp.net"
            task = {'jid': jid, 'target_name': target, 'header': header, 'last': last,
                    'speed': speed, 'lines': payload['lines'], 'body': payload['body'],
                    'media_path': payload['path'], 'media_type': payload['type'], 'mime': payload['mime']}
            TASKS.append(task)
            task_id = len(TASKS)
            neon_pulse("TASK SAVED", 0.5)
            console.print(f"[bold bright_green]✅ TASK #{task_id} SAVED![/bold bright_green]")
            console.print(f"[dim bright_cyan]   ➤ GO TO OPTION 4 TO START LIVE SENDING[/dim bright_cyan]")
            sline()
            # ✅ NO SENDING — immediately loop to menu (~1 second total)

        elif choice == "2":
            console.print("⏳ FETCHING ALL WHATSAPP GROUPS...")
            rainbow_loading("LOADING GROUPS", 1.5)
            groups = await fetch_groups_smart(client, live_groups)
            if not groups:
                console.print("[bold red]❌ NO GROUPS FOUND.[/bold red]")
                sline()
                continue
            rows = [(str(i), g["name"][:24], g["id"][:28]) for i, g in enumerate(groups, 1)]
            console.print(make_table("YOUR WHATSAPP GROUPS",
                                     [("#", "dim"), ("GROUP NAME", "bright_cyan"), ("GROUP UID", "bright_green")], rows))
            sline()

            selected = None
            while not selected:
                sel = console.input("[bold bright_green]➤ SELECT GROUP # OR UID: [/bold bright_green]").strip()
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
                    console.print("[bold bright_red]❌ INVALID SELECTION.[/bold bright_red]")
                    sline()

            console.print(f"[bold bright_green]✅ GROUP: {selected['name']}[/bold bright_green]")
            sline()
            header = ask_header_name()
            payload = load_message_payload()
            last = ask_last_name()
            speed = ask_speed()
            task = {'jid': selected["id"], 'target_name': selected["name"], 'header': header,
                    'last': last, 'speed': speed, 'lines': payload['lines'], 'body': payload['body'],
                    'media_path': payload['path'], 'media_type': payload['type'], 'mime': payload['mime']}
            TASKS.append(task)
            task_id = len(TASKS)
            neon_pulse("TASK SAVED", 0.5)
            console.print(f"[bold bright_green]✅ TASK #{task_id} SAVED![/bold bright_green]")
            console.print(f"[dim bright_cyan]   ➤ GO TO OPTION 4 TO START LIVE SENDING[/dim bright_cyan]")
            sline()
            # ✅ NO SENDING — immediately loop to menu (~1 second total)

        elif choice == "3":
            console.print("[bold bright_yellow]🔄 RECONNECTING...[/bold bright_yellow]")
            rainbow_loading("RECONNECTING", 1.5)
            try:
                if hasattr(client, "end"):
                    try:
                        await client.end()
                    except Exception:
                        pass
                new_client, new_live = await connect_whatsapp(phone_number if not already_paired else None)
                if new_client:
                    client, live_groups = new_client, new_live
                    neon_pulse("RECONNECTED", 0.6)
                    console.print("[bold bright_green]✅ RECONNECTED![/bold bright_green]")
                else:
                    console.print("[bold bright_red]❌ RECONNECT FAILED.[/bold bright_red]")
            except Exception as e:
                console.print(f"[bold bright_red]❌ RECONNECT ERROR: {e}[/bold bright_red]")
            sline()

        elif choice == "4":
            await option_4_tasks(client, live_groups)

        elif choice == "0":
            console.print("[bold bright_yellow]👋 EXITING... GOODBYE NADEEM![/bold bright_yellow]")
            dline()
            break

        else:
            console.print("[bold bright_red]❌ INVALID OPTION. CHOOSE 0-4.[/bold bright_red]")
            sline()

# ============================================================
# 15. MAIN
# ============================================================
async def main():
    show_logo()
    loading_bar("INITIALIZING NADEEM SYSTEM", 0.9)
    loading_bar("PREPARING WHATSAPP CONNECTION", 0.9)

    auth_dir = "./nadeem_auth"
    creds_path = os.path.join(auth_dir, "creds.json")
    already_paired = os.path.isfile(creds_path)

    phone = None
    if not already_paired:
        phone = get_phone()
    else:
        console.print("[bold bright_green]✅ SAVED SESSION FOUND! CONNECTING...[/bold bright_green]")
        sline()

    client, live_groups = await connect_whatsapp(phone)
    if not client:
        console.print("[bold bright_red]❌ COULD NOT CONNECT.[/bold bright_red]")
        return

    neon_pulse("OPENING MAIN MENU", 0.8)
    dline()

    try:
        await main_menu(client, live_groups, phone, already_paired)
    except KeyboardInterrupt:
        console.print("\n[bold bright_red]⏹ STOPPED BY USER.[/bold bright_red]")
    except Exception as e:
        console.print(f"[bold bright_red]❌ ERROR: {e}[/bold bright_red]")

if __name__ == "__main__":
    asyncio.run(main())
