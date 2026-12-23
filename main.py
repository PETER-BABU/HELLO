#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & SENDER TOOL — PRO EDITION
STYLISH UI + EMOJI TEXT FILES + SMART PATH + ANDROID PICKER + TERMUX BROWSER + RECONNECT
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
    for pkg in ["websockets", "protobuf", "rich"]:
        run(f"{sys.executable} -m pip install {pkg} --quiet --break-system-packages")
    print("✅ ENVIRONMENT READY.\n")

try:
    import pyleys
    import rich
except ImportError:
    setup_env()

# ============================================================
# 2. IMPORTS & STYLE
# ============================================================
from rich import box
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.text import Text
from rich.table import Table

DEFAULT_MSG_FILE = "/storage/emulated/0/TESTING EMOJI FILE.txt"

TERM_W = shutil.get_terminal_size((50, 24)).columns
BOX_WIDTH = max(38, min(TERM_W - 2, 62))
console = Console(width=TERM_W)

def sline():
    console.rule(style="dim cyan")

def dline():
    console.rule("[bold yellow]✦[/]", style="bold magenta", characters="━")

def make_panel(content, border_style="cyan"):
    return Panel(content, box=box.DOUBLE_EDGE, border_style=border_style, width=BOX_WIDTH,
                 padding=(1, 2), title="[bold magenta]✦ NADEEM ✦[/]")

def make_table(title, columns, rows):
    table = Table(title=f"✨ {title} ✨", box=box.ROUNDED, border_style="magenta",
                  header_style="bold yellow", width=BOX_WIDTH, row_styles=["", "dim"])
    for name, style in columns:
        table.add_column(name, style=style, overflow="fold")
    for row in rows:
        table.add_row(*(Text(str(c)) for c in row))
    return table

def say(msg, style="green"):
    # PLAIN TEXT: FILE/GROUP NAMES WITH [ ] WILL NOT BREAK THE UI
    console.print(Text(str(msg), style=style))

def ask(label):
    return console.input(f"[bold green]➤ {label}: [/]").strip()

# ============================================================
# 3. LOGO & ANIMATIONS
# ============================================================
def show_logo():
    os.system("clear")
    title = Text(justify="center")
    colors = ["red", "yellow", "green", "cyan", "blue", "magenta"]
    for i, ch in enumerate("N A D E E M"):
        title.append(ch, style=f"bold bright_{colors[(i // 2) % len(colors)]}")
    title.append("\n⚡ WHATSAPP PAIRING TOOL ⚡", style="bold white")
    title.append("\nPRO EDITION 💎", style="italic cyan")
    console.print(Panel(title, box=box.HEAVY, border_style="bright_magenta",
                        width=BOX_WIDTH, padding=(1, 2)))
    dline()

def loading_bar(msg, dur=1.0):
    with Progress(SpinnerColumn("dots12"), TextColumn("{task.description}"), BarColumn(),
                  TimeElapsedColumn(), transient=True, console=console) as prog:
        prog.add_task(f"[cyan]{msg}", total=None)
        time.sleep(dur)
    say(f"✅ {msg} COMPLETE.", "bold green")

def spinner(msg, dur=1.5):
    with console.status(f"[cyan]{msg}...", spinner="dots12"):
        time.sleep(dur)
    say(f"✅ {msg} DONE.", "bold green")

# ============================================================
# 4. INPUT HELPERS
# ============================================================
def get_phone():
    console.print(make_panel(
        "[bold yellow]📱 ENTER YOUR WHATSAPP NUMBER[/]\n"
        "[dim]FORMAT: COUNTRY CODE + NUMBER[/]\n"
        "[dim]EXAMPLE: 919876543210[/]"))
    while True:
        num = ask("NUMBER")
        if num.isdigit() and len(num) >= 10:
            return num
        say("❌ INVALID NUMBER. DIGITS ONLY (10+).", "red")

def ask_header_name():
    return ask("ENTER HEADER NAME")

def ask_last_name():
    return ask("ENTER LAST NAME / FOOTER")

def ask_speed():
    while True:
        try:
            s = float(ask("ENTER SPEED (SECONDS)"))
            if s >= 0:
                return s
        except ValueError:
            pass
        say("❌ INVALID SPEED. ENTER NUMBER >= 0.", "red")

def ask_target_number():
    while True:
        num = "".join(c for c in ask("ENTER TARGET NUMBER") if c.isdigit())
        if len(num) >= 10:
            return num
        say("❌ INVALID NUMBER. DIGITS ONLY (10+).", "red")

# ============================================================
# 5. FILE PICKER & MESSAGE FILE
# ============================================================
def detect_file_type(path):
    """RETURNS (TYPE, EXTENSION) FROM FILE NAME AND MAGIC BYTES."""
    ext = os.path.splitext(path)[1].lower()
    if ext in (".txt", ".text", ".csv", ".log"):
        return "text", ext
    try:
        with open(path, "rb") as f:
            head = f.read(32)
    except OSError:
        head = b""

    if head.startswith(b"\xff\xd8\xff"):
        return "image", ".jpg"
    if head.startswith(b"\x89PNG"):
        return "image", ".png"
    if head.startswith(b"GIF8"):
        return "image", ".gif"
    if head.startswith(b"RIFF") and b"WEBP" in head[:16]:
        return "image", ".webp"
    if head.startswith(b"%PDF"):
        return "document", ".pdf"
    if head.startswith(b"PK\x03\x04"):
        return "document", ext or ".zip"
    if head.startswith(b"OggS"):
        return "audio", ".ogg"
    if head.startswith((b"ID3", b"\xff\xfb", b"\xff\xf3")):
        return "audio", ".mp3"
    if len(head) > 12 and head[4:8] == b"ftyp":
        if head[8:12] in (b"isom", b"mp42", b"avc1", b"3gp4", b"3gp5", b"mp41"):
            return "video", ".mp4"
        return "audio", ".m4a"
    if head.startswith(b"\x1a\x45\xdf\xa3"):
        return "video", ".mkv"

    if ext in (".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"):
        return "image", ext
    if ext in (".mp4", ".mkv", ".mov", ".avi", ".3gp", ".webm"):
        return "video", ext
    if ext in (".mp3", ".ogg", ".opus", ".wav", ".m4a", ".aac", ".flac"):
        return "audio", ext

    try:
        with open(path, "r", encoding="utf-8") as f:
            sample = f.read(4096)
        if sample and sum(c.isprintable() or c in "\n\r\t" for c in sample) / len(sample) > 0.85:
            return "text", ".txt"
    except (OSError, UnicodeError):
        pass
    return "document", ext or ".bin"

def browse_files_in_termux():
    candidates = ["/storage/emulated/0", os.path.expanduser("~/storage/downloads"),
                  "/sdcard/Download", os.path.expanduser("~")]
    cur = next((c for c in candidates if os.path.isdir(c)), os.getcwd())

    while True:
        say(f"📂 BROWSER: {cur}", "bold cyan")
        try:
            entries = sorted(e for e in os.listdir(cur) if not e.startswith("."))
        except OSError:
            entries = []
        dirs = [e for e in entries if os.path.isdir(os.path.join(cur, e))]
        files = [e for e in entries if os.path.isfile(os.path.join(cur, e))]

        rows, items = [], []
        if cur != "/":
            rows.append(("0", "..", "PARENT FOLDER"))
            items.append(os.path.dirname(cur))
        for d in dirs[:30]:
            rows.append((len(items), d[:28], "FOLDER"))
            items.append(os.path.join(cur, d))
        for fn in files[:40]:
            full = os.path.join(cur, fn)
            rows.append((len(items), fn[:28], f"{os.path.getsize(full) // 1024} KB"))
            items.append(full)

        console.print(make_table("SELECT FILE", [("#", "dim"), ("NAME", "cyan"), ("TYPE/SIZE", "green")], rows))
        sel = ask("SELECT # (OR 'q' TO CANCEL)")
        if sel.lower() == "q":
            return None
        if sel.isdigit() and int(sel) < len(items):
            path = items[int(sel)]
            if os.path.isfile(path):
                return path
            cur = path

def pick_file_termux():
    if os.path.exists("/data/data/com.termux") and shutil.which("termux-storage-get"):
        temp_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}.bin")
        try:
            say("📱 OPENING ANDROID FILE PICKER...", "dim")
            subprocess.run(["termux-storage-get", temp_path], timeout=180)
            # THE PICKER MAY SAVE THE FILE AFTER THE COMMAND RETURNS
            input("➤ FILE SELECT KARNE KE BAAD ENTER DABAYEIN: ")
            if os.path.isfile(temp_path) and os.path.getsize(temp_path) > 0:
                new_path = os.path.splitext(temp_path)[0] + detect_file_type(temp_path)[1]
                os.rename(temp_path, new_path)
                return new_path
            say("⚠ NO FILE SELECTED IN ANDROID PICKER.", "yellow")
        except Exception as e:
            say(f"⚠ ANDROID PICKER ERROR: {e}", "yellow")

    say("💡 OPENING IN-TERMUX FILE BROWSER...", "yellow")
    return browse_files_in_termux() or ""

def fix_path(raw):
    """FIXES QUOTES, '\\ ', MISSING '/', AND LETTER O TYPED INSTEAD OF ZERO."""
    p = raw.strip().strip("\"'").replace("\\ ", " ")
    if p.startswith("file://"):
        p = p[7:]
    p = os.path.expanduser(p)
    if p.startswith(("storage/", "sdcard/")):
        p = "/" + p
    p = p.replace("/emulated/O/", "/emulated/0/").replace("/emulated/o/", "/emulated/0/")
    if os.path.isfile(p):
        return p
    folder, name = os.path.split(p)
    try:
        for f in os.listdir(folder or "."):
            if f.lower() in (name.lower(), name.lower() + ".txt"):
                return os.path.join(folder, f)
    except OSError:
        pass
    return p

def read_text_file(path):
    with open(path, "rb") as f:
        data = f.read()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16").strip()
    return data.decode("utf-8-sig", errors="replace").strip()

def load_message_payload():
    """RETURNS (BODY, MEDIA_PATH, MEDIA_TYPE, MIME)."""
    while True:
        console.print(make_panel(
            "[bold yellow]📂 ENTER MESSAGE FILE[/]\n\n"
            "[green]ENTER[/]  ➜ TESTING EMOJI FILE.txt\n"
            "[green]P[/]      ➜ FILE PICKER / BROWSER\n"
            "[green]PATH[/]   ➜ TYPE ANY FILE PATH"))
        raw = ask("FILE")
        path = pick_file_termux() if raw.lower() == "p" else fix_path(raw or DEFAULT_MSG_FILE)

        if not os.path.isfile(path):
            say(f"❌ FILE NOT FOUND: {path}", "red")
            say("💡 RUN termux-setup-storage AND ALLOW PERMISSION.", "yellow")
            continue

        try:
            ftype = detect_file_type(path)[0]
            if ftype == "text":
                body = read_text_file(path)
                if not body:
                    say("❌ FILE IS EMPTY.", "red")
                    continue
                console.print(Panel(Text(body[:300]), title="👀 PREVIEW", box=box.ROUNDED,
                                    border_style="green", width=BOX_WIDTH))
                return body, None, None, None
            with open(path, "rb"):
                pass
        except (OSError, UnicodeError) as e:
            say(f"❌ CANNOT READ FILE: {e}", "red")
            continue

        mime = mimetypes.guess_type(path)[0] or {
            "image": "image/jpeg", "video": "video/mp4",
            "audio": "audio/mpeg"}.get(ftype, "application/octet-stream")
        say(f"✅ MEDIA LOADED: {os.path.basename(path)} ({ftype.upper()})")
        return "", path, ftype, mime

# ============================================================
# 6. GROUPS
# ============================================================
def parse_group_obj(g, fallback_id=None):
    def get(*keys):
        for k in keys:
            v = g.get(k) if isinstance(g, dict) else getattr(g, k, None)
            if v:
                return v
        return None
    gid = get("id", "jid", "group_id") or fallback_id
    if gid and "@g.us" in str(gid):
        return str(gid), str(get("subject", "name", "title", "notify") or gid)
    return None, None

def add_groups(groups, obj):
    if not obj:
        return
    if isinstance(obj, dict):
        if any(k in obj for k in ("id", "jid", "subject", "name")):
            pairs = [(None, obj)]
        else:
            pairs = list(obj.items())
    elif isinstance(obj, (list, tuple, set)):
        pairs = [(None, v) for v in obj]
    else:
        pairs = [(None, obj)]
    for key, value in pairs:
        gid, gname = parse_group_obj(value, key)
        if gid:
            groups[gid] = {"id": gid, "name": gname}

def extract_groups_from_client(client):
    groups = {}
    for attr in ["groups", "chats", "store", "metadata", "contacts", "state"]:
        try:
            val = getattr(client, attr, None)
            if val is None:
                continue
            add_groups(groups, val)
            for sub in ["chats", "groups", "contacts"]:
                add_groups(groups, val.get(sub) if isinstance(val, dict) else getattr(val, sub, None))
        except Exception:
            pass
    return groups

async def fetch_groups_smart(client, live_groups):
    groups = dict(live_groups)
    for attr in dir(client):
        low = attr.lower()
        if "group" in low and any(k in low for k in ("fetch", "get", "all", "participating", "list")):
            fn = getattr(client, attr, None)
            if not callable(fn):
                continue
            try:
                res = fn()
                if asyncio.iscoroutine(res):
                    res = await asyncio.wait_for(res, timeout=15)
                add_groups(groups, res)
                if groups:
                    return list(groups.values())
            except Exception as e:
                say(f"⚠ {attr.upper()} FAILED: {e}", "dim")

    groups.update(extract_groups_from_client(client))
    if not groups:
        say("⏳ WAITING 8 SECONDS FOR STORE SYNC...", "dim")
        await asyncio.sleep(8)
        groups.update(extract_groups_from_client(client))
        groups.update(live_groups)
    return list(groups.values())

# ============================================================
# 7. CONNECTION
# ============================================================
async def connect_whatsapp(phone_number=None):
    from pyleys import Devices, SocketConfig, make_wa_client

    console.print(make_panel("[bold cyan]🔗 CONNECTING TO WHATSAPP SERVERS...[/]", "blue"))
    spinner("CONNECTING TO WHATSAPP", 1.8)

    auth_dir = "./nadeem_auth"
    os.makedirs(auth_dir, exist_ok=True)
    already_paired = os.path.isfile(os.path.join(auth_dir, "creds.json"))

    client = await make_wa_client(
        auth_folder=auth_dir,
        config=SocketConfig(browser=Devices.mac_os.chrome(), country_code="IN"))

    paired = asyncio.Event()
    live_groups = {}
    code_lock = asyncio.Lock()
    code_sent = False

    for ev_name in ["groups.upsert", "groups.update", "groups.replace",
                    "chats.set", "chats.upsert", "messaging-history.set"]:
        try:
            client.on(ev_name, lambda data: add_groups(live_groups, data))
        except Exception:
            pass

    async def request_code_once():
        nonlocal code_sent
        async with code_lock:
            if code_sent or already_paired or not phone_number:
                return
            code_sent = True
            try:
                say("⏳ REQUESTING PAIRING CODE...", "bold yellow")
                code = await client.request_pairing_code(phone_number)
                if code and str(code).lower() != "none":
                    console.print(make_panel(
                        f"[bold green]✅ YOUR PAIRING CODE[/]\n\n"
                        f"[bold white on blue]    {str(code).upper()}    [/]\n\n"
                        f"[dim]WHATSAPP → LINKED DEVICES → LINK WITH PHONE NUMBER[/]", "green"))
                    say("⚠ KEEP TERMINAL OPEN UNTIL PAIRING COMPLETES!", "bold magenta")
                else:
                    say("❌ PAIRING CODE WAS NONE. WAITING FOR RETRY...", "red")
                    code_sent = False
            except Exception as e:
                say(f"❌ PAIRING REQUEST FAILED: {e}", "red")
                code_sent = False

    async def on_update(update):
        conn = getattr(update, "connection", None)
        if conn:
            say(f"🔗 CONNECTION STATUS: {str(conn).upper()}", "cyan")
        if conn == "open":
            say("🎉 CONNECTED! SESSION SAVED.", "bold green")
            paired.set()
        if getattr(update, "qr", None) and not already_paired and not code_sent:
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
        say("❌ CONNECTION TIMED OUT.", "red")
        return None, {}

    say("⏳ SYNCING CHATS & GROUPS...", "dim")
    await asyncio.sleep(5)
    return client, live_groups

# ============================================================
# 8. SENDER
# ============================================================
async def send_message(client, jid, payload):
    try:
        await client.send_message(jid, payload)
    except Exception:
        if not hasattr(client, "sendMessage"):
            raise
        await client.sendMessage(jid, payload)

async def send_payload(client, jid, header, body, media_path, media_type, mime, last, speed):
    full_text = "\n\n".join(p for p in (header, body, last) if p)
    sline()
    say(f"📤 SENDING TO {jid}...", "cyan")
    try:
        if media_path:
            with open(media_path, "rb") as f:
                payload = {media_type: f.read()}
            if media_type != "audio" and full_text:
                payload["caption"] = full_text
            if media_type == "document":
                payload["fileName"] = os.path.basename(media_path)
            payload["mimetype"] = mime
            await send_message(client, jid, payload)
            if media_type == "audio" and full_text:
                await send_message(client, jid, {"text": full_text})
        else:
            await send_message(client, jid, {"text": full_text})
        say(f"✅ MESSAGE SENT TO {jid}")
    except Exception as e:
        say(f"❌ SEND FAILED: {e}", "red")
    sline()
    await asyncio.sleep(speed)

async def compose_and_send(client, jid):
    header = ask_header_name()
    body, media_path, media_type, mime = load_message_payload()
    speed = ask_speed()
    last = ask_last_name()
    await send_payload(client, jid, header, body, media_path, media_type, mime, last, speed)

# ============================================================
# 9. MENU
# ============================================================
async def main_menu(client, live_groups, phone_number):
    while True:
        dline()
        console.print(make_panel(
            "[bold cyan]🏠 MAIN MENU[/]\n\n"
            "[bold yellow]1[/] ➜ 📱 SEND TO TARGET NUMBER\n"
            "[bold yellow]2[/] ➜ 👥 SELECT GROUP\n"
            "[bold yellow]3[/] ➜ 🔄 RECONNECT / REFRESH\n"
            "[bold yellow]0[/] ➜ 🚪 EXIT", "bright_blue"))
        choice = ask("SELECT OPTION")

        if choice == "1":
            await compose_and_send(client, f"{ask_target_number()}@s.whatsapp.net")

        elif choice == "2":
            spinner("LOADING GROUPS", 1.2)
            groups = await fetch_groups_smart(client, live_groups)
            if not groups:
                say("❌ NO GROUPS FOUND. WAIT A FEW SECONDS AND TRY AGAIN.", "red")
                continue
            rows = [(i, g["name"][:24], g["id"]) for i, g in enumerate(groups, 1)]
            console.print(make_table("YOUR WHATSAPP GROUPS",
                          [("#", "dim"), ("GROUP NAME", "cyan"), ("GROUP UID", "green")], rows))
            selected = None
            while not selected:
                sel = ask("SELECT GROUP # OR UID (q = BACK)")
                if sel.lower() == "q":
                    break
                if sel.isdigit() and 1 <= int(sel) <= len(groups):
                    selected = groups[int(sel) - 1]
                else:
                    selected = next((g for g in groups if sel == g["id"]), None)
                if not selected:
                    say("❌ INVALID SELECTION. TRY AGAIN.", "red")
            if selected:
                say(f"✅ GROUP SELECTED: {selected['name']}")
                await compose_and_send(client, selected["id"])

        elif choice == "3":
            spinner("RECONNECTING", 1.5)
            try:
                if hasattr(client, "end"):
                    try:
                        await client.end()
                    except Exception:
                        pass
                new_client, new_live = await connect_whatsapp(phone_number)
                if new_client:
                    client, live_groups = new_client, new_live
                    say("✅ RECONNECTED SUCCESSFULLY!")
                else:
                    say("❌ RECONNECT FAILED.", "red")
            except Exception as e:
                say(f"❌ RECONNECT ERROR: {e}", "red")

        elif choice == "0":
            say("👋 EXITING... GOODBYE NADEEM!", "bold yellow")
            dline()
            break

        else:
            say("❌ INVALID OPTION. CHOOSE 0, 1, 2, OR 3.", "red")

# ============================================================
# 10. MAIN
# ============================================================
async def main():
    show_logo()
    loading_bar("INITIALIZING NADEEM SYSTEM")

    phone = None
    if os.path.isfile("./nadeem_auth/creds.json"):
        say("✅ SAVED SESSION FOUND! CONNECTING...")
    else:
        phone = get_phone()

    client, live_groups = await connect_whatsapp(phone)
    if not client:
        say("❌ COULD NOT CONNECT TO WHATSAPP.", "red")
        return

    try:
        await main_menu(client, live_groups, phone)
    except Exception as e:
        say(f"❌ ERROR: {e}", "red")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        say("\n⏹ STOPPED BY USER.", "red")
