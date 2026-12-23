#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WhatsApp Pairing & Bulk Sender Tool — Fixed Group Fetch + Uniform UI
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
console = Console(width=62)  # फिक्स कंसोल चौड़ाई ताकि सब कुछ एक साइज में दिखे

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
    """हमेशा एक ही चौड़ाई का Panel बनाता है."""
    return Panel.fit(content, border_style=border_style, title=title, width=BOX_WIDTH, padding=(1, 2))

def make_table(title, columns, rows):
    """हमेशा एक ही चौड़ाई की Table बनाता है."""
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
    console.print(make_panel(
        "[bold yellow]📱 Enter your WhatsApp number[/bold yellow]\n"
        "[dim]Format: Country code + number (no +, spaces, or dashes)[/dim]\n"
        "[dim]Example: 919876543210 (India)[/dim]"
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
    console.print(f"[bold yellow]📂 {desc}[/bold yellow]")
    sline()
    temp_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}.bin")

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

    while True:
        path = console.input("[bold yellow]➤ Enter full file path: [/bold yellow]").strip()
        if os.path.isfile(path):
            sline()
            return path
        console.print("[red]❌ File not found. Try again.[/red]")
        sline()

def load_message_payload():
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
# 7. GROUP EXTRACTION FROM STORE/CACHE
# ============================================================
def extract_groups_from_store(client):
    """
    pyleys लोकल कैश (client.store) और chats से सभी ग्रुप्स (@g.us) निकालता है.
    """
    groups = {}
    seen_sources = []

    def add_entry(gid, gname=None):
        gid = str(gid)
        if "@g.us" in gid and gid not in groups:
            groups[gid] = {"id": gid, "name": str(gname or gid)}

    # 1) client.store.chats / client.store.groups
    store = getattr(client, "store", None)
    if store:
        seen_sources.append("store")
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

    # 2) client.chats (कुछ वर्ज़न में सीधे होता है)
    chats = getattr(client, "chats", None)
    if chats:
        seen_sources.append("client.chats")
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

    # 3) client.metadata / client.contacts (बैकअप)
    for attr in ["metadata", "contacts"]:
        obj = getattr(client, attr, None)
        if isinstance(obj, dict):
            for k, v in obj.items():
                if "@g.us" in str(k):
                    add_entry(k, v.get("name") if isinstance(v, dict) else None)

    console.print(f"[dim]🔍 Group sources checked: {seen_sources or ['none']}[/dim]")
    return list(groups.values())

# ============================================================
# 8. PAIRING & CONNECTION
# ============================================================
async def connect_whatsapp(phone_number=None):
    from pyleys import Devices, SocketConfig, make_wa_client

    console.print(make_panel("[bold cyan]🔗 Connecting to WhatsApp servers...[/bold cyan]", border_style="blue"))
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
    live_groups = {}

    # लाइव इवेंट्स से ग्रुप्स इकट्ठा करें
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
                console.print(make_panel(
                    f"[bold green]✅ YOUR PAIRING CODE[/bold green]\n\n"
                    f"[bold white on blue]    {code}    [/bold white on blue]\n\n"
                    f"[dim]Enter this code in WhatsApp → Linked Devices → Link with phone number[/dim]",
                    border_style="green"
                ))
                dline()
                console.print("[bold magenta]⚠ Keep this terminal open until pairing completes![/bold magenta]")
                sline()
            except Exception as e:
                console.print(f"[red]❌ Pairing request failed: {e}[/red]")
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
            console.print("[bold yellow]⏳ Requesting pairing code...[/bold yellow]")
            sline()
            code = await client.request_pairing_code(phone_number)
            dline()
            console.print(make_panel(
                f"[bold green]✅ YOUR PAIRING CODE[/bold green]\n\n"
                f"[bold white on blue]    {code}    [/bold white on blue]\n\n"
                f"[dim]Enter this code in WhatsApp → Linked Devices → Link with phone number[/dim]",
                border_style="green"
            ))
            dline()
            console.print("[bold magenta]⚠ Keep this terminal open until pairing completes![/bold magenta]")
            sline()
        except Exception as e:
            console.print(f"[red]❌ Pairing request failed: {e}[/red]")
            sline()

    try:
        await asyncio.wait_for(paired.wait(), timeout=180)
    except asyncio.TimeoutError:
        console.print("[red]❌ Connection timed out.[/red]")
        return None, {}

    await asyncio.sleep(4)  # कैश सिंक होने दें
    return client, live_groups

# ============================================================
# 9. SMART GROUP FETCH (STORE + LIVE EVENTS)
# ============================================================
async def fetch_groups_smart(client, live_groups):
    """store + live events दोनों से ग्रुप्स निकालता है."""
    console.print("[dim]⏳ Syncing groups from local store...[/dim]")
    await asyncio.sleep(2)  # cache sync

    stored = extract_groups_from_store(client)
    combined = dict(live_groups)
    for g in stored:
        combined[g["id"]] = g

    if not combined:
        console.print("[yellow]⚠ No groups found in store yet. Trying live event refresh...[/yellow]")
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
# 11. MENU
# ============================================================
async def main_menu(client, live_groups):
    while True:
        dline()
        console.print(make_panel(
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

            groups = await fetch_groups_smart(client, live_groups)
            if not groups:
                console.print("[red]❌ No groups found.[/red]")
                console.print("[dim]💡 Tip: WhatsApp में किसी ग्रुप में एक मैसेज भेजें, फिर दोबारा कोशिश करें.[/dim]")
                sline()
                continue

            # टेबल में दिखाएँ (फिक्स चौड़ाई)
            rows = []
            for i, g in enumerate(groups, 1):
                rows.append((str(i), g["name"][:28], g["id"][:28]))
            console.print(make_table("Your WhatsApp Groups", [("#", "dim"), ("Group Name", "cyan"), ("Group UID", "green")], rows))
            sline()

            # ग्रुप सेलेक्ट करें
            selected = None
            while not selected:
                sel = console.input("[bold green]➤ Select Group # or UID: [/bold green]").strip()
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
                    console.print("[red]❌ Invalid selection. Try again.[/red]")
                    sline()

            console.print(f"[green]✅ Group Selected: {selected['name']}[/green]")
            console.print(f"[green]🆔 UID: {selected['id']}[/green]")
            sline()

            header = ask_header_name()
            body, media_path, media_type = load_message_payload()
            speed = ask_speed()
            last = ask_last_name()

            await send_payload(client, selected["id"], header, body, media_path, media_type, last, speed)

        # ---------------- EXIT ----------------
        elif choice == "0":
            console.print("[bold yellow]👋 Exiting... Goodbye NADEEM![/bold yellow]")
            dline()
            break

        else:
            console.print("[red]❌ Invalid option. Choose 0, 1 or 2.[/red]")
            sline()

# ============================================================
# 12. MAIN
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

    client, live_groups = await connect_whatsapp(phone)
    if not client:
        console.print("[red]❌ Could not connect to WhatsApp.[/red]")
        return

    console.print("[bold green]✅ Connected! Opening Main Menu...[/bold green]")
    dline()

    try:
        await main_menu(client, live_groups)
    except KeyboardInterrupt:
        console.print("\n[red]⏹ Stopped by user.[/red]")
    except Exception as e:
        console.print(f"[red]❌ Error: {e}[/red]")

if __name__ == "__main__":
    asyncio.run(main())
