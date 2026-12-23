#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WhatsApp Pairing Tool — Full Working Edition
Pure-Python (waeys) + Rainbow Logo + Animations + Auto-Retry
"""

import subprocess, sys, os, time, asyncio

# ============================================================
# 1. AUTO-INSTALL PACKAGES
# ============================================================

def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

def install_packages():
    print("📦 Installing required packages...")
    # System packages (Termux only)
    if os.path.exists("/data/data/com.termux"):
        run("pkg update -y && pkg install -y python python-pip git")
    # Python packages
    for pkg in ["waeys", "rich", "colorama", "websockets"]:
        print(f"   ⏳ Installing {pkg}...")
        run(f"{sys.executable} -m pip install {pkg} --quiet --break-system-packages")
    print("✅ Packages ready.\n")

# Install only if waeys missing
try:
    import WAeys
except ImportError:
    install_packages()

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

RAINBOW = [
    Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN,
    Fore.BLUE, Fore.MAGENTA, Fore.LIGHTRED_EX, Fore.LIGHTCYAN_EX
]

def show_logo():
    """Display NADEEM logo in rainbow colors with slow-print."""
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
# 4. LOADING ANIMATIONS
# ============================================================

def loading_bar(message, duration=1.5):
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TimeElapsedColumn(),
        transient=True,
    ) as progress:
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
# 5. PHONE NUMBER INPUT
# ============================================================

def get_phone_number():
    console.print(Panel.fit(
        "[bold yellow]📱 Enter your WhatsApp number[/bold yellow]\n"
        "[dim]Format: Country code + number (no +, spaces, or dashes)[/dim]\n"
        "[dim]Example: 919876543210 (India)[/dim]",
        border_style="cyan"
    ))
    while True:
        number = console.input("[bold green]➤ Number: [/bold green]").strip()
        if number.isdigit() and len(number) >= 10:
            return number
        console.print("[red]❌ Invalid number. Please enter digits only (10+ digits).[/red]")

# ============================================================
# 6. PAIRING LOGIC (waeys)
# ============================================================

async def pair_whatsapp(phone_number):
    """Request pairing code using waeys with retry."""
    from WAeys.Defaults.index import default_connection_config
    from WAeys.Utils.auth_utils import init_auth_creds, make_file_key_store
    from WAeys.Utils.browser_utils import Browsers
    from WAeys.Socket.socket import make_socket

    attempt = 1
    while True:
        console.print(Panel.fit(
            f"[bold cyan]🔗 Pairing Attempt #{attempt}[/bold cyan]\n"
            "[dim]Connecting to WhatsApp servers...[/dim]",
            border_style="blue"
        ))
        neon_spinner("Connecting to WhatsApp", 2.5)

        # Fresh auth state each attempt
        auth = {
            'creds': init_auth_creds(),
            'keys': make_file_key_store()
        }

        config = default_connection_config()
        config['auth'] = auth
        config['browser'] = Browsers.macOS('Safari')
        config['keepAliveIntervalMs'] = 5000  # crucial during pairing
        config['logger'].level = 'info'

        sock = make_socket(config)
        ev = sock['ev']
        done = asyncio.Event()
        code_requested = False

        async def on_conn(update):
            nonlocal code_requested
            if update.get('qr') and not code_requested:
                code_requested = True
                try:
                    code = await sock['requestPairingCode'](phone_number)
                    console.print()
                    console.print(Panel.fit(
                        f"[bold green]✅ YOUR PAIRING CODE[/bold green]\n\n"
                        f"[bold white on blue]    {code}    [/bold white on blue]\n\n"
                        f"[dim]Enter this code in WhatsApp → Linked Devices → "
                        f"Link with phone number[/dim]",
                        border_style="green",
                        padding=(1, 2)
                    ))
                    console.print("\n[bold magenta]⚠ Keep this terminal open![/bold magenta]")
                except Exception as err:
                    console.print(f"[red]❌ Pairing request failed: {err}[/red]")
            if update.get('connection') == 'open':
                console.print("[bold green]✅ PAIRED AND CONNECTED![/bold green]")
                done.set()

        ev.on('connection.update', lambda u: asyncio.ensure_future(on_conn(u)))

        try:
            await asyncio.wait_for(done.wait(), timeout=120)
            # Wait a bit for prekeys to upload
            await asyncio.sleep(5)
            console.print("[bold green]🎉 Session saved. You can close this terminal or keep it running.[/bold green]")
            return
        except asyncio.TimeoutError:
            console.print("[red]⏰ Timed out waiting for pairing. Retrying...[/red]")
        except Exception as e:
            console.print(f"[red]❌ Error: {e}[/red]")
        finally:
            try:
                await sock['end']()
            except:
                pass

        attempt += 1
        console.print(f"[yellow]🔄 Retrying in 3 seconds... (Attempt {attempt})[/yellow]\n")
        await asyncio.sleep(3)

# ============================================================
# 7. MAIN
# ============================================================

if __name__ == "__main__":
    show_logo()
    loading_bar("Initializing NADEEM system", 1.5)
    loading_bar("Preparing WhatsApp connection", 1.5)

    phone = get_phone_number()

    try:
        asyncio.run(pair_whatsapp(phone))
    except KeyboardInterrupt:
        console.print("\n[red]⏹ Stopped by user.[/red]")
    except Exception as e:
        console.print(f"[red]❌ Fatal error: {e}[/red]")
