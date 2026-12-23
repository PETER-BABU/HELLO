#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WhatsApp Pairing & Bulk Sender Tool — Full Working Edition
Features:
  - Rainbow NADEEM Logo + Animations + Stylish Lines
  - Auto session reuse (no re-pairing if already linked)
  - Pairing Code display + PAIRING SUCCESSFUL message
  - Option 1: Target Number + Header + Media/Text File + Speed + Last Name
  - Option 2: Fetch all Groups (Name + UID) + Select Group + same send flow
  - File/Media picker via termux-storage-get (with manual fallback)
"""

import subprocess, sys, os, time, asyncio, json, mimetypes

# ============================================================
# 1. AUTO-INSTALL
# ============================================================
def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

def setup_env():
    print("📦 Setting up Termux environment...")
    if os.path.exists("/data/data/com.termux"):
        run("pkg update -y && pkg install -y python python-pip rust binutils clang openssl libffi python-cryptography termux-api")
    run(f"{sys.executable} -m pip install pyleys --no-deps --quiet --break-system-packages")
    for pkg in ["websockets", "protobuf", "rich", "colorama"]:
        run(f"{sys.executable} -m pip install {pkg} --quiet --break-system-packages")
    print("✅ Environment ready.\n")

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
console = Console()

# ============================================================
# 3. STYLISH LINES
# ============================================================
LINE = "─" * 62
DLINE = "═" * 62

def sline():
    console.print(f"[dim cyan]{LINE}[/dim cyan]")

def dline():
    console.print(f"[bold magenta]{DLINE}[/bold magenta]")

def stylish(text, style="bold white"):
    console.print(Text(text, style=style))
    sline()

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
    console.print(Align.center(Text("⚡ WhatsApp Pairing Toolss ⚡", style="bold magenta")))
    console.print(Align.center(Text("Powered by NADEEM", style="dim italic")))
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
    console.print(f"✅ {msg} complete.", style="bold green")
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
    console.print(f"✅ {msg} done.", style="bold green")
    sline()

# ============================================================
# 6. INPUT HELPERS
# ============================================================
def get_phone():
    console.print(Panel.fit(
        "[bold yellow]📱 Enter your WhatsApp number[/bold yellow]\n"
        "[dim]Format: Country code + number (no +, spaces, or dashes)[/dim]\n"
        "[dim]Example: 919876543210 (India)[/dim]",
        border_style="cyan"
    ))
    while True:
        num = console.input("[bold green]➤ Number: [/bold green]").strip()
        if num.isdigit() and len(num) >= 10:
            return num
        console.print("[red]❌ Invalid number. Digits only (10+).[/red]")
        sline()

def ask_header_name():
    v = console.input("[bold yellow]➤ Enter Header Name: [/bold yellow]").strip()
    sline()
    return v

def ask_last_name():
    v = console.input("[bold yellow]➤ Enter Last Name / Footer: [/bold yellow]").strip()
    sline()
    return v

def ask_speed():
    while True:
        v = console.input("[bold yellow]➤ Enter Speed (seconds): [/bold yellow]").strip()
        try:
            s = float(v)
            if s >= 0:
                sline()
                return s
        except ValueError:
            pass
        console.print("[red]❌ Invalid speed. Enter a number >= 0.[/red]")
        sline()

def ask_target_number():
    while True:
        num = console.input("[bold green]➤ Enter Target Number: [/bold green]").strip()
        if num.isdigit() and len(num) >= 10:
            sline()
            return num
        console.print("[red]❌ Invalid number. Digits only (10+).[/red]")
        sline()

def pick_file_termux(desc="Select Message File / Media"):
    """Pick file using termux-storage-get with manual fallback."""
    console.print(f"[bold yellow]📂 {desc}[/bold yellow]")
    sline()
    temp_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}.bin")

    # Try termux-storage-get
    if os.path.exists("/data/data/com.termux"):
        try:
            console.print("[dim]📱 Opening Android file picker...[/dim]")
            proc = subprocess.run(["termux-storage-get", temp_path], timeout=90)
            if proc.returncode == 0 and os.path.isfile(temp_path) and os.path.getsize(temp_path) > 0:
                console.print(f"[green]✅ File picked: {temp_path}[/green]")
                sline()
                return temp_path
        except FileNotFoundError:
            console.print("[yellow]⚠ termux-storage-get not found. Falling back to manual path.[/yellow]")
        except Exception as e:
            console.print(f"[yellow]⚠ Picker error: {e}[/yellow]")

    # Fallback: check common storage dir
    while True:
        path = console.input("[bold yellow]➤ Enter full file path: [/bold yellow]").strip()
        if os.path.isfile(path):
            sline()
            return path
        console.print("[red]❌ File not found. Try again.[/red]")
        sline()

def load_message_payload():
    """
    Returns (text_body, media_path, media_type)
    If selected file is .txt -> text message
    Else -> media file with caption
    """
    path = pick_file_termux("Select Message File (.txt) or Media (Image/Video/Audio/Doc)")

    ext = os.path.splitext(path)[1].lower()
    if ext in [".txt", ".text"]:
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                body = f.read().strip()
            console.print("[green]✅ Text message loaded.[/green]")
            sline()
            return body, None, None
        except Exception as e:
            console.print(f"[red]❌ Could not read text file: {e}[/red]")
            sline()
            return "", None, None

    # Media detection
    if ext in [".jpg", ".jpeg", ".png", ".webp", ".gif"]:
        mtype = "image"
    elif ext in [".mp4", ".mkv", ".mov", ".avi", ".3gp"]:
        mtype = "video"
    elif ext in [".mp3", ".ogg", ".opus", ".wav", ".m4a"]:
        mtype = "audio"
    else:
        mtype = "document"

    console.print(f"[green]✅ Media loaded: {os.path.basename(path)} ({mtype})[/green]")
    sline()
    return "", path, mtype

# ============================================================
# 7. PAIRING & CONNECTION
# ============================================================
async def connect_whatsapp(phone_number=None):
    from pyleys import Devices, SocketConfig, make_wa_client

    console.print(Panel.fit("[bold cyan]🔗 Connecting to WhatsApp servers...[/bold cyan]", border_style="blue"))
    neon_spinner("Connecting to WhatsApp", 2.2)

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
    groups_cache = {}

    # Collect groups from events
    def add_groups(items):
        if not items:
            return
        if isinstance(items, dict):
            items = list(items.values())
        for g in items:
            try:
                gid = getattr(g, "id", None) or getattr(g, "jid", None) or (g.get("id") if isinstance(g, dict) else None)
                gname = getattr(g, "subject", None) or getattr(g, "name", None) or (g.get("subject") if isinstance(g, dict) else None)
                if gid:
                    groups_cache[str(gid)] = {"id": str(gid), "name": str(gname or gid)}
            except Exception:
                pass

    async def on_update(update):
        nonlocal code_requested
        conn = getattr(update, "connection", None)
        if conn:
            console.print(f"🔗 Connection status: [cyan]{conn}[/cyan]")

        if conn == "open":
            if not already_paired:
                console.print("[bold green]🎉 PAIRING SUCCESSFUL! Session saved.[/bold green]")
            else:
                console.print("[bold green]🎉 CONNECTED (Session Loaded)![/bold green]")
            dline()
            paired.set()

        qr = getattr(update, "qr", None)
        if qr and not code_requested and phone_number:
            code_requested = True
            try:
                console.print("[bold yellow]⏳ Requesting pairing code...[/bold yellow]")
                sline()
                code = await client.request_pairing_code(phone_number)
                dline()
                console.print(Panel.fit(
                    f"[bold green]✅ YOUR PAIRING CODE[/bold green]\n\n"
                    f"[bold white on blue]    {code}    [/bold white on blue]\n\n"
                    f"[dim]Enter this code in WhatsApp → Linked Devices → Link with phone number[/dim]",
                    border_style="green", padding=(1, 2)
                ))
                dline()
                console.print("[bold magenta]⚠ Keep this terminal open until pairing completes![/bold magenta]")
                sline()
            except Exception as e:
                console.print(f"[red]❌ Pairing request failed: {e}[/red]")
                sline()

    # Event listeners for groups
    for ev_name in ["groups.upsert", "groups.update", "groups.replace"]:
        try:
            client.on(ev_name, lambda data: add_groups(data))
        except Exception:
            pass

    try:
        client.on("connection.update", on_update)
    except Exception:
        pass

    await client.connect()

    # If not already paired and no QR event in 5 sec, request code directly
    if not already_paired and phone_number and not code_requested:
        await asyncio.sleep(4)
        code_requested = True
        try:
            console.print("[bold yellow]⏳ Requesting pairing code...[/bold yellow]")
            sline()
            code = await client.request_pairing_code(phone_number)
            dline()
            console.print(Panel.fit(
                f"[bold green]✅ YOUR PAIRING CODE[/bold green]\n\n"
                f"[bold white on blue]    {code}    [/bold white on blue]\n\n"
                f"[dim]Enter this code in WhatsApp → Linked Devices → Link with phone number[/dim]",
                border_style="green", padding=(1, 2)
            ))
            dline()
            console.print("[bold magenta]⚠ Keep this terminal open until pairing completes![/bold magenta]")
            sline()
        except Exception as e:
            console.print(f"[red]❌ Pairing request failed: {e}[/red]")
            sline()

    # Wait for connection open
    try:
        await asyncio.wait_for(paired.wait(), timeout=180)
    except asyncio.TimeoutError:
        console.print("[red]❌ Connection timed out.[/red]")
        return None, {}

    await asyncio.sleep(3)
    # Merge groups from client.store / chats if available
    try:
        for attr in ["groups", "chats", "store"]:
            obj = getattr(client, attr, None)
            if not obj:
                continue
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if "g.us" in str(k) or "group" in str(v).lower():
                        add_groups([v])
            else:
                for sub in dir(obj):
                    if "group" in sub.lower():
                        val = getattr(obj, sub, None)
                        if isinstance(val, dict):
                            add_groups(list(val.values()))
    except Exception:
        pass

    return client, groups_cache

# ============================================================
# 8. GROUP FETCHER
# ============================================================
async def fetch_groups_smart(client, cache):
    """Try multiple strategies to get WhatsApp groups (id + name)."""
    groups = dict(cache)

    # 1. Try methods with 'group' in name
    for attr in dir(client):
        if "group" in attr.lower() and callable(getattr(client, attr, None)):
            fn = getattr(client, attr)
            for args in [(), (None,), (True,), ("*",)]:
                try:
                    res = fn(*args)
                    if asyncio.iscoroutine(res):
                        res = await res
                    if res:
                        if isinstance(res, dict):
                            for k, v in res.items():
                                gid = getattr(v, "id", None) or (v.get("id") if isinstance(v, dict) else k)
                                gname = getattr(v, "subject", None) or getattr(v, "name", None) or (v.get("subject") if isinstance(v, dict) else gid)
                                groups[str(gid)] = {"id": str(gid), "name": str(gname)}
                        elif isinstance(res, list):
                            for v in res:
                                gid = getattr(v, "id", None) or getattr(v, "jid", None) or (v.get("id") if isinstance(v, dict) else None)
                                gname = getattr(v, "subject", None) or getattr(v, "name", None) or (v.get("subject") if isinstance(v, dict) else None)
                                if gid:
                                    groups[str(gid)] = {"id": str(gid), "name": str(gname or gid)}
                        if groups:
                            return list(groups.values())
                except Exception:
                    continue

    # 2. Try client.chats / client.store.chats
    for parent_name in ["chats", "store"]:
        parent = getattr(client, parent_name, None)
        if not parent:
            continue
        candidates = []
        if isinstance(parent, dict):
            candidates = list(parent.values())
            if "chats" in parent and isinstance(parent["chats"], dict):
                candidates += list(parent["chats"].values())
        else:
            for sub in dir(parent):
                if "chat" in sub.lower() or "group" in sub.lower():
                    val = getattr(parent, sub, None)
                    if isinstance(val, dict):
                        candidates += list(val.values())
                    elif isinstance(val, list):
                        candidates += val
        for c in candidates:
            cid = getattr(c, "id", None) or (c.get("id") if isinstance(c, dict) else None)
            cname = getattr(c, "name", None) or getattr(c, "subject", None) or (c.get("name") if isinstance(c, dict) else None)
            if cid and "g.us" in str(cid):
                groups[str(cid)] = {"id": str(cid), "name": str(cname or cid)}

    return list(groups.values())

# ============================================================
# 9. MESSAGE SENDER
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

async def send_payload(client, jid, header, body, media_path, media_type, last, speed):
    full_text = build_caption(header, body, last)

    sline()
    console.print(f"📤 Sending to [cyan]{jid}[/cyan]...")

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
        console.print(f"[green]✅ Message sent to {jid}[/green]")
    except Exception as e:
        console.print(f"[red]❌ Send failed: {e}[/red]")

    sline()
    await asyncio.sleep(speed)

# ============================================================
# 10. MENU
# ============================================================
async def main_menu(client, groups_cache):
    while True:
        dline()
        console.print(Panel.fit(
            "[bold cyan]MAIN MENU[/bold cyan]\n\n"
            "[bold white]1.[/bold white] Send to Target Number\n"
            "[bold white]2.[/bold white] Select Group (Show All Groups)\n"
            "[bold white]0.[/bold white] Exit",
            border_style="blue"
        ))
        sline()
        choice = console.input("[bold green]➤ Select Option: [/bold green]").strip()
        sline()

        # ---------------- OPTION 1 ----------------
        if choice == "1":
            target = ask_target_number()
            header = ask_header_name()
            body, media_path, media_type = load_message_payload()
            speed = ask_speed()
            last = ask_last_name()

            jid = f"{target}@s.whatsapp.net"
            await send_payload(client, jid, header, body, media_path, media_type, last, speed)

        # ---------------- OPTION 2 ----------------
        elif choice == "2":
            console.print("⏳ Fetching all WhatsApp groups...")
            neon_spinner("Loading Groups", 1.5)

            groups = await fetch_groups_smart(client, groups_cache)
            if not groups:
                console.print("[red]❌ No groups found. Try sending a message in groups or reconnect.[/red]")
                sline()
                continue

            table = Table(title="Your WhatsApp Groups", show_header=True, header_style="bold magenta")
            table.add_column("#", style="dim", width=4)
            table.add_column("Group Name", style="cyan")
            table.add_column("Group UID", style="green")

            glist = list(groups.values())
            for i, g in enumerate(glist, 1):
                table.add_row(str(i), str(g["name"]), str(g["id"]))

            console.print(table)
            sline()

            # Select by number or UID
            selected = None
            while not selected:
                sel = console.input("[bold green]➤ Select Group # or UID: [/bold green]").strip()
                sline()
                if sel.isdigit():
                    idx = int(sel)
                    if 1 <= idx <= len(glist):
                        selected = glist[idx - 1]
                        break
                for g in glist:
                    if sel == g["id"] or sel in g["id"]:
                        selected = g
                        break
                if not selected:
                    console.print("[red]❌ Invalid selection. Try again.[/red]")
                    sline()

            console.print(f"[green]✅ Group Selected: {selected['name']}[/green]")
            console.print(f"[green]🆔 UID: {selected['id']}[/green]")
            sline()

            header = ask_header_name()
            body, media_path, media_type = load_message_payload()
            speed = ask_speed()
            last = ask_last_name()

            await send_payload(
                client, selected["id"], header, body,
                media_path, media_type, last, speed
            )

        # ---------------- EXIT ----------------
        elif choice == "0":
            console.print("[bold yellow]👋 Exiting... Goodbye NADEEM![/bold yellow]")
            dline()
            break

        else:
            console.print("[red]❌ Invalid option. Choose 0, 1 or 2.[/red]")
            sline()

# ============================================================
# 11. MAIN
# ============================================================
async def main():
    show_logo()
    loading_bar("Initializing NADEEM system", 1.2)
    loading_bar("Preparing WhatsApp connection", 1.2)

    auth_dir = "./nadeem_auth"
    creds_path = os.path.join(auth_dir, "creds.json")
    already_paired = os.path.isfile(creds_path)

    phone = None
    if not already_paired:
        phone = get_phone()
    else:
        console.print("[green]✅ Saved session found! Connecting without pairing code...[/green]")
        sline()

    client, groups_cache = await connect_whatsapp(phone)
    if not client:
        console.print("[red]❌ Could not connect to WhatsApp.[/red]")
        return

    console.print("[bold green]✅ Connected! Opening Main Menu...[/bold green]")
    dline()

    try:
        await main_menu(client, groups_cache)
    except KeyboardInterrupt:
        console.print("\n[red]⏹ Stopped by user.[/red]")
    except Exception as e:
        console.print(f"[red]❌ Error: {e}[/red]")

if __name__ == "__main__":
    asyncio.run(main())
