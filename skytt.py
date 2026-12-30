import sys
import re
import json
import time
import argparse
import requests
from colorama import init, Fore, Style

init(autoreset=True)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

GRADIENT = [Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN, Fore.MAGENTA]
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"
PROXIES = {}
TOR_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:128.0) Gecko/20100101 Firefox/128.0"
DATA_ID = "__UNIVERSAL_DATA_FOR_REHYDRATION__"
DEBUG = False


def note(label: str, exc: Exception = None) -> None:
    if not DEBUG:
        return
    detail = f"  ({type(exc).__name__}: {exc})" if exc else ""
    print(f"{Fore.LIGHTBLACK_EX}    [debug] {label}{detail}{Style.RESET_ALL}")

RAW = r"""[0;37;48;2;0;0;0m   [0;90;48;2;0;0;0m▄[0;36;48;2;0;0;0m▄[0;90;48;2;0;0;0m▄▄▄▄▄▄▄▄[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▄▄▄▄▄▄[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▄▄▄▄▄▄[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▄▄▄▄▄▄[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▄▄▄▄▄▄[0;37;48;2;0;0;0m      [0;90;48;2;0;0;0m▄▄▄▄▄▄▄▄▄[0;37;48;2;0;0;0m▄▄▄▄▄ [0;90;48;2;0;0;0m▄▄▄▄▄[0;37;48;2;0;0;0m▄ [0;90;48;2;0;0;0m▄▄▄▄▄▄[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▄▄▄▄▄▄[0;37;48;2;0;0;0m      [0;90;48;2;0;0;0m▄▄▄▄▄▄▄▄▄[0;37;48;2;0;0;0m▄▄▄▄▄   [0;90;48;2;0;0;0m▄▄▄▄▄▄▄▄▄[0;37;48;2;0;0;0m   [0;90;48;2;0;0;0m▄▄▄▄▄▄[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▄▄▄▄▄▄[0m
[0;90;48;2;0;0;0m▄[0;90;46m▀▄▄[0;90;48;2;0;0;0m░░░░░[0;31;48;2;0;0;0m░[0;90;48;2;0;0;0m░░[0;90;47m█[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m░[0;33;48;2;0;0;0m░[0;90;48;2;0;0;0m░░░[0;90;47m█[0;37;48;2;0;0;0m [0;90;47m█[0;90;48;2;0;0;0m░[0;31;48;2;0;0;0m░[0;90;48;2;0;0;0m░░[0;90;47m░[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m░[0;33;48;2;0;0;0m░[0;90;48;2;0;0;0m░░░[0;90;47m█[0;37;48;2;0;0;0m [0;90;47m█[0;90;48;2;0;0;0m░[0;31;48;2;0;0;0m░[0;90;48;2;0;0;0m░░[0;90;47m█[0;37;48;2;0;0;0m      [0;90;48;2;0;0;0m█[0;31;48;2;0;0;0m░░░░[0;33;48;2;0;0;0m░[0;31;48;2;0;0;0m░[0;90;48;2;0;0;0m░░░░[0;31;48;2;0;0;0m░░[0;90;47m▒[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m░[0;33;48;2;0;0;0m░[0;90;48;2;0;0;0m░░░[0;37;48;2;0;0;0m█ [0;90;48;2;0;0;0m░[0;33;48;2;0;0;0m░[0;90;48;2;0;0;0m░░░[0;90;47m█[0;37;48;2;0;0;0m [0;90;47m█[0;90;48;2;0;0;0m░[0;31;48;2;0;0;0m░[0;90;48;2;0;0;0m░░[0;90;47m░[0;37;48;2;0;0;0m      [0;90;48;2;0;0;0m█[0;31;48;2;0;0;0m░░░░[0;33;48;2;0;0;0m░[0;31;48;2;0;0;0m░[0;90;48;2;0;0;0m░░░░[0;31;48;2;0;0;0m░░[0;90;47m▒[0;37;48;2;0;0;0m  [0;90;48;2;0;0;0m█░░░░░░[0;31;48;2;0;0;0m░░░[0;90;47m▐[0;37;48;2;0;0;0m  [0;90;48;2;0;0;0m░[0;33;48;2;0;0;0m░[0;90;48;2;0;0;0m░░░[0;90;47m█[0;37;48;2;0;0;0m [0;90;47m█[0;90;48;2;0;0;0m░[0;31;48;2;0;0;0m░[0;90;48;2;0;0;0m░░[0;90;47m░[0m
[0;90;46m░[0;33;48;2;0;0;0m░░[0;90;48;2;0;0;0m░░[0;90;47m▀[0;37;48;2;0;0;0m▀[0;90;47m▓[0;31;48;2;0;0;0m░▒░░[0;90;47m▓[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m░[0;33;48;2;0;0;0m░░[0;90;48;2;0;0;0m░░[0;90;47m▓[0;37;48;2;0;0;0m [0;90;47m▓[0;31;48;2;0;0;0m░▒░░[0;97;47m░[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m░[0;33;48;2;0;0;0m░░[0;90;48;2;0;0;0m░░[0;90;47m▓[0;37;48;2;0;0;0m [0;90;47m▓[0;31;48;2;0;0;0m░▒░░[0;90;47m▓[0;37;48;2;0;0;0m      [0;90;48;2;0;0;0m█[0;90;41m▄[0;90;48;2;0;0;0m▓▀▒[0;33;48;2;0;0;0m░░[0;31;48;2;0;0;0m░[0;90;48;2;0;0;0m░[0;90;47m▓[0;37;48;2;0;0;0m▀[0;90;47m▒[0;37;41m▄▓[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m░[0;33;48;2;0;0;0m░░[0;90;48;2;0;0;0m░░[0;37;48;2;0;0;0m█ [0;90;48;2;0;0;0m░[0;33;48;2;0;0;0m░░[0;90;48;2;0;0;0m░░[0;90;47m▓[0;37;48;2;0;0;0m [0;90;47m▓[0;31;48;2;0;0;0m░▒░░[0;97;47m░[0;37;48;2;0;0;0m      [0;90;48;2;0;0;0m█[0;90;41m▄[0;90;48;2;0;0;0m▓▀▒[0;33;48;2;0;0;0m░░[0;31;48;2;0;0;0m░[0;90;48;2;0;0;0m░[0;90;47m▓[0;37;48;2;0;0;0m▀[0;90;47m▒[0;37;41m▄▓[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▐[0;33;48;2;0;0;0m░░[0;90;48;2;0;0;0m░░[0;90;47m▓[0;37;48;2;0;0;0m▀[0;90;47m▓[0;31;48;2;0;0;0m░░▒▓[0;37;48;2;0;0;0m▌ [0;90;48;2;0;0;0m░[0;33;48;2;0;0;0m░░[0;90;48;2;0;0;0m░░[0;90;47m▓[0;37;48;2;0;0;0m [0;90;47m▓[0;31;48;2;0;0;0m░▒░░[0;97;47m░[0m
[0;90;46m▒[0;33;48;2;0;0;0m▒░░[0;90;48;2;0;0;0m░[0;90;47m▒[0;37;48;2;0;0;0m [0;90;47m▒▀▀▀▀░[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▒[0;33;48;2;0;0;0m▒░░[0;90;48;2;0;0;0m░[0;90;47m▒[0;37;48;2;0;0;0m [0;90;47m▒[0;31;48;2;0;0;0m░▒▓▒[0;97;47m▒[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▒[0;33;48;2;0;0;0m▒░░[0;90;48;2;0;0;0m░[0;90;47m▒[0;37;48;2;0;0;0m [0;90;47m▒[0;31;48;2;0;0;0m░▒▓▒[0;90;47m░[0;37;48;2;0;0;0m          [0;90;48;2;0;0;0m▒[0;33;48;2;0;0;0m▒░░[0;31;48;2;0;0;0m░[0;90;47m░[0;37;48;2;0;0;0m     [0;90;48;2;0;0;0m▒[0;33;48;2;0;0;0m▒░░[0;90;48;2;0;0;0m░[0;37;48;2;0;0;0m█ [0;90;48;2;0;0;0m▒[0;33;48;2;0;0;0m▒░░[0;90;48;2;0;0;0m░[0;90;47m▒[0;37;48;2;0;0;0m [0;90;47m▒[0;31;48;2;0;0;0m░▒▓▒[0;97;47m▒[0;37;48;2;0;0;0m          [0;90;48;2;0;0;0m▒[0;33;48;2;0;0;0m▒░░[0;31;48;2;0;0;0m░[0;90;47m░[0;37;48;2;0;0;0m     [0;90;48;2;0;0;0m▒[0;33;48;2;0;0;0m▒░░[0;90;48;2;0;0;0m░[0;90;47m▒[0;37;48;2;0;0;0m [0;90;47m▒[0;31;48;2;0;0;0m░▒▓▒[0;90;47m░[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▒[0;33;48;2;0;0;0m▒░░[0;90;48;2;0;0;0m░[0;90;47m▒[0;37;48;2;0;0;0m [0;90;47m▒[0;31;48;2;0;0;0m░▒▓▒[0;97;47m▒[0m
[0;90;46m▓[0;33;48;2;0;0;0m▒▒░░[0;90;47m▄▀[0;37;48;2;0;0;0m▄▄[0;36;48;2;0;0;0m▄[0;90;48;2;0;0;0m▄[0;37;48;2;0;0;0m   [0;90;48;2;0;0;0m▒[0;33;48;2;0;0;0m▒▒░░[0;90;47m░[0;37;48;2;0;0;0m▄[0;90;47m░[0;31;48;2;0;0;0m▒▓▒[0;37;41m▄[0;97;48;2;0;0;0m▀[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▓[0;33;48;2;0;0;0m▒▒░░[0;90;47m░[0;37;48;2;0;0;0m▄[0;90;47m░[0;31;48;2;0;0;0m▒▓▒▒[0;97;47m░[0;37;48;2;0;0;0m          [0;90;48;2;0;0;0m▒[0;33;48;2;0;0;0m▒▒░░[0;37;48;2;0;0;0m▓     [0;90;48;2;0;0;0m▒[0;33;48;2;0;0;0m▒▒░░[0;37;48;2;0;0;0m█ [0;90;48;2;0;0;0m▒[0;33;48;2;0;0;0m▒▒░░[0;90;47m░[0;37;48;2;0;0;0m▄[0;90;47m░[0;31;48;2;0;0;0m▒▓▒[0;37;41m▄[0;97;48;2;0;0;0m▀[0;37;48;2;0;0;0m          [0;90;48;2;0;0;0m▒[0;33;48;2;0;0;0m▒▒░░[0;37;48;2;0;0;0m▓     [0;90;48;2;0;0;0m▒[0;33;48;2;0;0;0m▒▒░░[0;90;47m░[0;37;48;2;0;0;0m [0;90;47m░[0;31;48;2;0;0;0m▒▓▒▒[0;97;47m░[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▒[0;33;48;2;0;0;0m▒▒░░[0;90;47m░[0;37;48;2;0;0;0m▄[0;90;47m░[0;31;48;2;0;0;0m▒▓▒[0;37;41m▄[0;97;48;2;0;0;0m▀[0m
[0;90;46m▄▀[0;33;48;2;0;0;0m▒▒░[0;31;48;2;0;0;0m▓█▓▓▓[0;37;41m▀[0;90;46m▄[0;90;48;2;0;0;0m▄[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▓[0;33;48;2;0;0;0m▓▒▒░[0;31;48;2;0;0;0m▓█▓▓▓[0;37;41m▄[0;90;48;2;0;0;0m▌[0;37;48;2;0;0;0m  [0;90;48;2;0;0;0m█[0;33;48;2;0;0;0m▓▒▒░[0;31;48;2;0;0;0m▓█▓▓▓▒░[0;97;47m▒[0;37;48;2;0;0;0m          [0;90;48;2;0;0;0m▓[0;33;48;2;0;0;0m▓▒▒░[0;90;47m▒[0;37;48;2;0;0;0m     [0;90;48;2;0;0;0m▓[0;33;48;2;0;0;0m▓▒▒░[0;97;47m░[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▓[0;33;48;2;0;0;0m▓▒▒░[0;31;48;2;0;0;0m▓█▓▓▓[0;37;41m▄[0;90;48;2;0;0;0m▌[0;37;48;2;0;0;0m           [0;90;48;2;0;0;0m▓[0;33;48;2;0;0;0m▓▒▒░[0;90;47m▒[0;37;48;2;0;0;0m     [0;90;48;2;0;0;0m▓[0;33;48;2;0;0;0m▓▒▒░[0;97;47m░[0;37;48;2;0;0;0m [0;90;47m▒[0;31;48;2;0;0;0m▓▓▒░[0;97;47m▒[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▓[0;33;48;2;0;0;0m▓▒▒░[0;31;48;2;0;0;0m▓█▓▓▓[0;37;41m▄[0;90;48;2;0;0;0m▌[0;37;48;2;0;0;0m [0m
[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▀[0;36;48;2;0;0;0m▀[0;37;48;2;0;0;0m▀[0;90;47m▄▀[0;31;48;2;0;0;0m▓[0;90;47m█[0;31;48;2;0;0;0m▓▒░[0;90;41m▌[0;37;46m▓[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▓[0;33;48;2;0;0;0m▓▓▒▒[0;97;47m░[0;37;48;2;0;0;0m▀[0;90;47m█[0;31;48;2;0;0;0m▓▒░[0;37;41m▀[0;97;48;2;0;0;0m▄[0;37;48;2;0;0;0m [0;36;48;2;0;0;0m▀[0;37;48;2;0;0;0m▀▀▀[0;36;48;2;0;0;0m▀▀▀[0;90;46m░[0;31;48;2;0;0;0m▓▒░░[0;97;47m▓[0;37;48;2;0;0;0m          [0;90;48;2;0;0;0m▓[0;33;48;2;0;0;0m▓▓▒▒[0;90;47m░[0;37;48;2;0;0;0m     [0;90;48;2;0;0;0m▓[0;33;48;2;0;0;0m▓▓▒▒[0;97;47m░[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▓[0;33;48;2;0;0;0m▓▓▒▒[0;97;47m░[0;37;48;2;0;0;0m▀[0;90;47m█[0;31;48;2;0;0;0m▓▒░[0;37;41m▀[0;97;48;2;0;0;0m▄[0;37;48;2;0;0;0m          [0;90;48;2;0;0;0m▓[0;33;48;2;0;0;0m▓▓▒▒[0;90;47m░[0;37;48;2;0;0;0m     [0;90;48;2;0;0;0m▓[0;33;48;2;0;0;0m▓▓▒▒[0;97;47m░[0;37;48;2;0;0;0m [0;90;47m█[0;31;48;2;0;0;0m▓▒░░[0;97;47m▓[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▓[0;33;48;2;0;0;0m▓▓▒▒[0;97;47m░[0;37;48;2;0;0;0m▀[0;90;47m█[0;31;48;2;0;0;0m▓▒░[0;37;41m▀[0;97;48;2;0;0;0m▄[0m
[0;97;48;2;0;0;0m▄▄[0;37;48;2;0;0;0m▄▄▄▄[0;90;47m▄▓[0;31;48;2;0;0;0m█░░[0;90;47m▌[0;97;47m▓[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m█[0;33;48;2;0;0;0m█▓▓▒[0;97;47m▒[0;37;48;2;0;0;0m [0;90;47m▓[0;31;48;2;0;0;0m█░░[0;90;47m▌[0;97;47m▓[0;37;48;2;0;0;0m [0;90;47m▒[0;37;43m▀▀▀▀[0;97;47m▒[0;90;48;2;0;0;0m▄[0;90;46m▓[0;31;48;2;0;0;0m█░░[0;90;47m▌[0;97;47m▓[0;37;48;2;0;0;0m          [0;90;48;2;0;0;0m█[0;33;48;2;0;0;0m█▓▓▒[0;97;47m░[0;37;48;2;0;0;0m     [0;90;48;2;0;0;0m█[0;33;48;2;0;0;0m█▓▓▒[0;97;47m▒[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m█[0;33;48;2;0;0;0m█▓▓▒[0;97;47m▒[0;37;48;2;0;0;0m [0;90;47m▓[0;31;48;2;0;0;0m█░░[0;90;47m▌[0;97;47m▓[0;37;48;2;0;0;0m          [0;90;48;2;0;0;0m█[0;33;48;2;0;0;0m█▓▓▒[0;97;47m░[0;37;48;2;0;0;0m     [0;90;48;2;0;0;0m▐[0;33;48;2;0;0;0m█▓▓▒[0;97;47m▒[0;37;48;2;0;0;0m▄[0;90;47m▓[0;31;48;2;0;0;0m▒░░[0;90;47m▌[0;37;48;2;0;0;0m▌ [0;90;48;2;0;0;0m█[0;33;48;2;0;0;0m█▓▓▒[0;97;47m▒[0;37;48;2;0;0;0m [0;90;47m▓[0;31;48;2;0;0;0m█░░[0;90;47m▌[0;97;47m▓[0m
[0;97;48;2;0;0;0m█[0;33;48;2;0;0;0m██▓▓▓▓▒░[0;90;48;2;0;0;0m▒█[0;97;47m▐[0;90;47m▄[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m█[0;33;48;2;0;0;0m██▓▓[0;97;47m▓[0;37;48;2;0;0;0m [0;90;47m▒[0;31;48;2;0;0;0m▓░░[0;97;47m▐▓[0;37;48;2;0;0;0m [0;90;47m▓[0;33;48;2;0;0;0m██▓▓▓▓▓[0;31;48;2;0;0;0m▓░░[0;97;47m▐▓[0;37;48;2;0;0;0m          [0;90;48;2;0;0;0m█[0;33;48;2;0;0;0m██▓▓[0;97;47m▒[0;37;48;2;0;0;0m     [0;90;48;2;0;0;0m█[0;33;48;2;0;0;0m██▓▓[0;97;48;2;0;0;0m█[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m█[0;33;48;2;0;0;0m██▓▓[0;97;47m▓[0;37;48;2;0;0;0m [0;90;47m▒[0;31;48;2;0;0;0m▓░░[0;97;47m▐▓[0;37;48;2;0;0;0m          [0;90;48;2;0;0;0m█[0;33;48;2;0;0;0m██▓▓[0;97;47m▒[0;37;48;2;0;0;0m      [0;97;47m▐[0;33;48;2;0;0;0m█▓▓[0;31;48;2;0;0;0m▓▓▒░░░[0;97;47m▐[0;37;48;2;0;0;0m  [0;90;48;2;0;0;0m█[0;33;48;2;0;0;0m██▓▓[0;97;47m▓[0;37;48;2;0;0;0m [0;90;47m▒[0;31;48;2;0;0;0m▓░░[0;97;47m▐▓[0m
[0;97;48;2;0;0;0m▀▀[0;37;48;2;0;0;0m▀▀▀▀▀▀▀▀[0;36;48;2;0;0;0m▀▀[0;37;48;2;0;0;0m  [0;90;48;2;0;0;0m▀[0;37;48;2;0;0;0m▀▀[0;97;48;2;0;0;0m▀▀▀[0;37;48;2;0;0;0m ▀▀▀▀▀[0;97;48;2;0;0;0m▀[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▀[0;37;48;2;0;0;0m▀▀[0;97;48;2;0;0;0m▀▀[0;37;48;2;0;0;0m▀▀▀▀▀▀▀[0;97;48;2;0;0;0m▀[0;37;48;2;0;0;0m          [0;90;48;2;0;0;0m▀[0;37;48;2;0;0;0m▀▀▀[0;97;48;2;0;0;0m▀▀[0;37;48;2;0;0;0m     [0;90;48;2;0;0;0m▀[0;37;48;2;0;0;0m▀▀▀[0;97;48;2;0;0;0m▀▀[0;37;48;2;0;0;0m [0;90;48;2;0;0;0m▀[0;37;48;2;0;0;0m▀▀[0;97;48;2;0;0;0m▀▀▀[0;37;48;2;0;0;0m ▀▀▀▀▀[0;97;48;2;0;0;0m▀[0;37;48;2;0;0;0m          [0;90;48;2;0;0;0m▀[0;37;48;2;0;0;0m▀▀▀[0;97;48;2;0;0;0m▀▀[0;37;48;2;0;0;0m       ▀[0;97;48;2;0;0;0m▀▀▀[0;37;48;2;0;0;0m▀▀▀▀▀   [0;90;48;2;0;0;0m▀[0;37;48;2;0;0;0m▀▀[0;97;48;2;0;0;0m▀▀▀[0;37;48;2;0;0;0m ▀▀▀▀▀[0;97;48;2;0;0;0m▀[0m"""


def banner() -> None:
    art = RAW.replace("[0;", "\x1b[0;").replace("[0m", "\x1b[0m")
    print(art)
    print(f"{Fore.LIGHTBLACK_EX}        TikTok OSINT  //  made by sky eyes{Style.RESET_ALL}\n")


def enable_tor(port: int) -> None:
    global PROXIES, UA
    proxy = f"socks5h://127.0.0.1:{port}"
    PROXIES = {"http": proxy, "https": proxy, "port": port}
    UA = TOR_UA
    print(f"{Fore.MAGENTA}{Style.BRIGHT}[T] Tor routing ON  ->  {proxy}{Style.RESET_ALL}")
    print(f"{Fore.LIGHTBLACK_EX}      (Tor Browser = 9150, standalone tor = 9050){Style.RESET_ALL}\n")


def http_proxies():
    if PROXIES:
        return {"http": PROXIES["http"], "https": PROXIES["https"]}
    return None


def new_driver():
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options

    opts = Options()
    if PROXIES:
        chrome_proxy = PROXIES["http"].replace("socks5h://", "socks5://")
        opts.add_argument(f"--proxy-server={chrome_proxy}")
        opts.add_argument('--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE localhost')
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_argument("--disable-blink-features=AutomationControlled")
    return webdriver.Chrome(options=opts)


def login_via_browser():
    driver = new_driver()
    logged_in = False
    try:
        print(f"{Fore.YELLOW}[*] Opening TikTok in your browser...{Style.RESET_ALL}")
        driver.get("https://www.tiktok.com/login")
        print(f"{Fore.CYAN}[>] Log in (optional, but unlocks comment text).{Style.RESET_ALL}")
        input(f"{Fore.WHITE}[>] Press ENTER when ready...{Style.RESET_ALL}")
        cookies = {c["name"]: c["value"] for c in driver.get_cookies()}
        logged_in = bool(cookies.get("sessionid") or cookies.get("sessionid_ss") or cookies.get("ttwid"))
        if logged_in:
            print(f"{Fore.GREEN}[+] Browser session active. Comments unlocked for this run only.{Style.RESET_ALL}")
        driver.get("https://www.tiktok.com/")
        time.sleep(2)
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}[~] Cancelled.{Style.RESET_ALL}")
        driver.quit()
        driver = None
    return driver


class SKYTIKTOK:
    def __init__(self, username: str, driver=None):
        self.username = username
        self.driver = driver
        self.authenticated = bool(driver)
        self.s = requests.Session()
        self.s.headers.update({
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml,application/json,*/*",
            "Accept-Language": "en-US,en;q=0.9",
        })
        if PROXIES:
            self.s.proxies.update(http_proxies())

    def _extract_blob(self, html: str) -> dict:
        m = re.search(
            r'<script id="%s" type="application/json">(.*?)</script>' % re.escape(DATA_ID),
            html, re.S)
        if not m:
            raise Exception("Rehydration blob not found on the page. TikTok layout changed or blocked.")
        return json.loads(m.group(1))

    def resolve_user(self) -> dict:
        resp = self.s.get(f"https://www.tiktok.com/@{self.username}", timeout=25)
        if resp.status_code == 404:
            raise Exception(f"User '@{self.username}' not found.")
        resp.raise_for_status()
        blob = self._extract_blob(resp.text)
        scope = blob.get("__DEFAULT_SCOPE__", {})
        detail = scope.get("webapp.user-detail", {})
        info = detail.get("userInfo")
        if not info:
            raise Exception(f"No public data for '@{self.username}' (status {detail.get('statusCode')}).")
        return info

    def fetch_videos(self, info: dict) -> list:
        return info.get("itemList") or []

    def fetch_videos_browser(self, limit: int = 40) -> list:
        from selenium.webdriver.common.by import By

        vids = []
        seen = set()
        try:
            self.driver.get(f"https://www.tiktok.com/@{self.username}")
        except Exception as e:
            note("profile page load failed", e)
            return vids
        time.sleep(4.0)
        for _ in range(8):
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1.6)
            try:
                links = self.driver.find_elements(By.XPATH, '//a[contains(@href, "/video/")]')
            except Exception as e:
                note("video link scan failed", e)
                links = []
            for l in links:
                try:
                    h = l.get_attribute("href")
                except Exception:
                    continue
                if not h:
                    continue
                m = re.search(r"/video/(\d+)", h)
                if not m:
                    continue
                vid = m.group(1)
                if vid in seen:
                    continue
                seen.add(vid)
                try:
                    title = (l.get_attribute("aria-label") or "").strip()
                except Exception:
                    title = ""
                vids.append({"id": vid, "url": h, "desc": title})
                if len(vids) >= limit:
                    return vids
            try:
                btns = self.driver.find_elements(By.XPATH, '//button[contains(., "Load more")]')
                if btns:
                    btns[0].click()
                    time.sleep(1.6)
            except Exception as e:
                note("Load more click failed", e)
        return vids

    def scrape_video_stats(self, url: str) -> dict:
        from selenium.webdriver.common.by import By

        stats = {"likes": 0, "comments": 0, "shares": 0, "plays": 0}
        try:
            self.driver.get(url)
        except Exception as e:
            note("video page load failed", e)
        time.sleep(3.0)
        selectors = {
            "plays": '[data-e2e="video-views"], [data-e2e="video-player-views"], [data-e2e="browse-video-views"]',
            "likes": '[data-e2e="video-player-likes"], [data-e2e="video-likes"], [data-e2e="browse-video-likes"]',
            "comments": '[data-e2e="video-player-comments"], [data-e2e="video-comments-count"], [data-e2e="browse-video-comments"]',
            "shares": '[data-e2e="video-player-share"], [data-e2e="video-share"]',
        }
        for key, sel in selectors.items():
            try:
                for el in self.driver.find_elements(By.CSS_SELECTOR, sel):
                    t = el.text.strip()
                    if t:
                        stats[key] = self._parse_num(t)
                        break
                if stats[key] == 0:
                    note(f"{key}: selector matched no value for {url}")
            except Exception as e:
                note(f"{key}: selector failed", e)
        return stats

    @staticmethod
    def _parse_num(text: str) -> int:
        text = text.strip().lower()
        mult = 1
        if text.endswith("k"):
            mult = 1000
            text = text[:-1]
        elif text.endswith("m"):
            mult = 1_000_000
            text = text[:-1]
        elif text.endswith("b"):
            mult = 1_000_000_000
            text = text[:-1]
        num = re.sub(r"[^0-9.]", "", text)
        if not num:
            return 0
        try:
            return int(float(num) * mult)
        except Exception:
            return 0

    def fetch_comments_browser(self, url: str) -> list:
        from selenium.webdriver.common.by import By

        try:
            self.driver.get(url)
        except Exception as e:
            note("comment page load failed", e)
        time.sleep(3.5)
        for _ in range(5):
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1.6)

        xpaths = [
            '//div[contains(@data-e2e,"comment-level-1")]',
            '//div[contains(@data-e2e,"commentItem")]',
            '[data-e2e="comment-list"]//li',
            '[data-e2e="comment-list"]//div[contains(@class,"ItemHeader")]/following-sibling::div[1]',
            '//div[contains(@class,"CommentItem")]',
            '[data-e2e="comment-level-1"] span[dir="auto"]',
        ]
        nodes = []
        for xp in xpaths:
            try:
                nodes = self.driver.find_elements(By.XPATH, xp)
            except Exception as e:
                note(f"comment xpath failed: {xp}", e)
                nodes = []
            if nodes:
                break
        if not nodes:
            note("no comment nodes matched any selector")
        comments = []
        for n in nodes:
            try:
                raw_text = n.text
            except Exception as e:
                note("comment node text unreadable", e)
                continue
            cleaned = self._clean_comment(raw_text)
            if cleaned:
                comments.append({"text": cleaned[:220]})
        return comments

    @staticmethod
    def _clean_comment(raw: str) -> str:
        if not raw:
            return ""
        text = " ".join(raw.split())
        text = re.sub(r"\bSee translation\b", " ", text, flags=re.I)
        text = re.sub(r"\bView translation\b", " ", text, flags=re.I)
        text = re.sub(r"\bTranslation\b", " ", text, flags=re.I)
        text = re.sub(r"\bReply(?:s)?\b", " ", text, flags=re.I)
        text = re.sub(r"\s+\d[\d.,]*[KMB]?\s*(?:like|likes)\s*$", " ", text, flags=re.I)
        text = re.sub(r"^\s*\d[\d.,]*[KMB]?\s*(?:like|likes)\s*", " ", text, flags=re.I)
        text = re.sub(r"\s+[·•]\s*$", " ", text)
        text = " ".join(text.split())
        return text

    def run(self) -> None:
        print(f"{Style.BRIGHT}{Fore.WHITE}{'=' * 56}{Style.RESET_ALL}")
        mode = f"{Fore.GREEN}SESSION" if self.authenticated else f"{Fore.YELLOW}ANON"
        tag = f" {Fore.MAGENTA}+TOR{Style.RESET_ALL}" if PROXIES else ""
        print(f"{Fore.CYAN}[*] Target: {Fore.WHITE}{Style.BRIGHT}@{self.username}{tag}   {mode}{Style.RESET_ALL}")
        print(f"{Style.BRIGHT}{Fore.WHITE}{'=' * 56}{Style.RESET_ALL}\n")

        try:
            info = self.resolve_user()
        except Exception as e:
            print(f"{Fore.RED}[!] {Style.RESET_ALL}{e}")
            self._cleanup()
            sys.exit(1)

        user = info.get("user", {})
        stats = info.get("stats", {})
        private = user.get("privateAccount", False)
        print(f"{Fore.GREEN}[+] Profile resolved{Style.RESET_ALL}")
        print(f"    {Fore.CYAN}Name:     {Fore.WHITE}{user.get('nickname', 'N/A')}")
        print(f"    {Fore.CYAN}Handle:   {Fore.WHITE}@{user.get('uniqueId', self.username)}")
        print(f"    {Fore.CYAN}Sec UID:  {Fore.WHITE}{(user.get('secUid') or 'N/A')[:38]}")
        print(f"    {Fore.CYAN}Followers:{Fore.WHITE} {stats.get('followerCount', 0)}")
        print(f"    {Fore.CYAN}Following:{Fore.WHITE} {stats.get('followingCount', 0)}")
        print(f"    {Fore.CYAN}Videos:   {Fore.WHITE}{stats.get('videoCount', 0)}")
        print(f"    {Fore.CYAN}Likes:    {Fore.WHITE}{stats.get('heartCount', 0)}")
        print(f"    {Fore.CYAN}Private:  {Fore.WHITE}{private}")
        print(f"    {Fore.CYAN}Verified: {Fore.WHITE}{user.get('verified', False)}")
        bio = user.get("signature", "").replace("\n", " ")
        if bio:
            print(f"    {Fore.CYAN}Bio:      {Fore.WHITE}{bio[:140]}")
        print()

        if private:
            print(f"{Fore.RED}[!] Private account. Public scraping returns nothing beyond the shell profile.{Style.RESET_ALL}")
            self._cleanup()
            sys.exit(0)

        print(f"{Fore.YELLOW}[*] Enumerating videos (reels)...{Style.RESET_ALL}")
        blob_videos = self.fetch_videos(info)
        videos = blob_videos[:]
        source = "embedded blob"

        if self.authenticated:
            if videos:
                print(f"{Fore.CYAN}[>] Blob gave {len(videos)}. Cross-checking the browser for the full list...{Style.RESET_ALL}")
            browser_videos = self.fetch_videos_browser(limit=60)
            if browser_videos:
                by_id = {v.get("id"): v for v in videos if v.get("id")}
                merged = list(videos)
                for bv in browser_videos:
                    if bv.get("id") not in by_id:
                        merged.append(bv)
                if len(merged) > len(videos):
                    videos = merged
                    source = "blob + browser"
                else:
                    source = "browser" if not blob_videos else source
            elif not videos:
                note("browser enumeration returned nothing and blob had no itemList")

        if not videos:
            print(f"{Fore.YELLOW}[~] Video list is signed-server-side; anonymous mode returns profile stats only. Add --login to enumerate through the browser.{Style.RESET_ALL}")
            print()
            self._cleanup()
            return

        print(f"{Fore.GREEN}[+] Found {len(videos)} video(s) via {source}{Style.RESET_ALL}\n")

        total_likes = 0
        total_plays = 0
        total_comments = 0

        for idx, v in enumerate(videos, 1):
            inline_stats = v.get("stats", {}) or {}
            likes = inline_stats.get("diggCount", 0)
            plays = inline_stats.get("playCount", 0)
            ccount = inline_stats.get("commentCount", 0)
            desc = (v.get("desc") or v.get("caption") or "").replace("\n", " ")[:140]
            url = v.get("url") or f"https://www.tiktok.com/@{self.username}/video/{v.get('id','')}"

            if self.authenticated and not likes:
                scraped = self.scrape_video_stats(url)
                likes = scraped["likes"]
                ccount = scraped["comments"]
                plays = scraped["plays"]

            total_likes += likes
            total_plays += plays

            print(f"{Style.BRIGHT}{Fore.WHITE}{'-' * 56}{Style.RESET_ALL}")
            print(f"{Fore.MAGENTA}{Style.BRIGHT}  VIDEO #{idx}{Style.RESET_ALL}  {Fore.CYAN}id:{Fore.WHITE} {v.get('id','?')}")
            print(f"    {Fore.CYAN}Likes:    {Fore.WHITE}{likes}")
            print(f"    {Fore.CYAN}Plays:    {Fore.WHITE}{plays}")
            print(f"    {Fore.CYAN}Comments: {Fore.WHITE}{ccount}")
            if desc:
                print(f"    {Fore.CYAN}Caption:  {Fore.WHITE}{desc}")

            if not self.authenticated:
                print(f"    {Fore.YELLOW}    [~] Login required for comment text. Re-run with --login.{Style.RESET_ALL}")
                print()
                continue

            comments = self.fetch_comments_browser(url)
            if not comments:
                print(f"    {Fore.RED}    [!] No comment text retrieved.{Style.RESET_ALL}")
            else:
                print(f"    {Fore.GREEN}    [+] {len(comments)} comment(s):{Style.RESET_ALL}")
                total_comments += len(comments)
                for c in comments:
                    print(f"    {Fore.WHITE}    {c.get('text','')}")
            print()

        print(f"{Style.BRIGHT}{Fore.WHITE}{'=' * 56}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{Style.BRIGHT}[+] SUMMARY{Style.RESET_ALL}")
        print(f"    {Fore.CYAN}Videos analyzed:    {Fore.WHITE}{len(videos)}")
        print(f"    {Fore.CYAN}Total likes:        {Fore.WHITE}{total_likes}")
        print(f"    {Fore.CYAN}Total plays:        {Fore.WHITE}{total_plays}")
        print(f"    {Fore.CYAN}Comments extracted: {Fore.WHITE}{total_comments}")
        print(f"{Style.BRIGHT}{Fore.WHITE}{'=' * 56}{Style.RESET_ALL}\n")
        self._cleanup()

    def _cleanup(self) -> None:
        if self.driver:
            try:
                self.driver.quit()
            except Exception as e:
                note("driver cleanup failed", e)


def main():
    global DEBUG
    parser = argparse.ArgumentParser(
        description="SKYTIKTOK - TikTok OSINT",
        epilog="Cookies from --login are held in memory for the current run only. Nothing is written to disk.",
    )
    parser.add_argument("username", help="Target TikTok username (without @)")
    parser.add_argument("--login", action="store_true",
                        help="Open a browser, log in, unlock full video listing + comment text (memory only)")
    parser.add_argument("--tor", action="store_true",
                        help="Route the browser and all requests through a local Tor SOCKS proxy")
    parser.add_argument("--tor-port", type=int, default=9150,
                        help="Tor SOCKS port (9150 = Tor Browser, 9050 = standalone tor). Default 9150")
    parser.add_argument("--verbose", action="store_true",
                        help="Show debug notes when a selector or page step fails instead of failing silently")
    args = parser.parse_args()

    DEBUG = args.verbose
    banner()

    if args.tor:
        enable_tor(args.tor_port)

    driver = None
    if args.login:
        driver = login_via_browser()
        if not driver:
            print(f"{Fore.YELLOW}[~] No browser. Running anonymously (profile + embedded videos only).{Style.RESET_ALL}\n")
    else:
        print(f"{Fore.YELLOW}[~] Anonymous mode. Add --login to unlock reel comments.{Style.RESET_ALL}\n")

    target = args.username.lstrip("@")
    SKYTIKTOK(target, driver).run()


if __name__ == "__main__":
    main()
