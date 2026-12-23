#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WhatsApp Pairing Tool - Auto-Fallback Edition
pyleys → pyaileys fallback + Rainbow Logo + Full Animations
"""

import subprocess, sys, os, time, asyncio

# ============================================================
# 1. AUTO-INSTALL & LIBRARY DETECTION
# ============================================================

def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

def ensure_library():
    """Try pyleys, fallback to pyaileys."""
    # Check if pyleys is importable
    try:
        import pyleys
        print("✅ pyleys already installed.")
        return "pyleys"
    except ImportError:
        pass

    print("📦 Installing pyleys (pre-release)...")
    r = run(f"{sys.executable} -m pip install pyleys --pre --quiet --break-system-packages")
    if r.returncode == 0:
        try:
            import pyleys
            print("✅ pyleys installed successfully.")
            return "pyleys"
        except ImportError:
            pass

    print("⚠️ pyleys install failed, trying pyaileys...")
    r = run(f"{sys.executable} -m pip install pyaileys --quiet --break-system-packages")
    if r.returncode == 0:
        try:
            import pyaileys
            print("✅ pyaileys installed successfully.")
            return "pyaileys"
        except ImportError:
            pass

    print("❌ Could not install any WhatsApp library.")
    return None

# Install system packages only if in Termux
if os.path.exists("/data/data/com.termux"):
    print("📦 Updating system packages...")
    run("pkg update -y && pkg install -y python python-pip git")
    print("✅ System packages ready.\n")

# Install rich & colorama if missing
for pkg in ["rich", "colorama"]:
    try:
        __import__(pkg)
    except ImportError:
        run(f"{sys.executable} -m pip install {pkg} --quiet --break-system-packages")

# ============================================================
# 2. IMPORTS
# ============================================================
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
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

RAINBOW = [Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN, Fore.BLUE, Fore.MAGENTA, Fore.LIGHTRED_EX, Fore.LIGHTCYAN_EX]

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
    console.print(Align.center(Text("⚡ WhatsApp Pairing Tool ⚡", style="bold magenta")))
    console.print(Align.center(Text("Powered by NADEEM", style="dim italic")))
    console.print()
    time.sleep(0.5)

# ============================================================
# 4. LOADING ANIMATIONS
# ============================================================

def loading_bar(message, duration=1.5):
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), BarColumn(), TimeElapsedColumn(), transient=True) as progress:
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
# 5. WHATSAPP PAIRING LOGIC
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

async def pair_with_pyleys(phone):
    from pyleys import Devices, SocketConfig, make_wa_client
    console.print(Panel.fit("[bold cyan]🔗 Connecting via pyleys...[/bold cyan]", border_style="blue"))
    neon_spinner("Connecting to WhatsApp servers", 2.5)
    client = await make_wa_client(
        auth_folder="./nadeem_auth",
        config=SocketConfig(browser=Devices.mac_os.chrome(), country_code="IN")
    )
    await client.connect()
    await asyncio.sleep(3)
    console.print("[bold yellow]⏳ Requesting pairing code...[/bold yellow]")
    code = await client.request_pairing_code(phone)
    return code

async def pair_with_pyaileys(phone):
    from pyaileys import WhatsAppClient
    console.print(Panel.fit("[bold cyan]🔗 Connecting via pyaileys...[/bold cyan]", border_style="blue"))
    neon_spinner("Connecting to WhatsApp servers", 2.5)
    client, auth_state = await WhatsAppClient.from_auth_folder("./nadeem_auth")
    await client.connect()
    await asyncio.sleep(3)
    console.print("[bold yellow]⏳ Requesting pairing code...[/bold yellow]")
    # pyaileys may expose request_pairing_code on client
    code = await client.request_pairing_code(phone)
    return code

async def pair_whatsapp(phone, lib):
    if lib == "pyleys":
        code = await pair_with_pyleys(phone)
    else:
        code = await pair_with_pyaileys(phone)

    console.print()
    console.print(Panel.fit(
        f"[bold green]✅ YOUR PAIRING CODE[/bold green]\n\n"
        f"[bold white on blue]    {code}    [/bold white on blue]\n\n"
        f"[dim]Enter this code in WhatsApp → Linked Devices → Link with phone number[/dim]",
        border_style="green", padding=(1, 2)
    ))
    console.print("\n[bold magenta]⚠ Keep this terminal open until pairing completes![/bold magenta]")
    await asyncio.Event().wait()

# ============================================================
# 6. MAIN
# ============================================================

if __name__ == "__main__":
    show_logo()

    lib = ensure_library()
    if not lib:
        console.print("[red]❌ कोई भी WhatsApp लाइब्रेरी इंस्टॉल नहीं हो पाई। कृपया इंटरनेट कनेक्शन जाँचें और दोबारा प्रयास करें।[/red]")
        sys.exit(1)

    loading_bar("Initializing NADEEM system", 1.5)
    loading_bar("Preparing WhatsApp connection", 1.5)

    phone = get_phone()

    try:
        asyncio.run(pair_whatsapp(phone, lib))
    except KeyboardInterrupt:
        console.print("\n[red]⏹ Stopped by user.[/red]")
    except Exception as e:
        console.print(f"[red]❌ Fatal error: {e}[/red]")
