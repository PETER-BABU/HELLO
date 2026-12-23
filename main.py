#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER TOOL — STYLISH FINAL EDITION
AUTO-LOAD DEFAULT FILE + FANCY UI + ANDROID PICKER + RECONNECT
"""

import subprocess, sys, os, time, asyncio, mimetypes, shutil, glob

# ============================================================
# 0. CONFIG — DEFAULT FILE PATH
# ============================================================
DEFAULT_MSG_FILE = "storage/emulated/0/TESTING EMOJI FILE.txt"
ALT_MSG_PATHS = [
    "/sdcard/TESTING EMOJI FILE.txt",
    "/storage/emulated/0/TESTING EMOJI FILE.txt",
    os.path.expanduser("~/storage/shared/TESTING EMOJI FILE.txt"),
    os.path.expanduser("~/TESTING EMOJI FILE.txt"),
]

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
from rich.live import Live
from rich.layout import Layout
from rich.box import ROUNDED, HEAVY, DOUBLE, SIMPLE, MINIMAL
from colorama import Fore, Style, init

init(autoreset=True)

try:
    TERM_W = shutil.get_terminal_size((54, 24)).columns
except Exception:
    TERM_W = 54

BOX_WIDTH = max(40, min(TERM_W - 2, 66))
console = Console(width=TERM_W)

LINE = "─" * BOX_WIDTH
DLINE = "═" * BOX_WIDTH
STARLINE = "✦ " * (BOX_WIDTH // 2)

def sline():
    console.print(f"[dim cyan]{LINE}[/dim cyan]")

def dline():
    console.print(f"[bold magenta]{DLINE}[/bold magenta]")

def starline():
    console.print(f"[bold yellow]{STARLINE}[/bold yellow]")

def gradient_text(txt):
    """Color each character along a neon gradient."""
    colors = ["#FF00FF", "#FF1493", "#FF4500", "#FFD700",
              "#00FF7F", "#00FFFF", "#1E90FF", "#8A2BE2", "#FF00FF"]
    out = Text()
    for i, ch in enumerate(txt):
        out.append(ch, style=f"bold {colors[i % len(colors)]}")
    return out

def typewriter(text, style="bold cyan", speed=0.018, center=True):
    """Fancy typewriter effect."""
    pad = " " * max(0, (TERM_W - len(text)) // 2) if center else ""
    sys.stdout.write(pad)
    for ch in text:
        sys.stdout.write(f"\033[{style_to_ansi(style)}m{ch}\033[0m")
        sys.stdout.flush()
        time.sleep(speed)
    print()

def style_to_ansi(style):
    return "1;36"  # bright cyan bold

def make_panel(content, border_style="cyan", title=None, box=HEAVY, padding=(1, 2)):
    return Panel(content, border_style=border_style, width=BOX_WIDTH,
                 padding=padding, expand=False, box=box, title=title, title_align="center")

def make_table(title, columns, rows, box=HEAVY):
    table = Table(title=title, show_header=True, header_style="bold magenta",
                  width=BOX_WIDTH, expand=False, box=box, title_style="bold yellow")
    for col_name, style in columns:
        table.add_column(col_name, style=style, overflow="fold")
    for row in rows:
        table.add_row(*row)
    return table

# ============================================================
# 3. NADEEM RAINBOW LOGO + STYLISH HEADER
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

def show_logo():
    os.system("clear")
    print()
    for line, color in zip(NADEEM_LOGO, RAINBOW):
        pad = " " * max(0, (TERM_W - len(line)) // 2)
        sys.stdout.write(pad)
        for ch in line:
            sys.stdout.write(color + Style.BRIGHT + ch + Style.RESET_ALL)
            sys.stdout.flush()
            time.sleep(0.0006)
        print()
    print()
    starline()
    console.print(Align.center(gradient_text("⚡  WHATSAPP PAIRING TOOL  ⚡")))
    console.print(Align.center(Text("POWERED BY NADEEM", style="dim italic")))
    console.print(Align.center(Text("✦ STYLISH EDITION ✦", style="bold yellow")))
    starline()
    print()
    time.sleep(0.25)

# ============================================================
# 4. ANIMATIONS
# ============================================================
def loading_bar(msg, dur=1.2):
    msg = msg.upper()
    with Progress(SpinnerColumn(style="bold magenta"),
                  TextColumn("[progress.description]{task.description}"),
                  BarColumn(complete_style="green", finished_style="bold green"),
                  TimeElapsedColumn(), transient=True, console=console) as prog:
        prog.add_task(f"[cyan]{msg}", total=None)
        time.sleep(dur)
    console.print(f"  ✅ {msg} COMPLETE.", style="bold green")
    sline()

def neon_spinner(msg, dur=1.5):
    msg = msg.upper()
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    colors = [Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN, Fore.MAGENTA]
    end = time.time() + dur
    i = 0
    while time.time() < end:
        c = colors[i % len(colors)]
        sys.stdout.write(f"\r{c}{frames[i % len(frames)]}{Style.RESET_ALL} {msg}  ")
        sys.stdout.flush()
        i += 1
        time.sleep(0.07)
    sys.stdout.write("\r" + " " * (len(msg) + 12) + "\r")
    console.print(f"  ✅ {msg} DONE.", style="bold green")
    sline()

def neon_border_banner(text):
    """Fancy animated banner."""
    starline()
    console.print(Align.center(gradient_text(text)))
    starline()

# ============================================================
# 5. INPUT HELPERS
# ============================================================
def get_phone():
    console.print(make_panel(
        "[bold yellow]📱 ENTER YOUR WHATSAPP NUMBER[/bold yellow]\n\n"
        "[dim]FORMAT  ➤  COUNTRY CODE + NUMBER[/dim]\n"
        "[dim]EXAMPLE ➤  919876543210[/dim]",
        border_style="yellow", title="STEP 1 · PHONE"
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
# 6. SMART FILE PICKER (DEFAULT FILE FIRST!)
# ============================================================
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

def find_default_msg_file():
    """Check the default hardcoded path and its alternatives."""
    for p in [DEFAULT_MSG_FILE] + ALT_MSG_PATHS:
        if os.path.isfile(p):
            return p
    return None

def browse_files_in_termux(start_dir=None):
    candidates = [
        start_dir,
        os.path.expanduser("~/storage/downloads"),
        "/sdcard/Download",
        "/sdcard/WhatsApp/Media/WhatsApp Images",
        "/sdcard/WhatsApp/Media/WhatsApp Documents",
        "/sdcard/Pictures",
        "/sdcard/Movies",
        os.path.expanduser("~"),
    ]
    cur = None
    for c in candidates:
        if c and os.path.isdir(c):
            cur = c
            break
    if not cur:
        cur = os.getcwd()

    while True:
        sline()
        console.print(f"[bold cyan]📂 BROWSER: {cur}[/bold cyan]")
        try:
            entries = sorted(os.listdir(cur))
        except Exception:
            entries = []

        dirs = [e for e in entries if os.path.isdir(os.path.join(cur, e)) and not e.startswith(".")]
        files = [e for e in entries if os.path.isfile(os.path.join(cur, e)) and not e.startswith(".")]

        rows = []
        items = []
        if cur != "/":
            rows.append(("0", "..", "⬆ UP / PARENT FOLDER"))
            items.append(("dir", os.path.dirname(cur)))
        for d in dirs[:30]:
            rows.append((str(len(items)), d[:28], "📁 FOLDER"))
            items.append(("dir", os.path.join(cur, d)))
        for fn in files[:40]:
            full = os.path.join(cur, fn)
            sz = os.path.getsize(full)
            rows.append((str(len(items)), fn[:28], f"{sz//1024} KB"))
            items.append(("file", full))

        if not rows:
            console.print("[yellow]⚠ FOLDER IS EMPTY.[/yellow]")
            sline()
            nxt = console.input("[bold yellow]➤ ENTER DIRECTORY PATH (OR 'q' TO CANCEL): [/bold yellow]").strip()
            if nxt.lower() == "q":
                return None
            if os.path.isdir(nxt):
                cur = nxt
            continue

        console.print(make_table("SELECT FILE / MEDIA", [("#", "dim"), ("NAME", "cyan"), ("TYPE/SIZE", "green")], rows))
        sline()
        sel = console.input("[bold green]➤ SELECT # (OR 'q' TO CANCEL): [/bold green]").strip()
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

def pick_file_termux(desc="SELECT MESSAGE FILE (.TXT) OR MEDIA", auto_default=True):
    console.print(f"[bold yellow]📂 {desc.upper()}[/bold yellow]")
    sline()

    # ⭐ STEP 1: AUTO-LOAD DEFAULT HARDCODED FILE
    if auto_default:
        default_path = find_default_msg_file()
        if default_path:
            ftype, _ = detect_file_type(default_path)
            console.print(make_panel(
                f"[bold green]✅ DEFAULT FILE AUTO-LOADED[/bold green]\n\n"
                f"[cyan]PATH:[/cyan]  [yellow]{default_path}[/yellow]\n"
                f"[cyan]TYPE:[/cyan]  [magenta]{ftype.upper()}[/magenta]",
                border_style="green", title="AUTO · FILE"
            ))
            sline()
            return default_path
        else:
            console.print("[yellow]⚠ DEFAULT FILE NOT FOUND AT:[/yellow]")
            console.print(f"[dim]   {DEFAULT_MSG_FILE}[/dim]")
            console.print("[yellow]💡 FALLING BACK TO PICKER...[/yellow]")
            sline()

    # ⭐ STEP 2: Android native picker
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
                console.print(f"[green]✅ FILE SELECTED ({ftype.upper()}): {os.path.basename(new_path)}[/green]")
                sline()
                return new_path
            else:
                console.print("[yellow]⚠ NO FILE SELECTED IN ANDROID PICKER.[/yellow]")
        except Exception as e:
            console.print(f"[yellow]⚠ ANDROID PICKER ERROR: {e}[/yellow]")

    # ⭐ STEP 3: In-Termux browser
    console.print("[yellow]💡 OPENING IN-TERMUX FILE BROWSER...[/yellow]")
    chosen = browse_files_in_termux()
    if chosen and os.path.isfile(chosen):
        ftype, _ = detect_file_type(chosen)
        console.print(f"[green]✅ FILE SELECTED ({ftype.upper()}): {os.path.basename(chosen)}[/green]")
        sline()
        return chosen

    # ⭐ STEP 4: Manual path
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
            preview = body[:80].replace("\n", " ") + ("..." if len(body) > 80 else "")
            console.print(make_panel(
                f"[bold green]✅ TEXT MESSAGE LOADED[/bold green]\n\n"
                f"[cyan]CHARS:[/cyan]   [yellow]{len(body)}[/yellow]\n"
                f"[cyan]PREVIEW:[/cyan] [dim]{preview}[/dim]",
                border_style="green", title="MESSAGE · LOADED"
            ))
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

    console.print(make_panel(
        f"[bold green]✅ MEDIA LOADED[/bold green]\n\n"
        f"[cyan]FILE:[/cyan] {os.path.basename(path)}\n"
        f"[cyan]TYPE:[/cyan] [magenta]{ftype.upper()}[/magenta]\n"
        f"[cyan]MIME:[/cyan] [dim]{mime}[/dim]",
        border_style="green", title="MEDIA · LOADED"
    ))
    sline()
    return "", path, ftype, mime

# ============================================================
# 7. GROUP EXTRACTION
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
        if obj is None: return
        if isinstance(obj, dict):
            if any(k in obj for k in ("id", "jid", "subject", "name")):
                gid, gname = parse_group_obj(obj, fallback_id)
                if gid: groups[gid] = {"id": gid, "name": gname}
            else:
                for k, v in obj.items():
                    gid, gname = parse_group_obj(v, fallback_id=k)
                    if gid: groups[gid] = {"id": gid, "name": gname}
        elif isinstance(obj, (list, tuple, set)):
            for item in obj: add_raw(item)
        else:
            gid, gname = parse_group_obj(obj, fallback_id=fallback_id)
            if gid: groups[gid] = {"id": gid, "name": gname}

    for attr in ["groups", "chats", "store", "metadata", "contacts", "state"]:
        try:
            val = getattr(client, attr, None)
            if val is not None:
                add_raw(val)
                if not isinstance(val, (dict, list, str, bytes)):
                    for sub in dir(val):
                        if any(w in sub.lower() for w in ("group", "chat", "contact")):
                            try: add_raw(getattr(val, sub, None))
                            except Exception: pass
                elif isinstance(val, dict):
                    for sub in ["chats", "groups", "contacts"]:
                        if sub in val: add_raw(val[sub])
        except Exception:
            pass
    return list(groups.values())

# ============================================================
# 8. PAIRING & CONNECTION
# ============================================================
async def connect_whatsapp(phone_number=None):
    from pyleys import Devices, SocketConfig, make_wa_client

    console.print(make_panel(
        "[bold cyan]🔗 CONNECTING TO WHATSAPP SERVERS...[/bold cyan]\n"
        "[dim]PLEASE WAIT — SYNCING SESSION...[/dim]",
        border_style="blue", title="LINK · START"
    ))
    neon_spinner("CONNECTING TO WHATSAPP", 1.8)

    auth_dir = "./nadeem_auth"
    os.makedirs(auth_dir, exist_ok=True)
    creds_path = os.path.join(auth_dir, "creds.json")
    already_paired = os.path.isfile(creds_path)

    client = await make_wa_client(
        auth_folder=auth_dir,
        config=SocketConfig(browser=Devices.mac_os.chrome(), country_code="IN")
    )

    paired = asyncio.Event()
    live_groups = {}
    code_lock = asyncio.Lock()
    code_sent = False

    def add_live_groups(items):
        if not items: return
        if isinstance(items, dict): items = list(items.values())
        for g in items:
            gid, gname = parse_group_obj(g)
            if gid: live_groups[gid] = {"id": gid, "name": gname}

    for ev_name in ["groups.upsert", "groups.update", "groups.replace", "chats.set", "chats.upsert", "messaging-history.set"]:
        try: client.on(ev_name, lambda data: add_live_groups(data))
        except Exception: pass

    async def request_code_once():
        nonlocal code_sent
        async with code_lock:
            if code_sent or already_paired or not phone_number: return
            code_sent = True
            try:
                console.print("[bold yellow]⏳ REQUESTING PAIRING CODE...[/bold yellow]")
                sline()
                code = await client.request_pairing_code(phone_number)
                if code and str(code).lower() != "none":
                    dline()
                    console.print(make_panel(
                        f"[bold green]✅ YOUR PAIRING CODE[/bold green]\n\n"
                        f"[bold white on blue]    {str(code).upper()}    [/bold white on blue]\n\n"
                        f"[dim]WHATSAPP ➤ LINKED DEVICES ➤ LINK WITH PHONE NUMBER[/dim]",
                        border_style="green", title="CODE · ENTER IN WHATSAPP"
                    ))
                    dline()
                    console.print("[bold magenta]⚠ KEEP TERMINAL OPEN UNTIL PAIRING COMPLETES![/bold magenta]")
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

    try: client.on("connection.update", on_update)
    except Exception: pass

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
                                if gid: groups[gid] = {"id": gid, "name": gname}
                        elif isinstance(res, list):
                            for v in res:
                                gid, gname = parse_group_obj(v)
                                if gid: groups[gid] = {"id": gid, "name": gname}
                        if groups: return list(groups.values())
                except Exception as e:
                    console.print(f"[dim]⚠ {attr.upper()} FAILED: {e}[/dim]")

    stored = extract_groups_from_client(client)
    for g in stored: groups[g["id"]] = g
    if groups: return list(groups.values())

    console.print("[dim]⏳ WAITING 8 SECONDS FOR STORE SYNC...[/dim]")
    await asyncio.sleep(8)
    stored = extract_groups_from_client(client)
    for g in stored: groups[g["id"]] = g
    return list(groups.values())

# ============================================================
# 10. MESSAGE SENDER
# ============================================================
def build_caption(header, body, last):
    parts = []
    if header: parts.append(header)
    if body: parts.append(body)
    if last: parts.append(last)
    return "\n\n".join(parts)

async def send_payload(client, jid, header, body, media_path, media_type, mime, last, speed):
    full_text = build_caption(header, body, last)
    sline()
    console.print(f"📤 SENDING TO [cyan]{jid}[/cyan]...")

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
# 11. MENU
# ============================================================
async def main_menu(client, live_groups, phone_number, already_paired):
    while True:
        dline()
        console.print(make_panel(
            "[bold cyan]        ✦  MAIN MENU  ✦[/bold cyan]\n\n"
            "[bold white]  1.[/bold white]  📱 SEND TO TARGET NUMBER\n"
            "[bold white]  2.[/bold white]  👥 SELECT GROUP (SHOW ALL)\n"
            "[bold white]  3.[/bold white]  🔄 RECONNECT / REFRESH\n"
            "[bold white]  0.[/bold white]  🚪 EXIT",
            border_style="blue", title="MENU · NADEEM"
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
                console.print("[dim]💡 TIP: WAIT A FEW SECONDS AND TRY AGAIN.[/dim]")
                sline()
                continue

            rows = []
            for i, g in enumerate(groups, 1):
                rows.append((str(i), g["name"][:24], g["id"][:28]))
            console.print(make_table("YOUR WHATSAPP GROUPS",
                                     [("#", "dim"), ("GROUP NAME", "cyan"), ("GROUP UID", "green")], rows))
            sline()

            selected = None
            while not selected:
                sel = console.input("[bold green]➤ SELECT GROUP # OR UID: [/bold green]").strip()
                sline()
                if sel.isdigit():
                    idx = int(sel)
                    if 1 <= idx <= len(groups):
                        selected = groups[idx - 1]; break
                for g in groups:
                    if sel == g["id"] or sel in g["id"]:
                        selected = g; break
                if not selected:
                    console.print("[red]❌ INVALID SELECTION. TRY AGAIN.[/red]")
                    sline()

            console.print(f"[green]✅ GROUP: {selected['name']}[/green]")
            console.print(f"[green]🆔 UID:   {selected['id']}[/green]")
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
                    try: await client.end()
                    except Exception: pass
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
            console.print("[bold yellow]👋 EXITING... GOODBYE NADEEM![/bold yellow]")
            dline()
            break

        else:
            console.print("[red]❌ INVALID OPTION. CHOOSE 0, 1, 2, OR 3.[/red]")
            sline()

# ============================================================
# 12. MAIN
# ============================================================
async def main():
    show_logo()
    loading_bar("INITIALIZING NADEEM SYSTEM", 1.0)
    loading_bar("PREPARING WHATSAPP CONNECTION", 1.0)

    # ⭐ SHOW DEFAULT FILE STATUS
    default_path = find_default_msg_file()
    if default_path:
        console.print(make_panel(
            f"[bold green]📄 DEFAULT MESSAGE FILE DETECTED[/bold green]\n\n"
            f"[cyan]PATH:[/cyan] [yellow]{default_path}[/yellow]\n"
            f"[dim]THIS FILE WILL BE AUTO-LOADED WHEN SENDING.[/dim]",
            border_style="green", title="AUTO · DEFAULT FILE"
        ))
    else:
        console.print(make_panel(
            f"[bold red]⚠ DEFAULT MESSAGE FILE NOT FOUND[/bold red]\n\n"
            f"[dim]EXPECTED:[/dim] {DEFAULT_MSG_FILE}\n"
            f"[yellow]WILL FALL BACK TO FILE PICKER.[/yellow]",
            border_style="red", title="AUTO · DEFAULT FILE"
        ))
    sline()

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
