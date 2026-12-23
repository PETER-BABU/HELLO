#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER — FINAL ULTIMATE EDITION
UPDATES:
  ✅ TOOL RUN HOTE HI MAIN MENU OPTION BOX DIKH-TA HAI
  ✅ MAIN MENU ME "PAIRING CODE" OPTION ADD KIYA
  ✅ "LIVE MESSAGE" TAB SIRF LIVE MESSAGE OPTION SELECT KARNE PE KHULTA HAI
  ✅ FILE SELECT KARNE PE "SELECT FILE / MEDIA" BOX SCREEN SE HIDE HO JATA HAI (SAME PAGE)
  ✅ MESSAGE SENDING START HOTE HI MENU / STATUS BOX APPEAR HOTA HAI
  ✅ DISPLAY ME HEADER NAME + MESSAGE + LAST/FOOTER NAME SAB DIKH-TA HAI
  ✅ TEXT FILE: 1 LINE = 1 MESSAGE, FILE KHATAM HONE PE FIR SE START
  ✅ SENDING LOOP KABHI NAHI RUKTA (CTRL+C TAK)
  ✅ CONNECTION OPEN HONE KE BAAD HI SEND START HOTa HAI (NO LINE 1 FAILED)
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

BOX_WIDTH = max(44, min(TERM_W - 2, 68))
MENU_WIDTH = max(44, min(BOX_WIDTH, 50))
console = Console(width=TERM_W)

LINE = "─" * BOX_WIDTH
DLINE = "═" * BOX_WIDTH
DEFAULT_EMOJI_FILE = "/storage/emulated/0/TESTING EMOJI FILE.txt"

# GLOBAL STATE
CLIENT = None
LIVE_GROUPS = {}
CONN_STATE = "CLOSED"
CONN_EVENT = asyncio.Event()
CURRENT_PHONE = None
TASKS = []

def sline():
    console.print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")

def dline():
    console.print(f"[bold bright_magenta]{DLINE}[/bold bright_magenta]")

def make_panel(content, border_style="bright_cyan", title=None, width=None):
    return Panel(
        content,
        title=f"[bold bright_yellow]{title}[/bold bright_yellow]" if title else None,
        border_style=border_style,
        width=width or BOX_WIDTH,
        padding=(1, 2),
        expand=False,
    )

def make_menu_panel(content, border_style="bright_magenta", title=None):
    return make_panel(content, border_style=border_style, title=title, width=MENU_WIDTH)

def make_table(title, columns, rows, width=None):
    table = Table(
        title=f"[bold bright_yellow]{title}[/bold bright_yellow]",
        show_header=True,
        header_style="bold bright_magenta",
        border_style="bright_cyan",
        width=width or BOX_WIDTH,
        expand=False,
    )
    for col_name, style in columns:
        table.add_column(col_name, style=style, overflow="fold")
    for row in rows:
        table.add_row(*row)
    return table

def erase_lines(n):
    """Clear last N lines from screen without jumping to new page."""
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
    r"_          _______    ______     _______    _______    _______ ",
    r"( (    /|  (  ___  )  (  __  \   (  ____ \  (  ____ \  (       )",
    r"|  \  ( |  | (   ) |  | (  \  )  | (    \/  | (    \/  | () () |",
    r"|   \ | |  | (___) |  | |   ) |  | (__      | (__      | || || |",
    r"| (\ \) |  |  ___  |  | |   | |  |  __)     |  __)     | |(_)| |",
    r"| | \   |  | (   ) |  | |   ) |  | (        | (        | |   | |",
    r"| )  \  |  | )   ( |  | (__/  )  | (____/\  | (____/\  | )   ( |",
    r"|/    )_)  |/     \|  (______/   (_______/  (_______/  |/     \|",
]
RAINBOW = [
    Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN,
    Fore.BLUE, Fore.MAGENTA, Fore.LIGHTRED_EX, Fore.LIGHTCYAN_EX,
]

def show_logo():
    os.system("clear")
    print()
    for line, color in zip(NADEEM_LOGO, RAINBOW):
        for ch in line:
            sys.stdout.write(color + Style.BRIGHT + ch + Style.RESET_ALL)
            sys.stdout.flush()
            time.sleep(0.0005)
        print()
    print()
    console.print(Align.center(Text("⚡ WHATSAPP PAIRING & BULK SENDER ⚡", style="bold bright_magenta")))
    console.print(Align.center(Text("✦ POWERED BY NADEEM • ULTRA EDITION ✦", style="bold bright_cyan")))
    dline()
    print()

# ============================================================
# 4. ANIMATIONS
# ============================================================
def loading_bar(msg, dur=0.9):
    msg = msg.upper()
    with Progress(
        SpinnerColumn(style="bright_magenta"),
        TextColumn("[bold bright_cyan]{task.description}"),
        BarColumn(bar_width=None, complete_style="bright_green", finished_style="bright_green"),
        TimeElapsedColumn(),
        transient=True,
        console=console,
    ) as prog:
        prog.add_task(msg, total=None)
        time.sleep(dur)
    console.print(f"[bold bright_green]✅ {msg} COMPLETE.[/bold bright_green]")
    sline()

def neon_spinner(msg, dur=1.0):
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

# ============================================================
# 5. INPUT HELPERS
# ============================================================
def ask_phone():
    console.print(make_menu_panel(
        "[bold bright_yellow]📱 ENTER WHATSAPP NUMBER[/bold bright_yellow]\n"
        "[bright_white]FORMAT: COUNTRY CODE + NUMBER[/bright_white]\n"
        "[dim bright_cyan]EXAMPLE: 919876543210[/dim bright_cyan]",
        border_style="bright_yellow",
        title="PAIRING SETUP",
    ))
    while True:
        num = console.input("[bold bright_green]➤ NUMBER: [/bold bright_green]").strip()
        num = "".join(c for c in num if c.isdigit())
        if len(num) >= 10:
            sline()
            return num
        console.print("[bold red]❌ INVALID. DIGITS ONLY (10+).[/bold red]")
        sline()

def ask_header_name():
    v = console.input("[bold bright_yellow]➤ ENTER HEADER NAME: [/bold bright_yellow]").strip()
    sline()
    return v

def ask_last_name():
    v = console.input("[bold bright_yellow]➤ ENTER LAST NAME / FOOTER: [/bold bright_yellow]").strip()
    sline()
    return v

def ask_speed():
    while True:
        v = console.input("[bold bright_yellow]➤ ENTER SPEED (SECONDS): [/bold bright_yellow]").strip()
        try:
            s = float(v)
            if s >= 0:
                sline()
                return s
        except ValueError:
            pass
        console.print("[bold red]❌ INVALID. ENTER NUMBER >= 0.[/bold red]")
        sline()

def ask_target_number():
    while True:
        num = console.input("[bold bright_green]➤ ENTER TARGET NUMBER: [/bold bright_green]").strip()
        num = "".join(c for c in num if c.isdigit())
        if len(num) >= 10:
            sline()
            return num
        console.print("[bold red]❌ INVALID. DIGITS ONLY (10+).[/bold red]")
        sline()

# ============================================================
# 6. FILE PICKER — HIDES SELECT FILE / MEDIA BOX ON SELECTION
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
    """Interactive browser that hides SELECT FILE / MEDIA box after picking."""
    candidates = [
        start_dir,
        "/storage/emulated/0",
        os.path.expanduser("~/storage/downloads"),
        "/sdcard/Download",
        "/sdcard/WhatsApp/Media/WhatsApp Images",
        "/sdcard/WhatsApp/Media/WhatsApp Documents",
        "/sdcard/Pictures",
        "/sdcard/Movies",
        os.path.expanduser("~"),
    ]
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

        rows = []
        items = []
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
            nxt = normalize_android_path(console.input("[bold yellow]➤ DIRECTORY PATH (OR 'q'): [/bold yellow]"))
            if nxt.lower() == "q":
                return None
            if os.path.isdir(nxt):
                cur = nxt
            continue

        # Render browser box
        table_obj = make_table(
            "SELECT FILE / MEDIA",
            [("#", "dim"), ("NAME", "bright_cyan"), ("TYPE/SIZE", "bright_green")],
            rows,
        )
        console.print(table_obj)
        sline()
        sel = console.input("[bold bright_green]➤ SELECT # (OR 'q'): [/bold bright_green]").strip()
        sline()

        if sel.lower() == "q":
            return None
        if sel.isdigit():
            idx = int(sel)
            if 0 <= idx < len(items):
                kind, path = items[idx]
                if kind == "dir":
                    cur = path
                    continue
                else:
                    # ✅ HIDE THE SELECT FILE / MEDIA BOX + BROWSER LINES FROM SCREEN
                    # Total lines printed: 1(sline)+1(browser)+table(len(rows)+5)+1(sline)+1(input)+1(sline)
                    lines_to_clear = len(rows) + 10
                    erase_lines(lines_to_clear)
                    return path

def try_android_picker():
    if not (os.path.exists("/data/data/com.termux") and shutil.which("termux-storage-get")):
        return None
    temp_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}.bin")
    try:
        console.print("[dim]📱 OPENING ANDROID FILE PICKER...[/dim]")
        proc = subprocess.run(["termux-storage-get", temp_path], timeout=180)
        if proc.returncode == 0 and os.path.isfile(temp_path) and os.path.getsize(temp_path) > 0:
            ftype, ext = detect_file_type(temp_path)
            new_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}{ext}")
            try:
                os.rename(temp_path, new_path)
            except Exception:
                new_path = temp_path
            erase_lines(2)
            return new_path
    except Exception:
        pass
    return None

def pick_file_termux(desc="ENTER MESSAGE FILE — SPORTS MODE"):
    """Shows compact selector; hides selector box after selection (stays same page)."""
    while True:
        # Compact 2-line selector header
        console.print(f"[bold bright_yellow]📂 {desc.upper()}[/bold bright_yellow]")
        console.print(f"[dim bright_cyan]DEFAULT: {DEFAULT_EMOJI_FILE}  •  P=PICKER  •  B=BROWSER[/dim bright_cyan]")
        raw = console.input("[bold bright_green]➤ FILE (ENTER=DEFAULT): [/bold bright_green]").strip()

        path = None
        direct = False

        if raw == "":
            if os.path.isfile(DEFAULT_EMOJI_FILE):
                path = DEFAULT_EMOJI_FILE
                direct = True
        elif raw.lower() == "p":
            path = try_android_picker()
            if not path:
                # Clear prompt lines and go straight to browser
                erase_lines(3)
                console.print("[bold yellow]⚠ ANDROID PICKER NOT AVAILABLE — OPENING BROWSER...[/bold yellow]")
                path = browse_files_in_termux()
        elif raw.lower() == "b":
            erase_lines(3)
            path = browse_files_in_termux()
        else:
            norm = normalize_android_path(raw)
            if os.path.isfile(norm):
                path = norm
                direct = True

        if path and os.path.isfile(path):
            if direct:
                # ✅ HIDE SELECTOR BOX LINES (stay on same page)
                erase_lines(3)
            ftype, _ = detect_file_type(path)
            console.print(f"[bold bright_green]✅ FILE SELECTED:[/bold bright_green] [bright_white]{os.path.basename(path)}[/bright_white] [dim]({ftype.upper()})[/dim]")
            sline()
            return path

        # Not found / canceled
        if direct or raw.lower() not in ("b", "p"):
            erase_lines(3)
        console.print("[bold bright_red]❌ FILE NOT FOUND. TRY AGAIN.[/bold bright_red]")
        sline()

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
            return {
                "lines": lines,
                "body": "",
                "path": None,
                "type": "text",
                "mime": None,
                "filename": os.path.basename(path),
            }
        except Exception as e:
            console.print(f"[bold bright_red]❌ CANNOT READ TEXT: {e}[/bold bright_red]")
            sline()
            return {"lines": [], "body": "", "path": None, "type": None, "mime": None, "filename": None}

    mime = mimetypes.guess_type(path)[0]
    if not mime:
        mime = {"image": "image/jpeg", "video": "video/mp4", "audio": "audio/mpeg"}.get(ftype, "application/octet-stream")

    return {
        "lines": [],
        "body": "",
        "path": path,
        "type": ftype,
        "mime": mime,
        "filename": os.path.basename(path),
    }

# ============================================================
# 7. GROUP EXTRACTION
# ============================================================
def get_field(obj, name):
    if obj is None:
        return None
    if isinstance(obj, dict):
        return obj.get(name)
    return getattr(obj, name, None)

def parse_group_obj(g, fallback_id=None):
    gid = (
        get_field(g, "id")
        or get_field(g, "jid")
        or get_field(g, "group_id")
        or fallback_id
    )
    gname = (
        get_field(g, "subject")
        or get_field(g, "name")
        or get_field(g, "title")
        or get_field(g, "notify")
    )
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
# 8. PAIRING & CONNECTION (WAITS FOR OPEN + SYNC)
# ============================================================
async def connect_whatsapp(phone_number=None, request_code=False):
    global CLIENT, LIVE_GROUPS, CONN_STATE, CONN_EVENT, CURRENT_PHONE

    from pyleys import Devices, SocketConfig, make_wa_client

    auth_dir = "./nadeem_auth"
    os.makedirs(auth_dir, exist_ok=True)
    creds_path = os.path.join(auth_dir, "creds.json")
    already_paired = os.path.isfile(creds_path)

    if CLIENT is not None:
        try:
            if hasattr(CLIENT, "end"):
                await CLIENT.end()
        except Exception:
            pass
        CLIENT = None

    CONN_STATE = "CLOSED"
    CONN_EVENT = asyncio.Event()

    console.print(make_menu_panel(
        "[bold bright_cyan]🔗 CONNECTING TO WHATSAPP SERVERS...[/bold bright_cyan]",
        border_style="bright_blue",
        title="CONNECTION",
    ))
    neon_spinner("CONNECTING TO WHATSAPP", 1.2)

    client = await make_wa_client(
        auth_folder=auth_dir,
        config=SocketConfig(browser=Devices.mac_os.chrome(), country_code="IN"),
    )
    CLIENT = client

    code_lock = asyncio.Lock()
    code_sent = False

    def add_live_groups(items):
        global LIVE_GROUPS
        if not items:
            return
        if isinstance(items, dict):
            items = list(items.values())
        for g in items:
            gid, gname = parse_group_obj(g)
            if gid:
                LIVE_GROUPS[gid] = {"id": gid, "name": gname}

    for ev_name in [
        "groups.upsert", "groups.update", "groups.replace",
        "chats.set", "chats.upsert", "messaging-history.set",
    ]:
        try:
            client.on(ev_name, lambda data: add_live_groups(data))
        except Exception:
            pass

    async def request_code_once():
        nonlocal code_sent
        async with code_lock:
            if code_sent or not phone_number:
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
                        border_style="bright_green",
                        title="PAIRING CODE",
                    ))
                    dline()
                    console.print("[bold bright_magenta]⚠ KEEP TERMINAL OPEN UNTIL PAIRED![/bold bright_magenta]")
                    sline()
                else:
                    console.print("[bold red]❌ CODE WAS NONE. RETRYING...[/bold red]")
                    sline()
                    code_sent = False
            except Exception as e:
                console.print(f"[bold red]❌ PAIRING REQUEST FAILED: {e}[/bold red]")
                sline()
                code_sent = False

    async def on_update(*args):
        global CONN_STATE, CONN_EVENT
        update = args[-1] if args else None
        if update is None:
            return

        conn = get_field(update, "connection")
        if conn is not None:
            CONN_STATE = str(conn).upper()
            console.print(f"🔗 CONNECTION: [bold bright_cyan]{CONN_STATE}[/bold bright_cyan]")

        if CONN_STATE == "OPEN":
            if not already_paired:
                console.print("[bold bright_green]🎉 PAIRING SUCCESSFUL! SESSION SAVED.[/bold bright_green]")
            else:
                console.print("[bold bright_green]🎉 CONNECTED (SESSION LOADED)![/bold bright_green]")
            dline()
            CONN_EVENT.set()

        qr = get_field(update, "qr")
        if qr and request_code and not already_paired and not code_sent:
            await request_code_once()

    try:
        client.on("connection.update", on_update)
    except Exception:
        pass

    # Start connection
    try:
        await client.connect()
    except Exception as e:
        console.print(f"[bold red]❌ CONNECT ERROR: {e}[/bold red]")
        sline()

    # If pairing code was requested
    if request_code and phone_number:
        CURRENT_PHONE = phone_number
        await asyncio.sleep(2.0)
        await request_code_once()

    # Wait until OPEN
    try:
        await asyncio.wait_for(CONN_EVENT.wait(), timeout=180)
    except asyncio.TimeoutError:
        console.print("[bold red]❌ CONNECTION TIMED OUT.[/bold red]")
        sline()
        return None

    # Wait extra for session/auth stabilization
    console.print("[dim]⏳ STABILIZING SESSION...[/dim]")
    await asyncio.sleep(5)

    LIVE_GROUPS = dict(LIVE_GROUPS)
    return client

async def ensure_connected(force_reconnect=False):
    """Ensures client is connected and OPEN before sending."""
    global CLIENT, CONN_STATE, CONN_EVENT

    auth_dir = "./nadeem_auth"
    os.makedirs(auth_dir, exist_ok=True)
    creds_path = os.path.join(auth_dir, "creds.json")

    if CLIENT is not None and CONN_STATE == "OPEN" and not force_reconnect:
        return CLIENT

    if os.path.isfile(creds_path):
        console.print("[bold bright_yellow]🔄 LOADING SAVED SESSION...[/bold bright_yellow]")
        client = await connect_whatsapp(phone_number=None, request_code=False)
        if client:
            return client

    console.print("[bold yellow]⚠ NOT CONNECTED. PLEASE USE PAIRING CODE OPTION FIRST.[/bold yellow]")
    sline()
    return None

# ============================================================
# 9. GROUP FETCH
# ============================================================
async def fetch_groups_smart(client):
    global LIVE_GROUPS
    groups = dict(LIVE_GROUPS)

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
                            LIVE_GROUPS = dict(groups)
                            return list(groups.values())
                except Exception as e:
                    console.print(f"[dim]⚠ {attr.upper()} FAILED: {e}[/dim]")

    for g in extract_groups_from_client(client):
        groups[g["id"]] = g

    if groups:
        LIVE_GROUPS = dict(groups)
        return list(groups.values())

    console.print("[dim]⏳ WAITING 8s FOR GROUP SYNC...[/dim]")
    await asyncio.sleep(8)
    for g in extract_groups_from_client(client):
        groups[g["id"]] = g

    LIVE_GROUPS = dict(groups)
    return list(groups.values())

# ============================================================
# 10. MESSAGE BUILDER & DISPLAY
# ============================================================
def build_full_message(header, body, last):
    parts = [p for p in (header, body, last) if p]
    return "\n\n".join(parts)

def display_message_box(header, body, last, target_name, counter=None):
    """Shows Header + Message + Last/Footer clearly on display."""
    lines = []
    lines.append(f"[bold bright_cyan]🎯 TARGET:[/bold bright_cyan] [bright_white]{target_name}[/bright_white]")
    if counter is not None:
        lines.append(f"[bold bright_yellow]🔢 MESSAGE #:[/bold bright_yellow] [bright_white]{counter}[/bright_white]")
    lines.append(f"[bold bright_magenta]👤 HEADER NAME:[/bold bright_magenta] [bright_white]{header or '(NONE)'}[/bright_white]")
    lines.append(f"[bold bright_green]💬 MESSAGE:[/bold bright_green] [bright_white]{body if body else '(MEDIA FILE)'}[/bright_white]")
    lines.append(f"[bold bright_yellow]🏷 LAST / FOOTER:[/bold bright_yellow] [bright_white]{last or '(NONE)'}[/bright_white]")
    return make_panel("\n".join(lines), border_style="bright_cyan", title="MESSAGE PREVIEW")

def display_sending_menu_box(task, sent, failed, attempt):
    """Menu/Status box that appears as soon as sending starts."""
    lines = [
        f"[bold bright_red]⚠ MESSAGE SENDING ACTIVE[/bold bright_red]",
        f"[bright_cyan]TARGET:[/bright_cyan] [bright_white]{task['target_name']}[/bright_white]",
        f"[bright_cyan]JID:[/bright_cyan] [dim]{task['jid']}[/dim]",
        f"[bright_magenta]HEADER:[/bright_magenta] [bright_white]{task['header'] or '(NONE)'}[/bright_white]",
        f"[bright_yellow]LAST/FOOTER:[/bright_yellow] [bright_white]{task['last'] or '(NONE)'}[/bright_white]",
        f"[bright_green]SPEED:[/bright_green] [bright_white]{task['speed']}s[/bright_white]",
        f"[bright_cyan]MODE:[/bright_cyan] [bright_white]{'TEXT (' + str(len(task.get('lines', []))) + ' LINES)' if task.get('lines') else 'MEDIA'}[/bright_white]",
        f"[bright_green]✅ SENT:[/bright_green] [bold bright_green]{sent}[/bold bright_green]   "
        f"[bright_red]❌ FAILED:[/bright_red] [bold bright_red]{failed}[/bold bright_red]   "
        f"[bright_yellow]📊 ATTEMPTS:[/bright_yellow] [bold bright_white]{attempt}[/bold bright_white]",
        f"[bold bright_yellow]⏹ PRESS CTRL+C TO STOP SENDING[/bold bright_yellow]",
    ]
    return make_menu_panel("\n".join(lines), border_style="bright_red", title="SENDING MENU BOX")

# ============================================================
# 11. CORE SENDER WITH RETRY & CONNECTION WAIT
# ============================================================
async def wait_for_open(timeout=30):
    global CONN_STATE, CONN_EVENT
    if CONN_STATE == "OPEN":
        return True
    try:
        await asyncio.wait_for(CONN_EVENT.wait(), timeout=timeout)
        return CONN_STATE == "OPEN"
    except asyncio.TimeoutError:
        return CONN_STATE == "OPEN"

async def send_message_raw(client, jid, full_text, media_path, media_type, mime):
    """Bulletproof send: waits for connection, retries 3 times, never raises non-cancel errors."""
    if client is None:
        return False

    # Wait for connection to be OPEN
    if CONN_STATE != "OPEN":
        ok = await wait_for_open(timeout=25)
        if not ok:
            # Try reconnect once
            try:
                client = await ensure_connected(force_reconnect=True)
                if not client or CONN_STATE != "OPEN":
                    return False
            except Exception:
                return False

    for attempt in range(3):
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
        except asyncio.CancelledError:
            raise
        except KeyboardInterrupt:
            raise
        except Exception:
            if attempt < 2:
                await asyncio.sleep(2)
                continue
            return False

    return False

# ============================================================
# 12. SINGLE-SHOT SEND (OPTIONS 3 & 4)
# ============================================================
async def send_payload_once(client, jid, target_name, header, payload, last, speed):
    """Single-shot send: each line = one message; media once. Shows menu box."""
    lines = payload.get("lines", [])
    sent = 0
    failed = 0
    attempt = 0

    task_preview = {
        "jid": jid,
        "target_name": target_name,
        "header": header,
        "last": last,
        "speed": speed,
        "lines": lines,
        "media_path": payload.get("path"),
    }

    # ✅ MENU BOX APPEARS AS SOON AS SENDING STARTS
    dline()
    console.print(display_sending_menu_box(task_preview, sent, failed, attempt))
    dline()

    if lines:
        for i, line in enumerate(lines, 1):
            attempt += 1
            # Show Header + Message + Last/Footer clearly
            console.print(display_message_box(header, line, last, target_name, counter=f"{i}/{len(lines)}"))

            full_text = build_full_message(header, line, last)
            ok = await send_message_raw(client, jid, full_text, None, None, None)

            if ok:
                sent += 1
                console.print(f"[bold bright_green]✅ MESSAGE #{i} DELIVERED → {target_name}[/bold bright_green]")
            else:
                failed += 1
                console.print(f"[bold bright_red]❌ MESSAGE #{i} FAILED → {target_name}[/bold bright_red]")

            sline()
            if speed > 0:
                await asyncio.sleep(speed)
    else:
        attempt += 1
        console.print(display_message_box(header, "(MEDIA FILE)", last, target_name))
        full_text = build_full_message(header, "", last)
        ok = await send_message_raw(
            client, jid, full_text,
            payload.get("path"), payload.get("type"), payload.get("mime"),
        )
        if ok:
            sent += 1
            console.print(f"[bold bright_green]✅ MEDIA DELIVERED → {target_name}[/bold bright_green]")
        else:
            failed += 1
            console.print(f"[bold bright_red]❌ MEDIA FAILED → {target_name}[/bold bright_red]")
        sline()

    console.print(make_menu_panel(
        f"[bold bright_green]✅ TASK COMPLETE[/bold bright_green]\n"
        f"[bright_green]SENT:[/bright_green] [bold bright_green]{sent}[/bold bright_green]\n"
        f"[bright_red]FAILED:[/bright_red] [bold bright_red]{failed}[/bold bright_red]\n"
        f"[bright_yellow]TOTAL ATTEMPTS:[/bright_yellow] [bold bright_white]{attempt}[/bold bright_white]",
        border_style="bright_green",
        title="RESULT",
    ))
    dline()

# ============================================================
# 13. LIVE MESSAGE LOOP (CONTINUOUS — NEVER STOPS)
# ============================================================
async def live_message_loop(client, task):
    lines = task.get("lines", [])
    total_lines = len(lines)
    line_idx = 0
    sent = 0
    failed = 0
    attempt = 0

    dline()
    console.print(display_sending_menu_box(task, sent, failed, attempt))
    dline()

    try:
        while True:
            attempt += 1

            if total_lines > 0:
                current_line = lines[line_idx % total_lines]
                line_idx += 1
                preview_counter = f"{(line_idx - 1) % total_lines + 1}/{total_lines}"
            else:
                current_line = ""
                preview_counter = "MEDIA"

            # ✅ DISPLAY HEADER + MESSAGE + LAST/FOOTER
            console.print(display_message_box(
                task["header"], current_line if current_line else "(MEDIA FILE)",
                task["last"], task["target_name"], counter=f"#{attempt} • {preview_counter}"
            ))

            full_text = build_full_message(task["header"], current_line, task["last"])

            ok = await send_message_raw(
                client,
                task["jid"],
                full_text,
                task.get("media_path"),
                task.get("media_type"),
                task.get("mime"),
            )

            if ok:
                sent += 1
                console.print(f"[bold bright_green]✅ DELIVERED #{attempt} → {task['target_name']}[/bold bright_green]")
            else:
                failed += 1
                console.print(f"[bold bright_red]❌ FAILED #{attempt} → {task['target_name']}[/bold bright_red]")

            console.print(
                f"[dim bright_cyan]📊 SENT: {sent} | FAILED: {failed} | "
                f"ATTEMPTS: {attempt} | NEXT IN {task['speed']}s...[/dim bright_cyan]"
            )
            sline()

            if task["speed"] > 0:
                await asyncio.sleep(task["speed"])

    except (KeyboardInterrupt, asyncio.CancelledError):
        print()
        dline()
        console.print(make_menu_panel(
            f"[bold bright_yellow]⏹ SENDING STOPPED BY USER[/bold bright_yellow]\n"
            f"[bright_green]TOTAL SENT:[/bright_green] [bold bright_green]{sent}[/bold bright_green]\n"
            f"[bright_red]TOTAL FAILED:[/bold bright_red] [bold bright_red]{failed}[/bold bright_red]\n"
            f"[bright_yellow]TOTAL ATTEMPTS:[/bright_yellow] [bold bright_white]{attempt}[/bold bright_white]",
            border_style="bright_yellow",
            title="STOPPED",
        ))
        dline()

# ============================================================
# 14. HELPER: SELECT TARGET (NUMBER OR GROUP)
# ============================================================
async def choose_target(client, allow_number=True, allow_group=True):
    options = []
    if allow_number:
        options.append(("1", "TARGET NUMBER"))
    if allow_group:
        options.append(("2", "SELECT GROUP"))

    menu_text = "\n".join([f"[bold bright_cyan]{k}.[/bold bright_cyan] {v}" for k, v in options])
    console.print(make_menu_panel(menu_text, border_style="bright_magenta", title="SELECT TARGET TYPE"))
    sline()

    choice = console.input("[bold bright_green]➤ CHOOSE: [/bold bright_green]").strip()
    sline()

    if choice == "1" and allow_number:
        num = ask_target_number()
        return f"{num}@s.whatsapp.net", num

    if choice == "2" and allow_group:
        console.print("⏳ FETCHING ALL WHATSAPP GROUPS...")
        neon_spinner("LOADING GROUPS", 1.0)
        groups = await fetch_groups_smart(client)
        if not groups:
            console.print("[bold red]❌ NO GROUPS FOUND.[/bold red]")
            sline()
            return None, None

        rows = [(str(i), g["name"][:24], g["id"][:28]) for i, g in enumerate(groups, 1)]
        console.print(make_table(
            "YOUR WHATSAPP GROUPS",
            [("#", "dim"), ("GROUP NAME", "bright_cyan"), ("GROUP UID", "bright_green")],
            rows,
        ))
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
        return selected["id"], selected["name"]

    console.print("[bold bright_red]❌ INVALID CHOICE.[/bold bright_red]")
    sline()
    return None, None

def save_task(jid, target_name, header, last, speed, payload):
    task = {
        "jid": jid,
        "target_name": target_name,
        "header": header,
        "last": last,
        "speed": speed,
        "lines": payload.get("lines", []),
        "media_path": payload.get("path"),
        "media_type": payload.get("type"),
        "mime": payload.get("mime"),
        "filename": payload.get("filename"),
    }
    TASKS.append(task)
    console.print(f"[dim bright_cyan]💾 TASK SAVED (#{len(TASKS)})[/dim bright_cyan]")
    sline()
    return task

# ============================================================
# 15. LIVE MESSAGE TAB (ONLY WHEN OPTION 5 SELECTED)
# ============================================================
async def live_message_tab(client):
    dline()
    console.print(make_menu_panel(
        "[bold bright_yellow]🔴 LIVE MESSAGE TAB[/bold bright_yellow]\n"
        "[bright_cyan]1.[/bright_cyan] NEW LIVE MESSAGE TASK\n"
        "[bright_cyan]2.[/bright_cyan] SELECT SAVED TASK & START LIVE SENDING\n"
        "[bright_cyan]0.[/bright_cyan] BACK TO MAIN MENU",
        border_style="bright_red",
        title="LIVE MESSAGE",
    ))
    sline()

    choice = console.input("[bold bright_green]➤ SELECT: [/bold bright_green]").strip()
    sline()

    if choice == "1":
        if not client:
            client = await ensure_connected()
            if not client:
                return

        jid, target_name = await choose_target(client)
        if not jid:
            return

        header = ask_header_name()
        payload = load_message_payload()
        speed = ask_speed()
        last = ask_last_name()

        task = save_task(jid, target_name, header, last, speed, payload)
        await live_message_loop(client, task)

    elif choice == "2":
        if not TASKS:
            console.print("[bold yellow]⚠ NO SAVED TASKS. CREATE ONE FIRST.[/bold yellow]")
            sline()
            return

        rows = []
        for i, t in enumerate(TASKS, 1):
            mode = f"TEXT({len(t.get('lines', []))})" if t.get("lines") else "MEDIA"
            rows.append((
                str(i),
                t["target_name"][:20],
                (t["header"] or "(NONE)")[:18],
                (t["last"] or "(NONE)")[:18],
                mode,
            ))

        console.print(make_table(
            "LIVE MESSAGE TASKS",
            [("#", "dim"), ("TARGET", "bright_cyan"), ("HEADER", "bright_magenta"),
             ("LAST/FOOTER", "bright_yellow"), ("MODE", "bright_green")],
            rows,
        ))
        sline()

        sel = console.input("[bold bright_green]➤ SELECT TASK # (OR 'q'): [/bold bright_green]").strip()
        sline()

        if sel.lower() == "q":
            return
        if sel.isdigit():
            idx = int(sel)
            if 1 <= idx <= len(TASKS):
                if not client:
                    client = await ensure_connected()
                    if not client:
                        return
                await live_message_loop(client, TASKS[idx - 1])
                return
        console.print("[bold bright_red]❌ INVALID SELECTION.[/bold bright_red]")
        sline()

    elif choice == "0":
        return

    else:
        console.print("[bold bright_red]❌ INVALID OPTION.[/bold bright_red]")
        sline()

# ============================================================
# 16. MAIN MENU (SHOWN IMMEDIATELY ON TOOL RUN)
# ============================================================
async def main_menu():
    global CLIENT

    while True:
        dline()
        console.print(make_menu_panel(
            "[bold bright_cyan]1.[/bold bright_cyan] PAIRING CODE (LINK WHATSAPP)\n"
            "[bold bright_cyan]2.[/bold bright_cyan] CONNECT / LOAD SAVED SESSION\n"
            "[bold bright_cyan]3.[/bold bright_cyan] SEND TO TARGET NUMBER\n"
            "[bold bright_cyan]4.[/bold bright_cyan] SELECT GROUP\n"
            "[bold bright_red]5.[/bold bright_red] LIVE MESSAGE (LIVE SENDING TAB)\n"
            "[bold bright_cyan]6.[/bold bright_cyan] RECONNECT / REFRESH\n"
            "[bold bright_red]0.[/bold bright_red] EXIT",
            border_style="bright_magenta",
            title="MAIN MENU • SPORTS EDITION",
        ))
        sline()

        choice = console.input("[bold bright_green]➤ SELECT OPTION: [/bold bright_green]").strip()
        sline()

        # 1. PAIRING CODE
        if choice == "1":
            phone = ask_phone()
            client = await connect_whatsapp(phone_number=phone, request_code=True)
            if client:
                CLIENT = client
                console.print("[bold bright_green]✅ PAIRING COMPLETE! RETURNING TO MENU...[/bold bright_green]")
            else:
                console.print("[bold bright_red]❌ PAIRING FAILED OR TIMED OUT.[/bold bright_red]")
            sline()

        # 2. CONNECT / LOAD SESSION
        elif choice == "2":
            client = await ensure_connected(force_reconnect=True)
            if client:
                CLIENT = client
                console.print("[bold bright_green]✅ SESSION CONNECTED![/bold bright_green]")
            else:
                console.print("[bold bright_red]❌ COULD NOT CONNECT. USE OPTION 1 PAIRING CODE.[/bold bright_red]")
            sline()

        # 3. SEND TO TARGET NUMBER
        elif choice == "3":
            client = await ensure_connected()
            if not client:
                continue
            CLIENT = client
            target = ask_target_number()
            jid = f"{target}@s.whatsapp.net"
            header = ask_header_name()
            payload = load_message_payload()
            speed = ask_speed()
            last = ask_last_name()

            await send_payload_once(client, jid, target, header, payload, last, speed)
            save_task(jid, target, header, last, speed, payload)

        # 4. SELECT GROUP
        elif choice == "4":
            client = await ensure_connected()
            if not client:
                continue
            CLIENT = client
            jid, target_name = await choose_target(client, allow_number=False, allow_group=True)
            if not jid:
                continue

            header = ask_header_name()
            payload = load_message_payload()
            speed = ask_speed()
            last = ask_last_name()

            await send_payload_once(client, jid, target_name, header, payload, last, speed)
            save_task(jid, target_name, header, last, speed, payload)

        # 5. LIVE MESSAGE TAB
        elif choice == "5":
            client = await ensure_connected()
            if not client:
                continue
            CLIENT = client
            await live_message_tab(client)

        # 6. RECONNECT / REFRESH
        elif choice == "6":
            console.print("[bold bright_yellow]🔄 RECONNECTING / REFRESHING...[/bold bright_yellow]")
            neon_spinner("RECONNECTING", 1.2)
            client = await ensure_connected(force_reconnect=True)
            if client:
                CLIENT = client
                console.print("[bold bright_green]✅ RECONNECTED![/bold bright_green]")
            else:
                console.print("[bold bright_red]❌ RECONNECT FAILED.[/bold bright_red]")
            sline()

        # 0. EXIT
        elif choice == "0":
            console.print("[bold bright_yellow]👋 EXITING... GOODBYE NADEEM![/bold bright_yellow]")
            dline()
            break

        else:
            console.print("[bold bright_red]❌ INVALID OPTION. CHOOSE 0-6.[/bold bright_red]")
            sline()

# ============================================================
# 17. MAIN
# ============================================================
async def main():
    show_logo()
    loading_bar("INITIALIZING NADEEM SYSTEM", 0.7)

    # ✅ TOOL RUN HOTE HI MENU OPTION BOX DIKH-TA HAI
    # Agar saved session hai to background me auto-connect karo
    creds_path = "./nadeem_auth/creds.json"
    if os.path.isfile(creds_path):
        console.print("[bold bright_green]✅ SAVED SESSION FOUND — AUTO CONNECT IN BACKGROUND.[/bold bright_green]")
        sline()
        asyncio.create_task(ensure_connected(force_reconnect=False))

    try:
        await main_menu()
    except KeyboardInterrupt:
        console.print("\n[bold bright_red]⏹ STOPPED BY USER.[/bold bright_red]")
    except Exception as e:
        console.print(f"[bold bright_red]❌ ERROR: {e}[/bold bright_red]")

if __name__ == "__main__":
    asyncio.run(main())
