# Mini Web Recon

Mini Web Recon is a lightweight Python-based reconnaissance tool for subdomain enumeration and basic HTTP probing.  
It resolves subdomains via DNS and identifies live web services by checking HTTP response status and server headers.

## Features

- **Subdomain Enumeration**  
  Resolves subdomains using a custom wordlist or a small built-in default list.

- **HTTP Probing**  
  Detects live web servers and retrieves HTTP status codes.

- **Server Header Detection**  
  Extracts and displays the `Server` header when available.

- **Verbose Mode**  
  Optional detailed output to track resolution attempts and failures.

- **Colored Output**  
  Clear and readable terminal output using `colorama`.

## Installation

Clone the repository and install dependencies:

```bash
git clone <repository_url>
cd mini-web-recon
pip install -r requirements.txt
```

## Usage

Run the tool using Python 3:

```bash
python main.py -d <target_domain> [options]
```

### Options

- `-d`, `--domain` **(required)**  
  Target domain to scan (e.g., `example.com`)

- `-w`, `--wordlist`  
  Path to a custom subdomain wordlist file

- `-v`, `--verbose`  
  Enable verbose output for debugging and visibility

### Examples

Basic scan:

```bash
python main.py -d example.com
```

Scan with custom wordlist:

```bash
python main.py -d example.com -w subdomains.txt
```

Verbose scan:

```bash
python main.py -d example.com -v
```

## Requirements

- Python 3.x
- requests
- dnspython
- colorama

## Disclaimer

This tool is intended for educational purposes and authorized security testing only.