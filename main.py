#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER TOOL — FINAL ULTIMATE EDITION
ALL UI TEXT IN CAPITAL + AUTO FIXED BOX/LINES + ANDROID PICKER + IN-TERMUX BROWSER + RECONNECT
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

# AUTO-DETECT TERMINAL WIDTH FOR UNIFORM BOXES & LINES
try:
    TERM_W = shutil.get_terminal_size((54, 24)).columns
except Exception:
    TERM_W = 54

BOX_WIDTH = max(40, min(TERM_W - 2, 66))
console = Console(width=TERM_W)

LINE = "─" * BOX_WIDTH
DLINE = "═" * BOX_WIDTH
DEFAULT_EMOJI_FILE = "/storage/emulated/0/TESTING EMOJI FILE.txt"

def sline():
    console.print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")

def dline():
    console.print(f"[bold bright_magenta]{DLINE}[/bold bright_magenta]")

def make_panel(content, border_style="bright_cyan", title=None):
    return Panel(
        content,
        title=f"[bold bright_yellow]{title}[/bold bright_yellow]" if title else None,
        border_style=border_style,
        width=BOX_WIDTH,
        padding=(1, 2),
        expand=False,
    )

def make_table(title, columns, rows):
    table = Table(
        title=f"[bold bright_yellow]{title}[/bold bright_yellow]",
        show_header=True,
        header_style="bold bright_magenta",
        border_style="bright_cyan",
        width=BOX_WIDTH,
        expand=False,
    )
    for col_name, style in columns:
        table.add_column(col_name, style=style, overflow="fold")
    for row in rows:
        table.add_row(*row)
    return table

# ============================================================
# 3. NADEEM RAINBOW LOGO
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
            time.sleep(0.0006)
        print()
    print()
    console.print(Align.center(Text("⚡ WHATSAPP PAIRING & BULK SENDER ⚡", style="bold bright_magenta")))
    console.print(Align.center(Text("✦ POWERED BY NADEEM • ULTRA EDITION ✦", style="bold bright_cyan")))
    dline()
    print()
    time.sleep(0.25)

# ============================================================
# 4. ANIMATIONS
# ============================================================
def loading_bar(msg, dur=1.0):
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

# ============================================================
# 5. INPUT HELPERS
# ============================================================
def get_phone():
    console.print(make_panel(
        "[bold bright_yellow]📱 ENTER YOUR WHATSAPP NUMBER[/bold bright_yellow]\n"
        "[bright_white]FORMAT: COUNTRY CODE + NUMBER[/bright_white]\n"
        "[dim bright_cyan]EXAMPLE: 919876543210[/dim bright_cyan]",
        border_style="bright_yellow",
        title="PAIRING SETUP",
    ))
    while True:
        num = console.input("[bold bright_green]➤ NUMBER: [/bold bright_green]").strip()
        if num.isdigit() and len(num) >= 10:
            sline()
            return num
        console.print("[bold red]❌ INVALID NUMBER. DIGITS ONLY (10+).[/bold red]")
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
        console.print("[bold red]❌ INVALID SPEED. ENTER NUMBER >= 0.[/bold red]")
        sline()

def ask_target_number():
    while True:
        num = console.input("[bold bright_green]➤ ENTER TARGET NUMBER: [/bold bright_green]").strip()
        num = "".join(c for c in num if c.isdigit())
        if len(num) >= 10:
            sline()
            return num
        console.print("[bold red]❌ INVALID NUMBER. DIGITS ONLY (10+).[/bold red]")
        sline()

# ============================================================
# 6. SMART FILE PICKER (ANDROID + IN-TERMUX BROWSER + DEFAULT EMOJI FILE)
# ============================================================
def normalize_android_path(path):
    """Fix common typos like storage/emulated/O/... -> /storage/emulated/0/..."""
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
    """Detect text / image / video / audio / document from magic bytes & extension."""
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
    """Interactive Termux file browser fallback."""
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
            rows.append(("0", "..", "UP / PARENT FOLDER"))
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
            console.print("[bold yellow]⚠ FOLDER IS EMPTY.[/bold yellow]")
            sline()
            nxt = normalize_android_path(console.input("[bold yellow]➤ ENTER DIRECTORY PATH (OR 'q' TO CANCEL): [/bold yellow]"))
            if nxt.lower() == "q":
                return None
            if os.path.isdir(nxt):
                cur = nxt
            continue

        console.print(make_table("SELECT FILE / MEDIA", [("#", "dim"), ("NAME", "bright_cyan"), ("TYPE/SIZE", "bright_green")], rows))
        sline()
        sel = console.input("[bold bright_green]➤ SELECT # (OR 'q' TO CANCEL): [/bold bright_green]").strip()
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

def pick_file_termux(desc="ENTER MESSAGE FILE"):
    console.print(make_panel(
        f"[bold bright_yellow]📂 {desc.upper()}[/bold bright_yellow]\n"
        f"[bright_cyan]DEFAULT PATH:[/bright_cyan] [bright_white]{DEFAULT_EMOJI_FILE}[/bright_white]\n"
        "[dim]PRESS ENTER FOR DEFAULT • TYPE 'p' FOR ANDROID PICKER • TYPE 'b' FOR BROWSER[/dim]",
        border_style="bright_cyan",
        title="FILE SELECTOR",
    ))
    sline()

    raw = console.input("[bold bright_green]➤ ENTER FILE PATH (ENTER = DEFAULT): [/bold bright_green]").strip()
    sline()

    if raw == "":
        norm = DEFAULT_EMOJI_FILE
        if os.path.isfile(norm):
            ftype, _ = detect_file_type(norm)
            console.print(f"[bold bright_green]✅ DEFAULT FILE LOADED ({ftype.upper()}): {os.path.basename(norm)}[/bold bright_green]")
            sline()
            return norm
        console.print(f"[bold yellow]⚠ DEFAULT NOT FOUND: {norm}[/bold yellow]")
        sline()

    elif raw.lower() == "p":
        if os.path.exists("/data/data/com.termux") and shutil.which("termux-storage-get"):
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
                    console.print(f"[bold bright_green]✅ FILE SELECTED ({ftype.upper()}): {os.path.basename(new_path)}[/bold bright_green]")
                    sline()
                    return new_path
                console.print("[bold yellow]⚠ NO FILE SELECTED IN ANDROID PICKER.[/bold yellow]")
            except Exception as e:
                console.print(f"[bold yellow]⚠ ANDROID PICKER ERROR: {e}[/bold yellow]")
            sline()

    elif raw.lower() == "b":
        chosen = browse_files_in_termux()
        if chosen and os.path.isfile(chosen):
            ftype, _ = detect_file_type(chosen)
            console.print(f"[bold bright_green]✅ FILE SELECTED ({ftype.upper()}): {os.path.basename(chosen)}[/bold bright_green]")
            sline()
            return chosen

    else:
        norm = normalize_android_path(raw)
        if os.path.isfile(norm):
            ftype, _ = detect_file_type(norm)
            console.print(f"[bold bright_green]✅ FILE SELECTED ({ftype.upper()}): {os.path.basename(norm)}[/bold bright_green]")
            sline()
            return norm
        console.print(f"[bold red]❌ FILE NOT FOUND: {norm}[/bold red]")
        sline()

    # Fallback to in-Termux file browser
    console.print("[bold yellow]💡 OPENING IN-TERMUX FILE BROWSER...[/bold yellow]")
    chosen = browse_files_in_termux()
    if chosen and os.path.isfile(chosen):
        ftype, _ = detect_file_type(chosen)
        console.print(f"[bold bright_green]✅ FILE SELECTED ({ftype.upper()}): {os.path.basename(chosen)}[/bold bright_green]")
        sline()
        return chosen

    # Manual path fallback
    while True:
        path = normalize_android_path(console.input("[bold bright_yellow]➤ ENTER FULL FILE PATH: [/bold bright_yellow]"))
        if os.path.isfile(path):
            sline()
            return path
        console.print("[bold red]❌ FILE NOT FOUND. TRY AGAIN.[/bold red]")
        sline()

def load_message_payload():
    path = pick_file_termux("ENTER MESSAGE FILE — SPORTS MODE")
    ftype, _ = detect_file_type(path)

    if ftype == "text":
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                body = f.read().strip()
            console.print("[bold bright_green]✅ TEXT MESSAGE LOADED.[/bold bright_green]")
            sline()
            return body, None, None, None
        except Exception as e:
            console.print(f"[bold red]❌ COULD NOT READ TEXT FILE: {e}[/bold red]")
            sline()
            return "", None, None, None

    mime = mimetypes.guess_type(path)[0]
    if not mime:
        mime = {
            "image": "image/jpeg",
            "video": "video/mp4",
            "audio": "audio/mpeg",
        }.get(ftype, "application/octet-stream")

    console.print(f"[bold bright_green]✅ MEDIA LOADED: {os.path.basename(path)} ({ftype.upper()})[/bold bright_green]")
    sline()
    return "", path, ftype, mime

# ============================================================
# 7. GROUP EXTRACTION (MULTI-SOURCE)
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
# 8. PAIRING & CONNECTION
# ============================================================
async def connect_whatsapp(phone_number=None):
    from pyleys import Devices, SocketConfig, make_wa_client

    console.print(make_panel("[bold bright_cyan]🔗 CONNECTING TO WHATSAPP SERVERS...[/bold bright_cyan]", border_style="bright_blue", title="SOCKET LINK"))
    neon_spinner("CONNECTING TO WHATSAPP", 1.6)

    auth_dir = "./nadeem_auth"
    os.makedirs(auth_dir, exist_ok=True)
    creds_path = os.path.join(auth_dir, "creds.json")
    already_paired = os.path.isfile(creds_path)

    client = await make_wa_client(
        auth_folder=auth_dir,
        config=SocketConfig(
            browser=Devices.mac_os.chrome(),
            country_code="IN",
        ),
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
                console.print("[bold bright_yellow]⏳ REQUESTING PAIRING CODE...[/bold bright_yellow]")
                sline()
                code = await client.request_pairing_code(phone_number)
                if code and str(code).lower() != "none":
                    dline()
                    console.print(make_panel(
                        f"[bold bright_green]✅ YOUR PAIRING CODE[/bold bright_green]\n\n"
                        f"[bold white on blue]    {str(code).upper()}    [/bold white on blue]\n\n"
                        f"[dim]ENTER CODE IN WHATSAPP -> LINKED DEVICES -> LINK WITH PHONE NUMBER[/dim]",
                        border_style="bright_green",
                        title="PAIRING CODE",
                    ))
                    dline()
                    console.print("[bold bright_magenta]⚠ KEEP TERMINAL OPEN UNTIL PAIRING COMPLETES![/bold bright_magenta]")
                    sline()
                else:
                    console.print("[bold red]❌ PAIRING CODE WAS NONE. WAITING FOR RETRY...[/bold red]")
                    sline()
                    code_sent = False
            except Exception as e:
                console.print(f"[bold red]❌ PAIRING REQUEST FAILED: {e}[/bold red]")
                sline()
                code_sent = False

    async def on_update(update):
        conn = getattr(update, "connection", None)
        if conn:
            console.print(f"🔗 CONNECTION STATUS: [bold bright_cyan]{str(conn).upper()}[/bold bright_cyan]")

        if conn == "open":
            if not already_paired:
                console.print("[bold bright_green]🎉 PAIRING SUCCESSFUL! SESSION SAVED.[/bold bright_green]")
            else:
                console.print("[bold bright_green]🎉 CONNECTED (SESSION LOADED)![/bold bright_green]")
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
# 9. SMART GROUP FETCH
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

    console.print("[dim]⏳ WAITING 8 SECONDS FOR STORE SYNC...[/dim]")
    await asyncio.sleep(8)
    for g in extract_groups_from_client(client):
        groups[g["id"]] = g

    return list(groups.values())

# ============================================================
# 10. MESSAGE SENDER (SPORTS MODE)
# ============================================================
def build_caption(header, body, last):
    parts = [p for p in (header, body, last) if p]
    return "\n\n".join(parts)

async def send_payload(client, jid, header, body, media_path, media_type, mime, last, speed):
    full_text = build_caption(header, body, last)
    sline()
    console.print(f"🏆 SPORTS MODE • SENDING TO [bold bright_cyan]{jid}[/bold bright_cyan]...")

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

        console.print(f"[bold bright_green]✅ MESSAGE SENT TO {jid}[/bold bright_green]")
    except Exception as e:
        console.print(f"[bold red]❌ SEND FAILED: {e}[/bold red]")

    sline()
    await asyncio.sleep(speed)

# ============================================================
# 11. MENU + RECONNECT
# ============================================================
async def main_menu(client, live_groups, phone_number, already_paired):
    while True:
        dline()
        console.print(make_panel(
            "[bold bright_cyan]1.[/bold bright_cyan] SEND TO TARGET NUMBER\n"
            "[bold bright_cyan]2.[/bold bright_cyan] SELECT GROUP (SHOW ALL GROUPS)\n"
            "[bold bright_cyan]3.[/bold bright_cyan] RECONNECT / REFRESH SESSION\n"
            "[bold bright_red]0.[/bold bright_red] EXIT",
            border_style="bright_magenta",
            title="MAIN MENU • SPORTS EDITION",
        ))
        sline()
        choice = console.input("[bold bright_green]➤ SELECT OPTION: [/bold bright_green]").strip()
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
                console.print("[bold red]❌ NO GROUPS FOUND.[/bold red]")
                console.print("[dim]💡 TIP: WAIT A FEW SECONDS AND TRY AGAIN, OR SEND A MSG IN ANY GROUP.[/dim]")
                sline()
                continue

            rows = [(str(i), g["name"][:24], g["id"][:28]) for i, g in enumerate(groups, 1)]
            console.print(make_table("YOUR WHATSAPP GROUPS", [("#", "dim"), ("GROUP NAME", "bright_cyan"), ("GROUP UID", "bright_green")], rows))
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
                    console.print("[bold red]❌ INVALID SELECTION. TRY AGAIN.[/bold red]")
                    sline()

            console.print(f"[bold bright_green]✅ GROUP SELECTED: {selected['name']}[/bold bright_green]")
            console.print(f"[bold bright_cyan]🆔 UID: {selected['id']}[/bold bright_cyan]")
            sline()

            header = ask_header_name()
            body, media_path, media_type, mime = load_message_payload()
            speed = ask_speed()
            last = ask_last_name()
            await send_payload(client, selected["id"], header, body, media_path, media_type, mime, last, speed)

        elif choice == "3":
            console.print("[bold bright_yellow]🔄 RECONNECTING TO WHATSAPP...[/bold bright_yellow]")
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
                    console.print("[bold bright_green]✅ RECONNECTED SUCCESSFULLY![/bold bright_green]")
                else:
                    console.print("[bold red]❌ RECONNECT FAILED.[/bold red]")
            except Exception as e:
                console.print(f"[bold red]❌ RECONNECT ERROR: {e}[/bold red]")
            sline()

        elif choice == "0":
            console.print("[bold bright_yellow]👋 EXITING... GOODBYE NADEEM![/bold bright_yellow]")
            dline()
            break

        else:
            console.print("[bold red]❌ INVALID OPTION. CHOOSE 0, 1, 2, OR 3.[/bold red]")
            sline()

# ============================================================
# 12. MAIN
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
        console.print("[bold bright_green]✅ SAVED SESSION FOUND! CONNECTING WITHOUT PAIRING CODE...[/bold bright_green]")
        sline()

    client, live_groups = await connect_whatsapp(phone)
    if not client:
        console.print("[bold red]❌ COULD NOT CONNECT TO WHATSAPP.[/bold red]")
        return

    console.print("[bold bright_green]✅ CONNECTED! OPENING MAIN MENU...[/bold bright_green]")
    dline()

    try:
        await main_menu(client, live_groups, phone, already_paired)
    except KeyboardInterrupt:
        console.print("\n[bold red]⏹ STOPPED BY USER.[/bold red]")
    except Exception as e:
        console.print(f"[bold red]❌ ERROR: {e}[/bold red]")

if __name__ == "__main__":
    asyncio.run(main())
