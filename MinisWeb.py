#!/usr/bin/env python3
import argparse
import requests
import dns.resolver
from colorama import Fore, Style, init

init(autoreset=True)

#-------------------------
# Banner
#-------------------------
BANNER = r"""
 __  __ _       _      __        __     _     
|  \/  (_)_ __ (_)___  \ \      / /__ _| |__  
| |\/| | | '_ \| / __|  \ \ /\ / / _ \ | '_ \ 
| |  | | | | | | \__ \   \ V  V /  __/ | |_) |
|_|  |_|_|_| |_|_|___/    \_/\_/ \___|_|_.__/ 

        Mini Web Recon
"""


# -------------------------
# Config for Debugging
# -------------------------
SUBDOMAINS = [
    "www", "dev", "test", "api", "admin", "staging"
]

TIMEOUT = 5
HEADERS = {
    "User-Agent": "MiniRecon/1.0"
}

# -------------------------
# Functions
# -------------------------

def vprint(msg, verbose):
    if verbose:
        print(Fore.MAGENTA + "[*] " + msg)

def resolve_domain(domain):
    try:
        answers = dns.resolver.resolve(domain, "A")
        return [str(rdata) for rdata in answers]
    except Exception:
        return None


def check_http(domain):
    try:
        url = f"http://{domain}"
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=True)
        return {
            "status": r.status_code,
            "server": r.headers.get("Server", "Unknown")
        }
    except Exception:
        return None


def scan_subdomain(subdomain, base_domain, verbose=False):
    full_domain = f"{subdomain}.{base_domain}"
    vprint(f"Resolving {full_domain}", verbose)

    ips = resolve_domain(full_domain)
    if not ips:
        vprint(f"No DNS record for {full_domain}", verbose)
        return

    print(Fore.GREEN + f"[+] Found: {full_domain} -> {', '.join(ips)}")

    vprint(f"Checking HTTP on {full_domain}", verbose)
    http_info = check_http(full_domain)
    if http_info:
        print(
            Fore.CYAN
            + f"    └─ HTTP {http_info['status']} | Server: {http_info['server']}"
        )
    else:
        vprint(f"No HTTP response from {full_domain}", verbose)

def parse_args():
    print(Fore.WHITE + BANNER)
    parser = argparse.ArgumentParser(description="Mini Web Recon")
    parser.add_argument("-d", "--domain", required=True, help="Target domain")
    parser.add_argument("-w", "--wordlist", help="Subdomain wordlist file")
    parser.add_argument("-v", "--verbose",action="store_true",help="Show verbose output")
    return parser.parse_args()

def load_wordlist(path):
    try:
        with open(path, "r") as f:
            return [line.strip() for line in f if line.strip()]
    except Exception as e:
        print(Fore.RED + f"[!] Could not read wordlist: {e}")
        return []


# -------------------------
# Main
# -------------------------

def main():
    args = parse_args()
    print(Fore.WHITE + BANNER)
    try:
        if args.wordlist:
            subs = load_wordlist(args.wordlist)
            if not subs:
                print(Fore.RED + "[!] Wordlist is empty or invalid, Check your path or smth :p")
                return
        else:
            subs = SUBDOMAINS

        print(Fore.LIGHTGREEN_EX + f"=== Scanning {args.domain} ===")

        for sub in subs:
            scan_subdomain(sub, args.domain, args.verbose)

    except KeyboardInterrupt:
        print("\n" + Fore.LIGHTGREEN_EX + "[!] Bye bye!")    

if __name__ == "__main__":
    main() 