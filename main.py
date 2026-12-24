#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER — UPDATED EDITION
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
        sys.stdout.write(f"\033[{n}F\033[J")
        sys.stdout.flush()
    except Exception:
        pass

def clear_screen_clean():
    os.system("clear")

# ============================================================
# 3. LOGO
# ============================================================
NADEEM_LOGO = [
    r" _          _______       ______   _______       _______    _______ ",
    r"( (    /|  (  ___  )     (  __  \ (  ____ \     (  ____ \  (       )",
    r"|  \  ( |  | (   ) |     | (  \  )| (    \/     | (    \/  | () () |",
    r"|   \ | |  | (___) |     | |   ) || (__         | (__      | || || |",
    r"| (\ \) |  |  ___  |     | |   | ||  __)        |  __)     | |(_)| |",
    r"| | \   |  | (   ) |     | |   ) || (           | (        | |   | |",
    r"| )  \  |  | )   ( |     | (__/  )| (____/\     | (____/\  | )   ( |",
    r"|/    )_)  |/     \|     (______/ (_______/     (_______/  |/     \|",
]

RAINBOW = [
    Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN,
    Fore.BLUE, Fore.MAGENTA, Fore.LIGHTRED_EX, Fore.LIGHTCYAN_EX,
]

def show_logo():
    clear_screen_clean()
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
# 6. FILE PICKER — SIRF FILENAME SHOWN, NO TABLE BOX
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

def browse_files_silent(start_dir=None):
    """Silent file finder without printing a table box."""
    candidates = [start_dir, "/storage/emulated/0",
                  os.path.expanduser("~/storage/downloads"), "/sdcard/Download",
                  os.path.expanduser("~")]
    cur = next((c for c in candidates if c and os.path.isdir(c)), os.getcwd())
    try:
        for fn in sorted(os.listdir(cur)):
            full = os.path.join(cur, fn)
            if os.path.isfile(full) and not fn.startswith("."):
                return full
    except Exception:
        pass
    return None

def _android_picker():
    if not (os.path.exists("/data/data/com.termux") and shutil.which("termux-storage-get")):
        return None
    temp_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}.bin")
    try:
        proc = subprocess.run(["termux-storage-get", temp_path], timeout=180)
        if proc.returncode == 0 and os.path.isfile(temp_path) and os.path.getsize(temp_path) > 0:
            _, ext = detect_file_type(temp_path)
            new_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}{ext}")
            try:
                os.rename(temp_path, new_path)
            except Exception:
                new_path = temp_path
            return new_path
    except Exception:
        pass
    return None

def pick_file_termux(desc="ENTER MESSAGE FILE"):
    """Select hone par sirf file name dikhata hai."""
    while True:
        console.print(f"[bold bright_yellow]📂 {desc.upper()}[/bold bright_yellow]")
        console.print(f"[dim bright_cyan]DEFAULT: {DEFAULT_EMOJI_FILE}[/dim bright_cyan]")
        raw = console.input("[bold bright_green]➤ FILE (ENTER=DEFAULT, P=PICKER, B=AUTO): [/bold bright_green]").strip()

        path = None
        if raw == "":
            if os.path.isfile(DEFAULT_EMOJI_FILE):
                path = DEFAULT_EMOJI_FILE
        elif raw.lower() == "p":
            path = _android_picker()
        elif raw.lower() == "b":
            path = browse_files_silent()
        else:
            norm = normalize_android_path(raw)
            if os.path.isfile(norm):
                path = norm

        clear_last_lines(3)
        if path and os.path.isfile(path):
            console.print(f"[bold bright_green]✅ FILE:[/bold bright_green] [bright_white]{os.path.basename(path)}[/bright_white]")
            return path

        console.print("[bold bright_red]❌ FILE NOT FOUND. TRY AGAIN.[/bold bright_red]")

def load_message_payload():
    path = pick_file_termux("ENTER MESSAGE FILE")
    ftype, _ = detect_file_type(path)

    if ftype == "text":
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            lines = [l.strip() for l in content.splitlines() if l.strip()]
            if not lines:
                lines = [content.strip()] if content.strip() else ["(EMPTY FILE)"]
            sline()
            return {'lines': lines, 'body': '', 'path': None, 'type': 'text',
                    'mime': None, 'filename': os.path.basename(path)}
        except Exception as e:
            console.print(f"[bold bright_red]❌ CANNOT READ TEXT: {e}[/bold bright_red]")
            return {'lines': [], 'body': '', 'path': None, 'type': None, 'mime': None, 'filename': None}

    mime = mimetypes.guess_type(path)[0]
    if not mime:
        mime = {"image": "image/jpeg", "video": "video/mp4", "audio": "audio/mpeg"}.get(ftype, "application/octet-stream")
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
# 8. PAIRING & CONNECTION (CLEAN AFTER CONNECT)
# ============================================================
async def connect_whatsapp(phone_number=None):
    from pyleys import Devices, SocketConfig, make_wa_client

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
    pairing_lines_printed = 0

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
        nonlocal code_sent, pairing_lines_printed
        async with code_lock:
            if code_sent or already_paired or not phone_number:
                return
            code_sent = True
            try:
                code = await client.request_pairing_code(phone_number)
                if code and str(code).lower() != "none":
                    console.print(f"[bold bright_green]PAIRING CODE:[/bold bright_green] [bold white on blue] {str(code).upper()} [/bold white on blue]")
                    pairing_lines_printed = 1
                else:
                    code_sent = False
            except Exception as e:
                console.print(f"[bold red]❌ PAIRING FAILED: {e}[/bold red]")
                code_sent = False

    async def on_update(update):
        conn = getattr(update, "connection", None)
        if conn == "open":
            if pairing_lines_printed:
                clear_last_lines(pairing_lines_printed)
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

    await asyncio.sleep(4)
    clear_screen_clean()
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
                except Exception:
                    pass
    for g in extract_groups_from_client(client):
        groups[g["id"]] = g
    if groups:
        return list(groups.values())
    await asyncio.sleep(6)
    for g in extract_groups_from_client(client):
        groups[g["id"]] = g
    return list(groups.values())

# ============================================================
# 10. CORE SEND — HEADER + LAST EK HI LINE MEIN
# ============================================================
def build_caption(header, body, last):
    header_last_line = " ".join(p for p in (header, last) if p).strip()
    if body and header_last_line:
        return f"{header_last_line}\n{body}"
    return header_last_line or body or ""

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
# 11. INFINITE CYCLING SEND LOOP (KHATAM HONE PAR FIR SE SHURU)
# ============================================================
async def send_payload_loop(client, jid, target_name, header, payload, last, speed):
    lines = payload.get('lines', [])
    total_lines = len(lines)
    count = 0
    sent = 0
    failed = 0

    header_last_line = " ".join(p for p in (header, last) if p).strip()
    console.print(f"[bold bright_cyan]HEADER / LAST:[/bold bright_cyan] [bright_white]{header_last_line or '(none)'}[/bright_white]")
    console.print("[bold bright_yellow]⏹ CTRL+C TO STOP[/bold bright_yellow]")
    sline()

    try:
        while True:
            count += 1
            if total_lines > 0:
                current_body = lines[(count - 1) % total_lines]
                line_num = ((count - 1) % total_lines) + 1
            else:
                current_body = ""
                line_num = 1

            full_text = build_caption(header, current_body, last)
            console.print(f"[bold bright_yellow]📤 SENDING #{count} (LINE {line_num}/{max(total_lines,1)}) → {target_name}[/bold bright_yellow]")

            ok = await send_message_raw(
                client, jid, full_text,
                payload.get('path'), payload.get('type'), payload.get('mime')
            )
            if ok:
                sent += 1
                console.print(f"[bold bright_green]✅ DELIVERED #{count}[/bold bright_green]")
            else:
                failed += 1
                console.print(f"[bold bright_red]❌ FAILED #{count}[/bold bright_red]")

            if speed > 0:
                await asyncio.sleep(speed)
    except (KeyboardInterrupt, asyncio.CancelledError):
        print()
        console.print(f"[bold bright_yellow]⏹ STOPPED | SENT: {sent} | FAILED: {failed} | TOTAL: {count}[/bold bright_yellow]")
        sline()

# ============================================================
# 12. MAIN MENU — SIRF 2 OPTIONS
# ============================================================
async def main_menu(client, live_groups):
    while True:
        dline()
        console.print(make_menu_panel(
            "[bold bright_cyan]1.[/bold bright_cyan] SEND TO TARGET NUMBER\n"
            "[bold bright_cyan]2.[/bold bright_cyan] SELECT GROUP",
            border_style="bright_magenta", title="MAIN MENU"))
        sline()
        choice = console.input("[bold bright_green]➤ SELECT OPTION (1-2): [/bold bright_green]").strip()
        sline()

        if choice == "1":
            target = ask_target_number()
            header = ask_header_name()
            last = ask_last_name()
            payload = load_message_payload()
            speed = ask_speed()
            jid = f"{target}@s.whatsapp.net"
            await send_payload_loop(client, jid, target, header, payload, last, speed)

        elif choice == "2":
            neon_spinner("LOADING GROUPS", 1.0)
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

            header = ask_header_name()
            last = ask_last_name()
            payload = load_message_payload()
            speed = ask_speed()
            await send_payload_loop(client, selected["id"], selected["name"], header, payload, last, speed)

        else:
            console.print("[bold bright_red]❌ INVALID OPTION. CHOOSE 1 OR 2.[/bold bright_red]")
            sline()

# ============================================================
# 13. MAIN
# ============================================================
async def main():
    show_logo()
    loading_bar("INITIALIZING NADEEM SYSTEM", 0.7)

    auth_dir = "./nadeem_auth"
    creds_path = os.path.join(auth_dir, "creds.json")
    already_paired = os.path.isfile(creds_path)

    phone = None if already_paired else get_phone()
    client, live_groups = await connect_whatsapp(phone)
    if not client:
        console.print("[bold bright_red]❌ COULD NOT CONNECT.[/bold bright_red]")
        return

    try:
        await main_menu(client, live_groups)
    except KeyboardInterrupt:
        console.print("\n[bold bright_red]⏹ STOPPED BY USER.[/bold bright_red]")
    except Exception as e:
        console.print(f"[bold bright_red]❌ ERROR: {e}[/bold bright_red]")

if __name__ == "__main__":
    asyncio.run(main())
