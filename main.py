#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER — DOCUMENTS FOLDER EDITION
- Opens /sdcard/Documents directly and shows ALL files inside
- Lets user select any file by number and returns to Termux automatically
- Fixed group fetch (fetch_all_groups), single pairing code, reconnect, all CAPS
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
        if not os.path.exists("/data/data/com.termux/files/home/storage"):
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
# 2. IMPORTS & UI
# ============================================================
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from colorama import Fore, Style, init

init(autoreset=True)

TERM_W = shutil.get_terminal_size((58, 24)).columns
BOX_WIDTH = max(42, min(TERM_W - 2, 60))
console = Console(width=TERM_W)

LINE = "─" * BOX_WIDTH
DLINE = "═" * BOX_WIDTH

def sline():
    console.print(f"[dim cyan]{LINE}[/dim cyan]")

def dline():
    console.print(f"[bold magenta]{DLINE}[/bold magenta]")

def make_panel(content, border_style="cyan"):
    return Panel(content, border_style=border_style, width=BOX_WIDTH, padding=(1, 1), expand=False)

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
RAINBOW = [Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN,
           Fore.BLUE, Fore.MAGENTA, Fore.LIGHTRED_EX, Fore.LIGHTCYAN_EX]

def show_logo():
    os.system("clear")
    print()
    for line, color in zip(NADEEM_LOGO, RAINBOW):
        for ch in line:
            sys.stdout.write(color + Style.BRIGHT + ch + Style.RESET_ALL)
            sys.stdout.flush()
            time.sleep(0.0008)
        print()
    print()
    console.print(Align.center(Text("⚡ WHATSAPP PAIRING TOOL ⚡", style="bold magenta")))
    console.print(Align.center(Text("POWERED BY NADEEM", style="dim italic")))
    dline()
    print()
    time.sleep(0.3)

# ============================================================
# 4. ANIMATIONS
# ============================================================
def loading_bar(msg, dur=1.1):
    msg = msg.upper()
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
                  BarColumn(), TimeElapsedColumn(), transient=True, console=console) as prog:
        prog.add_task(f"[cyan]{msg}", total=None)
        time.sleep(dur)
    console.print(f"✅ {msg} COMPLETE.", style="bold green")
    sline()

def neon_spinner(msg, dur=1.4):
    msg = msg.upper()
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end = time.time() + dur
    i = 0
    while time.time() < end:
        sys.stdout.write(f"\r{Fore.CYAN}{frames[i % len(frames)]}{Style.RESET_ALL} {msg}")
        sys.stdout.flush()
        i += 1
        time.sleep(0.08)
    sys.stdout.write("\r" + " " * (len(msg) + 10) + "\r")
    console.print(f"✅ {msg} DONE.", style="bold green")
    sline()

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
# 6. DOCUMENTS FOLDER BROWSER (SHOWS ALL FILES)
# ============================================================
def get_documents_dir():
    """Find the best existing Documents directory on Android/Termux."""
    candidates = [
        "/sdcard/Documents",
        "/storage/emulated/0/Documents",
        os.path.expanduser("~/storage/shared/Documents"),
        os.path.expanduser("~/storage/documents"),
        os.path.expanduser("~/Documents"),
    ]
    for c in candidates:
        if os.path.isdir(c):
            return c
    # If not found, create/fallback to /sdcard if exists
    for c in ["/sdcard", "/storage/emulated/0", os.path.expanduser("~")]:
        if os.path.isdir(c):
            return c
    return os.getcwd()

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
    if ext in [".txt", ".text", ".csv", ".log", ".json"]:
        return "text", ext

    # Check if text-like
    try:
        with open(path, "r", encoding="utf-8") as f:
            sample = f.read(4096)
        if sample and sum(1 for c in sample if c.isprintable() or c in "\n\r\t") / len(sample) > 0.85:
            return "text", ".txt"
    except Exception:
        pass

    return "document", ext or ".bin"

def browse_documents():
    """
    Directly opens Documents folder and shows ALL files inside.
    Allows subfolder navigation if any, and returns selected file path.
    """
    cur = get_documents_dir()
    history = []

    while True:
        sline()
        console.print(f"[bold cyan]📂 DOCUMENTS FOLDER: {cur}[/bold cyan]")
        sline()

        try:
            entries = sorted(os.listdir(cur))
        except Exception as e:
            console.print(f"[red]❌ CANNOT OPEN DOCUMENTS: {e}[/red]")
            sline()
            return None

        dirs = []
        files = []
        for e in entries:
            if e.startswith("."):
                continue
            full = os.path.join(cur, e)
            if os.path.isdir(full):
                dirs.append((e, full))
            elif os.path.isfile(full):
                files.append((e, full))

        items = []
        if history:
            console.print(f"[yellow]0.[/yellow] 📁 ..  [dim](GO BACK)[/dim]")
            items.append(("dir_back", history[-1]))

        for dname, dfull in dirs:
            idx = len(items)
            console.print(f"[cyan]{idx}.[/cyan] 📁 {dname.upper()}")
            items.append(("dir", dfull))

        for fname, ffull in files:
            idx = len(items)
            ftype, _ = detect_file_type(ffull)
            try:
                sz = os.path.getsize(ffull) // 1024
            except Exception:
                sz = 0
            console.print(f"[green]{idx}.[/green] 📄 {fname}  [dim]({ftype.upper()}, {sz} KB)[/dim]")
            items.append(("file", ffull))

        if not items:
            console.print("[yellow]⚠ DOCUMENTS FOLDER IS EMPTY.[/yellow]")
            console.print("[dim]💡 PUT YOUR .TXT / MEDIA FILE IN PHONE'S DOCUMENTS FOLDER AND PRESS 'R' TO REFRESH.[/dim]")

        sline()
        console.print("[dim]➤ ENTER NUMBER TO SELECT | 'R' REFRESH | 'Q' CANCEL[/dim]")
        sline()

        sel = console.input("[bold green]➤ CHOOSE: [/bold green]").strip()
        sline()

        if sel.lower() == "q":
            return None
        if sel.lower() == "r":
            continue

        if sel.isdigit():
            idx = int(sel)
            if 0 <= idx < len(items):
                kind, path = items[idx]
                if kind == "dir_back":
                    history.pop()
                    cur = path
                elif kind == "dir":
                    history.append(cur)
                    cur = path
                elif kind == "file":
                    return path
            else:
                console.print("[red]❌ INVALID NUMBER.[/red]")
        else:
            console.print("[red]❌ INVALID CHOICE.[/red]")

def load_message_payload():
    console.print(make_panel("[bold yellow]📂 OPENING DOCUMENTS FOLDER...[/bold yellow]", border_style="yellow"))
    path = browse_documents()
    if not path:
        return "", None, None, None

    ftype, ext = detect_file_type(path)

    if ftype == "text":
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                body = f.read().strip()
            console.print(f"[green]✅ TEXT FILE SELECTED: {os.path.basename(path)} ({len(body)} CHARS)[/green]")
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

    console.print(f"[green]✅ FILE SELECTED: {os.path.basename(path)} ({ftype.upper()})[/green]")
    sline()
    return "", path, ftype, mime

# ============================================================
# 7. GROUP EXTRACTION & FETCH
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
                sline()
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
    await asyncio.sleep(4)
    return client, live_groups

async def fetch_groups_smart(client, live_groups):
    groups = dict(live_groups)

    # 1. Direct fetch_all_groups (known working in pyleys)
    if hasattr(client, "fetch_all_groups") and callable(client.fetch_all_groups):
        try:
            console.print("[dim]🔍 TRYING CLIENT.FETCH_ALL_GROUPS()...[/dim]")
            res = client.fetch_all_groups()
            if asyncio.iscoroutine(res):
                res = await asyncio.wait_for(res, timeout=20)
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
            console.print(f"[dim]⚠ FETCH_ALL_GROUPS FAILED: {e}[/dim]")

    # 2. Try other group methods
    for attr in dir(client):
        low = attr.lower()
        if "group" in low and any(k in low for k in ("fetch", "get", "all", "participating", "list")):
            if attr == "fetch_all_groups":
                continue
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
                except Exception:
                    pass

    stored = extract_groups_from_client(client)
    for g in stored:
        groups[g["id"]] = g
    return list(groups.values())

# ============================================================
# 9. MESSAGE SENDER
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
# 10. MENU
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
            if not body and not media_path:
                console.print("[red]❌ NO FILE SELECTED. RETURNING TO MENU.[/red]")
                continue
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
                sline()
                continue

            dline()
            console.print("[bold magenta]YOUR WHATSAPP GROUPS[/bold magenta]")
            sline()
            for i, g in enumerate(groups, 1):
                console.print(f"[cyan]{i}.[/cyan] [bold white]{g['name'].upper()}[/bold white]")
                console.print(f"    [dim]UID:[/dim] [green]{g['id']}[/green]")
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

            console.print(f"[green]✅ GROUP SELECTED: {selected['name'].upper()}[/green]")
            console.print(f"[green]🆔 UID: {selected['id'].upper()}[/green]")
            sline()

            header = ask_header_name()
            body, media_path, media_type, mime = load_message_payload()
            if not body and not media_path:
                console.print("[red]❌ NO FILE SELECTED. RETURNING TO MENU.[/red]")
                continue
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
            console.print("[bold yellow]👋 EXITING... GOODBYE NADEEM![/bold yellow]")
            dline()
            break

        else:
            console.print("[red]❌ INVALID OPTION. CHOOSE 0, 1, 2, OR 3.[/red]")
            sline()

# ============================================================
# 11. MAIN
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
