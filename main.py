#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WhatsApp Pairing Tool — Full Working Edition (pyleys)
Features:
  - Rainbow NADEEM Logo + Animations
  - Phone-number pairing with success display
  - Option 1: Send to a single WhatsApp number
  - Option 2: List all groups (name + UID) and send to selected group
  - Header name, message file, and speed (seconds) per message
"""

import subprocess, sys, os, time, asyncio, json

# ============================================================
# 1. AUTO-INSTALL (Termux-friendly)
# ============================================================
def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

def setup():
    print("📦 Setting up Termux environment...")
    if os.path.exists("/data/data/com.termux"):
        run("pkg update -y && pkg install -y python python-pip rust binutils clang openssl libffi python-cryptography")
    run(f"{sys.executable} -m pip install pyleys --no-deps --quiet --break-system-packages")
    for pkg in ["websockets", "protobuf", "rich", "colorama"]:
        run(f"{sys.executable} -m pip install {pkg} --quiet --break-system-packages")
    print("✅ Environment ready.\n")

try:
    import pyleys
except ImportError:
    setup()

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
        for char in line:
            sys.stdout.write(color + Style.BRIGHT + char + Style.RESET_ALL)
            sys.stdout.flush()
            time.sleep(0.001)
        print()
    print()
    console.print(Align.center(Text("⚡ WhatsApp Pairing Toolss ⚡", style="bold magenta")))
    console.print(Align.center(Text("Powered by NADEEM", style="dim italic")))
    console.print()
    time.sleep(0.5)

# ============================================================
# 4. ANIMATIONS
# ============================================================
def loading_bar(message, duration=1.5):
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
                  BarColumn(), TimeElapsedColumn(), transient=True) as progress:
        progress.add_task(f"[cyan]{message}", total=None)
        time.sleep(duration)
    console.print(f"✅ {message} complete.\n", style="bold green")

def neon_spinner(message, duration=2.0):
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end = time.time() + duration
    i = 0
    while time.time() < end:
        sys.stdout.write(f"\r{Fore.CYAN}{frames[i % len(frames)]}{Style.RESET_ALL} {message}")
        sys.stdout.flush()
        i += 1
        time.sleep(0.1)
    sys.stdout.write("\r" + " " * (len(message) + 10) + "\r")
    console.print(f"✅ {message} done.", style="bold green")

# ============================================================
# 5. PHONE INPUT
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
        console.print("[red]❌ Invalid number. Please enter digits only (10+ digits).[/red]")

# ============================================================
# 6. PAIRING LOGIC (pyleys)
# ============================================================
async def pair_whatsapp(phone_number):
    from pyleys import Devices, SocketConfig, make_wa_client

    console.print(Panel.fit("[bold cyan]🔗 Connecting to WhatsApp servers...[/bold cyan]", border_style="blue"))
    neon_spinner("Connecting to WhatsApp", 2.5)

    client = await make_wa_client(
        auth_folder="./nadeem_auth",
        config=SocketConfig(
            browser=Devices.mac_os.chrome(),
            country_code="IN"  # अपना देश कोड बदलें: IN, PK, BD, US आदि
        )
    )

    code_requested = False
    paired = asyncio.Event()

    async def on_update(update):
        nonlocal code_requested
        if getattr(update, "connection", None):
            console.print(f"🔗 Connection status: [cyan]{update.connection}[/cyan]")
        if getattr(update, "qr", None) and not code_requested:
            code_requested = True
            try:
                console.print("[bold yellow]⏳ Requesting pairing code...[/bold yellow]")
                code = await client.request_pairing_code(phone_number)
                console.print()
                console.print(Panel.fit(
                    f"[bold green]✅ YOUR PAIRING CODE[/bold green]\n\n"
                    f"[bold white on blue]    {code}    [/bold white on blue]\n\n"
                    f"[dim]Enter this code in WhatsApp → Linked Devices → "
                    f"Link with phone number[/dim]",
                    border_style="green", padding=(1, 2)
                ))
                console.print("\n[bold magenta]⚠ Keep this terminal open until pairing completes![/bold magenta]")
            except Exception as e:
                console.print(f"[red]❌ Pairing request failed: {e}[/red]")
        if getattr(update, "connection", None) == "open":
            console.print("[bold green]🎉 PAIRING SUCCESSFUL! Session saved.[/bold green]")
            paired.set()

    client.on("connection.update", on_update)

    await client.connect()

    # अगर 5 सेकंड में QR इवेंट न आए, तो सीधे कोड रिक्वेस्ट करें
    await asyncio.sleep(5)
    if not code_requested:
        code_requested = True
        try:
            console.print("[bold yellow]⏳ Requesting pairing code...[/bold yellow]")
            code = await client.request_pairing_code(phone_number)
            console.print()
            console.print(Panel.fit(
                f"[bold green]✅ YOUR PAIRING CODE[/bold green]\n\n"
                f"[bold white on blue]    {code}    [/bold white on blue]\n\n"
                f"[dim]Enter this code in WhatsApp → Linked Devices → Link with phone number[/dim]",
                border_style="green", padding=(1, 2)
            ))
            console.print("\n[bold magenta]⚠ Keep this terminal open until pairing completes![/bold magenta]")
        except Exception as e:
            console.print(f"[red]❌ Pairing request failed: {e}[/red]")

    # सेशन ज़िंदा रखें जब तक पेयरिंग पूरी न हो जाए
    await paired.wait()
    console.print("[bold green]✅ Connected. You can now use the menu below.[/bold green]")
    return client

# ============================================================
# 7. GROUP FETCHING
# ============================================================
async def fetch_all_groups(client):
    """सारे WhatsApp groups (name + UID) लाकर लौटाता है।"""
    try:
        # pyleys में group list लाने का तरीका
        groups = await client.fetch_groups()
        return groups
    except AttributeError:
        # अगर fetch_groups मौजूद नहीं है तो fetch_community_groups या
        # किसी और तरीके से कोशिश करें
        console.print("[yellow]⚠️ fetch_groups() not found. Trying alternative...[/yellow]")
        try:
            # कुछ वर्ज़न में get_groups() हो सकता है
            groups = await client.get_groups()
            return groups
        except Exception as e:
            console.print(f"[red]❌ Could not fetch groups: {e}[/red]")
            return []
    except Exception as e:
        console.print(f"[red]❌ Error fetching groups: {e}[/red]")
        return []

# ============================================================
# 8. SEND MESSAGE
# ============================================================
async def send_to_number(client, target_number, header_name, message_text, speed):
    """एक नंबर पर मैसेज भेजें (with header name prefix if provided)."""
    jid = f"{target_number}@s.whatsapp.net"
    full_text = f"{header_name}\n\n{message_text}" if header_name else message_text

    console.print(f"\n📤 Sending to [cyan]{target_number}[/cyan]...")
    try:
        await client.send_message(jid, {"text": full_text})
        console.print(f"[green]✅ Sent to {target_number}[/green]")
    except Exception as e:
        console.print(f"[red]❌ Failed to send to {target_number}: {e}[/red]")
    await asyncio.sleep(speed)

async def send_to_group(client, group_jid, header_name, message_text, speed):
    """एक ग्रुप पर मैसेज भेजें।"""
    full_text = f"{header_name}\n\n{message_text}" if header_name else message_text

    console.print(f"\n📤 Sending to group [cyan]{group_jid}[/cyan]...")
    try:
        await client.send_message(group_jid, {"text": full_text})
        console.print(f"[green]✅ Sent to group {group_jid}[/green]")
    except Exception as e:
        console.print(f"[red]❌ Failed to send to group {group_jid}: {e}[/red]")
    await asyncio.sleep(speed)

# ============================================================
# 9. USER INPUT HELPERS
# ============================================================
def ask_header_name():
    return console.input("[bold yellow]➤ Header name (optional): [/bold yellow]").strip()

def ask_message_file():
    while True:
        path = console.input("[bold yellow]➤ Path to message file (.txt): [/bold yellow]").strip()
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                return f.read().strip()
        console.print("[red]❌ File not found. Please enter a valid path.[/red]")

def ask_speed():
    while True:
        val = console.input("[bold yellow]➤ Speed (seconds between messages): [/bold yellow]").strip()
        try:
            s = float(val)
            if s >= 0:
                return s
        except ValueError:
            pass
        console.print("[red]❌ Invalid speed. Enter a number >= 0.[/red]")

def ask_target_number():
    while True:
        num = console.input("[bold green]➤ Target number (country code + number): [/bold green]").strip()
        if num.isdigit() and len(num) >= 10:
            return num
        console.print("[red]❌ Invalid number. Digits only (10+).[/red]")

# ============================================================
# 10. MENU
# ============================================================
async def main_menu(client):
    while True:
        console.print(Panel.fit(
            "[bold cyan]MAIN MENU[/bold cyan]\n\n"
            "[bold white]1.[/bold white] Send to a single number\n"
            "[bold white]2.[/bold white] Select a group from your WhatsApp groups\n"
            "[bold white]0.[/bold white] Exit",
            border_style="blue"
        ))
        choice = console.input("[bold green]➤ Select option: [/bold green]").strip()

        if choice == "1":
            target = ask_target_number()
            header = ask_header_name()
            msg_text = ask_message_file()
            speed = ask_speed()
            await send_to_number(client, target, header, msg_text, speed)

        elif choice == "2":
            console.print("\n⏳ Fetching your WhatsApp groups...")
            groups = await fetch_all_groups(client)
            if not groups:
                console.print("[red]❌ No groups found or could not fetch groups.[/red]")
                continue

            # Display groups in a table
            table = Table(title="Your WhatsApp Groups", show_header=True, header_style="bold magenta")
            table.add_column("#", style="dim")
            table.add_column("Group Name", style="cyan")
            table.add_column("Group UID", style="green")

            for idx, g in enumerate(groups, 1):
                name = getattr(g, "subject", None) or getattr(g, "name", None) or str(g)
                uid = getattr(g, "id", None) or getattr(g, "jid", None) or str(g)
                table.add_row(str(idx), str(name), str(uid))

            console.print(table)

            # Ask user to select a group by number
            while True:
                try:
                    sel = int(console.input("[bold green]➤ Select group #: [/bold green]").strip())
                    if 1 <= sel <= len(groups):
                        selected = groups[sel - 1]
                        group_jid = getattr(selected, "id", None) or getattr(selected, "jid", None) or str(selected)
                        group_name = getattr(selected, "subject", None) or getattr(selected, "name", None) or group_jid
                        console.print(f"[green]✅ Selected: {group_name} ({group_jid})[/green]")
                        break
                    else:
                        console.print("[red]❌ Invalid selection. Try again.[/red]")
                except ValueError:
                    console.print("[red]❌ Enter a valid number.[/red]")

            header = ask_header_name()
            msg_text = ask_message_file()
            speed = ask_speed()
            await send_to_group(client, group_jid, header, msg_text, speed)

        elif choice == "0":
            console.print("[bold yellow]👋 Exiting. Goodbye![/bold yellow]")
            break
        else:
            console.print("[red]❌ Invalid option. Please select 0, 1, or 2.[/red]")

# ============================================================
# 11. MAIN
# ============================================================
async def main():
    show_logo()
    loading_bar("Initializing NADEEM system", 1.5)
    loading_bar("Preparing WhatsApp connection", 1.5)

    phone = get_phone()

    try:
        client = await pair_whatsapp(phone)
    except Exception as e:
        console.print(f"[red]❌ Fatal error during pairing: {e}[/red]")
        return

    try:
        await main_menu(client)
    except KeyboardInterrupt:
        console.print("\n[red]⏹ Stopped by user.[/red]")
    except Exception as e:
        console.print(f"[red]❌ Error in menu: {e}[/red]")

if __name__ == "__main__":
    asyncio.run(main())
