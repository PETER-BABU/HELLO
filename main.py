#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WhatsApp Pairing Tool — Full Working Edition (pyleys)
Auto-install + Rainbow Logo + Animations + Auto-Retry + Session Save
"""

import subprocess, sys, os, time, asyncio

# ============================================================
# 1. AUTO-INSTALL (Termux-friendly)
# ============================================================
def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

def setup():
    print("📦 Setting up Termux environment...")
    if os.path.exists("/data/data/com.termux"):
        run("pkg update -y && pkg install -y python python-pip rust binutils clang openssl libffi python-cryptography")
    # Install pyleys WITHOUT rebuilding cryptography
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
    console.print(Align.center(Text("⚡ WhatsApp 🤍 Pairing Toolss ⚡", style="bold magenta")))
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
        # जैसे ही QR आता है, हम पेयरिंग कोड रिक्वेस्ट करते हैं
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
            console.print("[bold green]🎉 PAIRED AND CONNECTED! Session saved.[/bold green]")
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

    # सेशन ज़िंदा रखें
    await asyncio.Event().wait()

# ============================================================
# 7. MAIN
# ============================================================
if __name__ == "__main__":
    show_logo()
    loading_bar("Initializing NADEEM system", 1.5)
    loading_bar("Preparing WhatsApp connection", 1.5)
    phone = get_phone()
    try:
        asyncio.run(pair_whatsapp(phone))
    except KeyboardInterrupt:
        console.print("\n[red]⏹ Stopped by user.[/red]")
    except Exception as e:
        console.print(f"[red]❌ Fatal error: {e}[/red]")
