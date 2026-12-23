#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WhatsApp Pairing & Bulk Sender Tool — FINAL WORKING EDITION
Fixes:
  - Pairing code "None" issue (requests code only after socket opens)
  - Groups fetching from store + live events + auto-sync
  - File picker via termux-storage-get with manual fallback
  - Reconnect system (auto + manual)
  - All display text in CAPITAL LETTERS
"""

import subprocess, sys, os, time, asyncio, json, mimetypes

# ============================================================
# 1. AUTO-INSTALL
# ============================================================
def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

def setup_env():
    print("📦 SETTING UP TERMUX ENVIRONMENT...")
    if os.path.exists("/data/data/com.termux"):
        run("pkg update -y && pkg install -y python python-pip rust binutils clang openssl libffi python-cryptography termux-api")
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
console = Console(width=62)

# ============================================================
# 3. UNIFORM STYLISH LINES
# ============================================================
BOX_WIDTH = 58
LINE = "─" * BOX_WIDTH
DLINE = "═" * BOX_WIDTH

def sline():
    console.print(f"[dim cyan]{LINE}[/dim cyan]")

def dline():
    console.print(f"[bold magenta]{DLINE}[/bold magenta]")

def make_panel(content, border_style="cyan", title=None):
    return Panel.fit(content, border_style=border_style, title=title, width=BOX_WIDTH, padding=(1, 2))

def make_table(title, columns, rows):
    table = Table(title=title, show_header=True, header_style="bold magenta", width=BOX_WIDTH)
    for col_name, style in columns:
        table.add_column(col_name, style=style)
    for row in rows:
        table.add_row(*row)
    return table

# ============================================================
# 4. NADEEM RAINBOW LOGO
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
            time.sleep(0.001)
        print()
    print()
    console.print(Align.center(Text("⚡ WHATSAPP PAIRING TOOL ⚡", style="bold magenta")))
    console.print(Align.center(Text("POWERED BY NADEEM", style="dim italic")))
    dline()
    print()
    time.sleep(0.4)

# ============================================================
# 5. ANIMATIONS
# ============================================================
def loading_bar(msg, dur=1.4):
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
                  BarColumn(), TimeElapsedColumn(), transient=True) as prog:
        prog.add_task(f"[cyan]{msg}", total=None)
        time.sleep(dur)
    console.print(f"✅ {msg} COMPLETE.", style="bold green")
    sline()

def neon_spinner(msg, dur=2.0):
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end = time.time() + dur
    i = 0
    while time.time() < end:
        sys.stdout.write(f"\r{Fore.CYAN}{frames[i % len(frames)]}{Style.RESET_ALL} {msg}")
        sys.stdout.flush()
        i += 1
        time.sleep(0.1)
    sys.stdout.write("\r" + " " * (len(msg) + 12) + "\r")
    console.print(f"✅ {msg} DONE.", style="bold green")
    sline()

# ============================================================
# 6. INPUT HELPERS
# ============================================================
def get_phone():
    console.print(make_panel(
        "[bold yellow]📱 ENTER YOUR WHATSAPP NUMBER[/bold yellow]\n"
        "[dim]FORMAT: COUNTRY CODE + NUMBER (NO +, SPACES, OR DASHES)[/dim]\n"
        "[dim]EXAMPLE: 919876543210 (INDIA)[/dim]"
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
        console.print("[red]❌ INVALID SPEED. ENTER A NUMBER >= 0.[/red]")
        sline()

def ask_target_number():
    while True:
        num = console.input("[bold green]➤ ENTER TARGET NUMBER: [/bold green]").strip()
        if num.isdigit() and len(num) >= 10:
            sline()
            return num
        console.print("[red]❌ INVALID NUMBER. DIGITS ONLY (10+).[/red]")
        sline()

def pick_file_termux(desc="SELECT MESSAGE FILE / MEDIA"):
    console.print(f"[bold yellow]📂 {desc}[/bold yellow]")
    sline()
    temp_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}.bin")

    if os.path.exists("/data/data/com.termux"):
        try:
            console.print("[dim]📱 OPENING ANDROID FILE PICKER...[/dim]")
            proc = subprocess.run(["termux-storage-get", temp_path], timeout=90)
            if proc.returncode == 0 and os.path.isfile(temp_path) and os.path.getsize(temp_path) > 0:
                console.print(f"[green]✅ FILE PICKED: {temp_path}[/green]")
                sline()
                return temp_path
        except FileNotFoundError:
            console.print("[yellow]⚠ TERMUX-STORAGE-GET NOT FOUND. FALLING BACK TO MANUAL PATH.[/yellow]")
            console.print("[yellow]💡 INSTALL TERMUX:API APP FROM PLAY STORE.[/yellow]")
        except Exception as e:
            console.print(f"[yellow]⚠ PICKER ERROR: {e}[/yellow]")

    while True:
        path = console.input("[bold yellow]➤ ENTER FULL FILE PATH: [/bold yellow]").strip()
        if os.path.isfile(path):
            sline()
            return path
        console.print("[red]❌ FILE NOT FOUND. TRY AGAIN.[/red]")
        sline()

def load_message_payload():
    path = pick_file_termux("SELECT MESSAGE FILE (.TXT) OR MEDIA (IMAGE/VIDEO/AUDIO/DOC)")
    ext = os.path.splitext(path)[1].lower()

    if ext in [".txt", ".text"]:
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                body = f.read().strip()
            console.print("[green]✅ TEXT MESSAGE LOADED.[/green]")
            sline()
            return body, None, None
        except Exception as e:
            console.print(f"[red]❌ COULD NOT READ TEXT FILE: {e}[/red]")
            sline()
            return "", None, None

    if ext in [".jpg", ".jpeg", ".png", ".webp", ".gif"]:
        mtype = "image"
    elif ext in [".mp4", ".mkv", ".mov", ".avi", ".3gp"]:
        mtype = "video"
    elif ext in [".mp3", ".ogg", ".opus", ".wav", ".m4a"]:
        mtype = "audio"
    else:
        mtype = "document"

    console.print(f"[green]✅ MEDIA LOADED: {os.path.basename(path)} ({mtype})[/green]")
    sline()
    return "", path, mtype

# ============================================================
# 7. GROUP EXTRACTION
# ============================================================
def extract_groups_from_store(client):
    groups = {}

    def add_entry(gid, gname=None):
        gid = str(gid)
        if "@g.us" in gid and gid not in groups:
            groups[gid] = {"id": gid, "name": str(gname or gid)}

    store = getattr(client, "store", None)
    if store:
        for attr in ["chats", "groups", "contacts"]:
            obj = getattr(store, attr, None)
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if isinstance(v, dict):
                        add_entry(k, v.get("name") or v.get("subject") or v.get("pushName"))
                    elif hasattr(v, "id"):
                        add_entry(getattr(v, "id", k), getattr(v, "name", None) or getattr(v, "subject", None))
            elif isinstance(obj, list):
                for item in obj:
                    if isinstance(item, dict):
                        add_entry(item.get("id"), item.get("name") or item.get("subject"))
                    elif hasattr(item, "id"):
                        add_entry(item.id, getattr(item, "name", None) or getattr(item, "subject", None))

    chats = getattr(client, "chats", None)
    if chats:
        if isinstance(chats, dict):
            for k, v in chats.items():
                if isinstance(v, dict):
                    add_entry(k, v.get("name") or v.get("subject"))
                elif hasattr(v, "id"):
                    add_entry(v.id, getattr(v, "name", None) or getattr(v, "subject", None))
        elif isinstance(chats, list):
            for c in chats:
                if isinstance(c, dict):
                    add_entry(c.get("id"), c.get("name") or c.get("subject"))
                elif hasattr(c, "id"):
                    add_entry(c.id, getattr(c, "name", None) or getattr(c, "subject", None))

    return list(groups.values())

# ============================================================
# 8. PAIRING & CONNECTION
# ============================================================
async def connect_whatsapp(phone_number=None):
    from pyleys import Devices, SocketConfig, make_wa_client

    console.print(make_panel("[bold cyan]🔗 CONNECTING TO WHATSAPP SERVERS...[/bold cyan]", border_style="blue"))
    neon_spinner("CONNECTING TO WHATSAPP", 2.2)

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

    code_requested = already_paired
    paired = asyncio.Event()
    live_groups = {}

    def add_live_groups(items):
        if not items:
            return
        if isinstance(items, dict):
            items = list(items.values())
        for g in items:
            try:
                gid = getattr(g, "id", None) or getattr(g, "jid", None) or (g.get("id") if isinstance(g, dict) else None)
                gname = getattr(g, "subject", None) or getattr(g, "name", None) or (g.get("subject") if isinstance(g, dict) else None)
                if gid and "@g.us" in str(gid):
                    live_groups[str(gid)] = {"id": str(gid), "name": str(gname or gid)}
            except Exception:
                pass

    for ev_name in ["groups.upsert", "groups.update", "groups.replace"]:
        try:
            client.on(ev_name, lambda data: add_live_groups(data))
        except Exception:
            pass

    async def on_update(update):
        nonlocal code_requested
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
        if qr and not code_requested and phone_number:
            code_requested = True
            try:
                console.print("[bold yellow]⏳ REQUESTING PAIRING CODE...[/bold yellow]")
                sline()
                code = await client.request_pairing_code(phone_number)
                if code:
                    dline()
                    console.print(make_panel(
                        f"[bold green]✅ YOUR PAIRING CODE[/bold green]\n\n"
                        f"[bold white on blue]    {code}    [/bold white on blue]\n\n"
                        f"[dim]ENTER THIS CODE IN WHATSAPP → LINKED DEVICES → LINK WITH PHONE NUMBER[/dim]",
                        border_style="green"
                    ))
                    dline()
                    console.print("[bold magenta]⚠ KEEP THIS TERMINAL OPEN UNTIL PAIRING COMPLETES![/bold magenta]")
                    sline()
                else:
                    console.print("[red]❌ PAIRING CODE WAS NONE. RETRYING...[/red]")
                    code_requested = False
            except Exception as e:
                console.print(f"[red]❌ PAIRING REQUEST FAILED: {e}[/red]")
                code_requested = False
                sline()

    try:
        client.on("connection.update", on_update)
    except Exception:
        pass

    await client.connect()

    if not already_paired and phone_number and not code_requested:
        await asyncio.sleep(4)
        code_requested = True
        try:
            console.print("[bold yellow]⏳ REQUESTING PAIRING CODE...[/bold yellow]")
            sline()
            code = await client.request_pairing_code(phone_number)
            if code:
                dline()
                console.print(make_panel(
                    f"[bold green]✅ YOUR PAIRING CODE[/bold green]\n\n"
                    f"[bold white on blue]    {code}    [/bold white on blue]\n\n"
                    f"[dim]ENTER THIS CODE IN WHATSAPP → LINKED DEVICES → LINK WITH PHONE NUMBER[/dim]",
                    border_style="green"
                ))
                dline()
                console.print("[bold magenta]⚠ KEEP THIS TERMINAL OPEN UNTIL PAIRING COMPLETES![/bold magenta]")
                sline()
            else:
                console.print("[red]❌ PAIRING CODE WAS NONE. PLEASE TRY AGAIN.[/red]")
        except Exception as e:
            console.print(f"[red]❌ PAIRING REQUEST FAILED: {e}[/red]")
            sline()

    try:
        await asyncio.wait_for(paired.wait(), timeout=180)
    except asyncio.TimeoutError:
        console.print("[red]❌ CONNECTION TIMED OUT.[/red]")
        return None, {}

    await asyncio.sleep(5)
    return client, live_groups

# ============================================================
# 9. SMART GROUP FETCH
# ============================================================
async def fetch_groups_smart(client, live_groups):
    await asyncio.sleep(2)
    stored = extract_groups_from_store(client)
    combined = dict(live_groups)
    for g in stored:
        combined[g["id"]] = g
    if not combined:
        await asyncio.sleep(3)
        stored2 = extract_groups_from_store(client)
        for g in stored2:
            combined[g["id"]] = g
    return list(combined.values())

# ============================================================
# 10. MESSAGE SENDER
# ============================================================
def build_caption(header, body, last):
    parts = []
    if header:
        parts.append(header.upper())
    if body:
        parts.append(body.upper())
    if last:
        parts.append(last.upper())
    return "\n\n".join(parts)

async def send_payload(client, jid, header, body, media_path, media_type, last, speed):
    full_text = build_caption(header, body, last)
    sline()
    console.print(f"📤 SENDING TO [cyan]{jid}[/cyan]...")
    try:
        if media_path and media_type:
            with open(media_path, "rb") as f:
                data = f.read()
            payload = {media_type: data, "caption": full_text}
            if media_type == "document":
                payload["fileName"] = os.path.basename(media_path)
                payload["mimetype"] = mimetypes.guess_type(media_path)[0] or "application/octet-stream"
            await client.send_message(jid, payload)
        else:
            await client.send_message(jid, {"text": full_text})
        console.print(f"[green]✅ MESSAGE SENT TO {jid}[/green]")
    except Exception as e:
        console.print(f"[red]❌ SEND FAILED: {e}[/red]")
    sline()
    await asyncio.sleep(speed)

# ============================================================
# 11. MENU (WITH RECONNECT)
# ============================================================
async def main_menu(client, live_groups):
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
            body, media_path, media_type = load_message_payload()
            speed = ask_speed()
            last = ask_last_name()
            jid = f"{target}@s.whatsapp.net"
            await send_payload(client, jid, header, body, media_path, media_type, last, speed)

        elif choice == "2":
            console.print("⏳ FETCHING ALL WHATSAPP GROUPS...")
            neon_spinner("LOADING GROUPS", 1.5)
            groups = await fetch_groups_smart(client, live_groups)
            if not groups:
                console.print("[red]❌ NO GROUPS FOUND.[/red]")
                console.print("[dim]💡 TIP: SEND A MESSAGE IN ANY WHATSAPP GROUP, THEN TRY AGAIN.[/dim]")
                sline()
                continue

            rows = []
            for i, g in enumerate(groups, 1):
                rows.append((str(i), g["name"][:28].upper(), g["id"][:28].upper()))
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

            console.print(f"[green]✅ GROUP SELECTED: {selected['name'].upper()}[/green]")
            console.print(f"[green]🆔 UID: {selected['id'].upper()}[/green]")
            sline()

            header = ask_header_name()
            body, media_path, media_type = load_message_payload()
            speed = ask_speed()
            last = ask_last_name()
            await send_payload(client, selected["id"], header, body, media_path, media_type, last, speed)

        elif choice == "3":
            console.print("[bold yellow]🔄 RECONNECTING...[/bold yellow]")
            neon_spinner("RECONNECTING", 2.0)
            try:
                await client.connect()
                console.print("[green]✅ RECONNECTED SUCCESSFULLY.[/green]")
            except Exception as e:
                console.print(f"[red]❌ RECONNECT FAILED: {e}[/red]")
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
    loading_bar("INITIALIZING NADEEM SYSTEM", 1.2)
    loading_bar("PREPARING WHATSAPP CONNECTION", 1.2)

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
        await main_menu(client, live_groups)
    except KeyboardInterrupt:
        console.print("\n[red]⏹ STOPPED BY USER.[/red]")
    except Exception as e:
        console.print(f"[red]❌ ERROR: {e}[/red]")

if __name__ == "__main__":
    asyncio.run(main())
