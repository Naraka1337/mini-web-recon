#!/usr/bin/env python3
import argparse
import threading
import requests
import dns.resolver
from colorama import Fore, Style, init
from concurrent.futures import ThreadPoolExecutor, as_completed

init(autoreset=True)

# -------------------------
# Banner
# -------------------------
BANNER = r"""
 __  __ _       _      __        __     _     
|  \/  (_)_ __ (_)___  \ \      / /__ _| |__  
| |\/| | | '_ \| / __|  \ \ /\ / / _ \ | '_ \ 
| |  | | | | | | \__ \   \ V  V /  __/ | |_) |
|_|  |_|_|_| |_|_|___/    \_/\_/ \___|_|_.__/ 

        Mini Web Recon
"""

# -------------------------
# Config / Defaults
# -------------------------
SUBDOMAINS = [
    "www", "dev", "test", "api", "admin", "staging"
]

DNS_TIMEOUT  = 5   # seconds per DNS query
HTTP_TIMEOUT = 5   # seconds per HTTP request

HEADERS = {
    "User-Agent": "MiniRecon/1.0"
}

# -------------------------
# Thread-safe print lock
# -------------------------
# A single Lock instance shared across all threads.
# Acquiring it guarantees only one thread prints at a time,
# preventing garbled / interleaved terminal output.
print_lock = threading.Lock()

def safe_print(*args, **kwargs):
    """Drop-in replacement for print() that is thread-safe."""
    with print_lock:
        print(*args, **kwargs)

# -------------------------
# Functions
# -------------------------

def vprint(msg, verbose):
    if verbose:
        safe_print(Fore.MAGENTA + "[*] " + msg)


def resolve_domain(domain):
    """Return a list of IPs for *domain*, or None on failure.
    
    dns.resolver.resolve() honours the DNS_TIMEOUT constant via the
    resolver's lifetime/timeout attributes, so a slow or non-responsive
    nameserver won't block a thread indefinitely.
    """
    try:
        resolver = dns.resolver.Resolver()
        resolver.lifetime = DNS_TIMEOUT   # total time budget for the query
        resolver.timeout  = DNS_TIMEOUT   # per-nameserver timeout
        answers = resolver.resolve(domain, "A")
        return [str(rdata) for rdata in answers]
    except Exception:
        return None


def check_http(domain):
    """Return a dict with HTTP status / Server header, or None on failure.

    requests.get() accepts a *timeout* parameter which raises
    requests.exceptions.Timeout if the server doesn't respond in time,
    keeping threads from hanging on slow hosts.
    """
    try:
        url = f"http://{domain}"
        r = requests.get(
            url,
            headers=HEADERS,
            timeout=HTTP_TIMEOUT,   # (connect_timeout, read_timeout) or single value
            allow_redirects=True,
        )
        return {
            "status": r.status_code,
            "server": r.headers.get("Server", "Unknown"),
        }
    except Exception:
        return None


def scan_subdomain(subdomain, base_domain, verbose=False):
    """Probe a single subdomain: DNS resolution then optional HTTP check.

    This function is designed to be called from multiple threads.
    All terminal output goes through safe_print() to avoid garbling.
    """
    full_domain = f"{subdomain}.{base_domain}"
    vprint(f"Resolving {full_domain}", verbose)

    ips = resolve_domain(full_domain)
    if not ips:
        vprint(f"No DNS record for {full_domain}", verbose)
        return

    safe_print(Fore.GREEN + f"[+] Found: {full_domain} -> {', '.join(ips)}")

    vprint(f"Checking HTTP on {full_domain}", verbose)
    http_info = check_http(full_domain)
    if http_info:
        safe_print(
            Fore.CYAN
            + f"    └─ HTTP {http_info['status']} | Server: {http_info['server']}"
        )
    else:
        vprint(f"No HTTP response from {full_domain}", verbose)


# -------------------------
# Argument parsing
# -------------------------

def parse_args():
    parser = argparse.ArgumentParser(description="Mini Web Recon")
    parser.add_argument("-d", "--domain",   required=True, help="Target domain")
    parser.add_argument("-w", "--wordlist",               help="Subdomain wordlist file")
    parser.add_argument("-v", "--verbose",  action="store_true", help="Show verbose output")
    parser.add_argument(
        "-t", "--threads",
        type=int,
        default=10,
        metavar="N",
        help="Number of concurrent threads (default: 10)",
    )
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
        # --- Build subdomain list ---
        if args.wordlist:
            subs = load_wordlist(args.wordlist)
            if not subs:
                print(Fore.RED + "[!] Wordlist is empty or invalid, check your path :p")
                return
        else:
            subs = SUBDOMAINS

        threads = max(1, args.threads)  # guard against 0 / negative values

        print(Fore.LIGHTGREEN_EX + f"=== Scanning {args.domain} | threads: {threads} ===\n")

        # --- Concurrent scanning with ThreadPoolExecutor ---
        #
        # How it works:
        #   1. A pool of `threads` worker threads is created.
        #   2. executor.submit() queues each subdomain as a Future.
        #   3. as_completed() yields each Future as soon as it finishes,
        #      regardless of submission order — great for large wordlists.
        #   4. The `with` block waits for every task to finish and then
        #      shuts the pool down cleanly (no leaked threads).
        #
        with ThreadPoolExecutor(max_workers=threads) as executor:
            futures = {
                executor.submit(scan_subdomain, sub, args.domain, args.verbose): sub
                for sub in subs
            }

            for future in as_completed(futures):
                sub = futures[future]
                try:
                    future.result()   # re-raises any exception from the thread
                except Exception as exc:
                    safe_print(Fore.RED + f"[!] Error scanning {sub}: {exc}")

    except KeyboardInterrupt:
        print("\n" + Fore.LIGHTGREEN_EX + "[!] Bye bye!")


if __name__ == "__main__":
    main()
