#!/usr/bin/env python3

import requests
import threading
from queue import Queue
import argparse
import sys
from datetime import datetime
import time
import colorama

# --- Initialize colorama for cross-platform color support ---
colorama.init(autoreset=True)

# --- A simple class for terminal colors ---
class Colors:
    GREEN = colorama.Fore.GREEN
    YELLOW = colorama.Fore.YELLOW
    RED = colorama.Fore.RED
    CYAN = colorama.Fore.CYAN
    RESET = colorama.Style.RESET_ALL

# --- Banner and Disclaimer ---
# Using a raw f-string (rf) to correctly handle backslashes and color codes
BANNER = rf"""
{Colors.CYAN}

 ██████████    ███                               █████                                     ███████████                        █████                ██████                                                
░░███░░░░███  ░░░                               ░░███                                     ░░███░░░░░███                      ░░███                ███░░███                                               
 ░███   ░░███ ████  ████████   ██████   ██████  ███████    ██████  ████████  █████ ████    ░███    ░███ ████████  █████ ████ ███████    ██████   ░███ ░░░   ██████  ████████   ██████   ██████  ████████ 
 ░███    ░███░░███ ░░███░░███ ███░░███ ███░░███░░░███░    ███░░███░░███░░███░░███ ░███     ░██████████ ░░███░░███░░███ ░███ ░░░███░    ███░░███ ███████    ███░░███░░███░░███ ███░░███ ███░░███░░███░░███
 ░███    ░███ ░███  ░███ ░░░ ░███████ ░███ ░░░   ░███    ░███ ░███ ░███ ░░░  ░███ ░███     ░███░░░░░███ ░███ ░░░  ░███ ░███   ░███    ░███████ ░░░███░    ░███ ░███ ░███ ░░░ ░███ ░░░ ░███████  ░███ ░░░ 
 ░███    ███  ░███  ░███     ░███░░░  ░███  ███  ░███ ███░███ ░███ ░███      ░███ ░███     ░███    ░███ ░███      ░███ ░███   ░███ ███░███░░░    ░███     ░███ ░███ ░███     ░███  ███░███░░░   ░███     
 ██████████   █████ █████    ░░██████ ░░██████   ░░█████ ░░██████  █████     ░░███████     ███████████  █████     ░░████████  ░░█████ ░░██████   █████    ░░██████  █████    ░░██████ ░░██████  █████    
░░░░░░░░░░   ░░░░░ ░░░░░      ░░░░░░   ░░░░░░     ░░░░░   ░░░░░░  ░░░░░       ░░░░░███    ░░░░░░░░░░░  ░░░░░       ░░░░░░░░    ░░░░░   ░░░░░░   ░░░░░      ░░░░░░  ░░░░░      ░░░░░░   ░░░░░░  ░░░░░     
                                                                              ███ ░███                                                                                                                   
                                                                             ░░██████                                                                                                                    
                                                                              ░░░░░░                                                                                                                     

{Colors.RESET}
            -- Directory Bruteforcer --
"""
DISCLAIMER = f"{Colors.YELLOW}[!] LEGAL DISCLAIMER: This tool is for educational purposes only. Unauthorized scanning of any system is illegal. Ensure you have explicit permission before using this tool.\n"

# --- The worker function that each thread will execute ---
def worker(q, base_url, log_file_handle, lock, user_agent):
    """Pulls a path from the queue and tests it against the base URL."""
    headers = {'User-Agent': user_agent}
    while not q.empty():
        try:
            path = q.get()
            full_url = f"{base_url}/{path}"

            response = requests.get(full_url, headers=headers, timeout=5, allow_redirects=False, stream=True)

            if response.status_code != 404:
                status_code = response.status_code
                content_length = response.headers.get('Content-Length', '0')

                if 200 <= status_code < 300:
                    color = Colors.GREEN
                elif 300 <= status_code < 400:
                    color = Colors.YELLOW
                elif 400 <= status_code < 500:
                    color = Colors.RED
                else:
                    color = Colors.CYAN

                terminal_output = f"{color}[+] Found: {full_url:<50} [Status: {status_code}] [Size: {content_length} B]"
                log_output = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Found: {full_url} [Status: {status_code}] [Size: {content_length} B]"

                with lock:
                    print(terminal_output)
                    log_file_handle.write(log_output + '\n')
                    log_file_handle.flush()

        except requests.exceptions.RequestException as e:
            pass
        finally:
            q.task_done()

# --- Main function to set up and run the tool ---
def main():
    print(BANNER)
    print(DISCLAIMER)

    parser = argparse.ArgumentParser(description="A simple multi-threaded directory bruteforcer.")
    parser.add_argument('-u', '--url', required=True, help="Target URL (e.g., http://example.com)")
    parser.add_argument('-w', '--wordlist', required=True, help="Path to the wordlist file")
    parser.add_argument('-o', '--output', default='found_directories.log', help="Output file to save logs (default: found_directories.log)")
    parser.add_argument('-t', '--threads', type=int, default=20, help="Number of threads to use (default: 20)")
    parser.add_argument('-a', '--user-agent', default='PythonDirBruteforcer/1.0', help="Custom User-Agent string")

    args = parser.parse_args()

    base_url = args.url.rstrip('/')
    wordlist_path = args.wordlist
    output_file = args.output
    num_threads = args.threads
    user_agent = args.user_agent

    try:
        with open(wordlist_path, 'r') as f:
            words = [line.strip() for line in f if line.strip()]
        if not words:
            print(f"{Colors.RED}[-] Wordlist is empty. Exiting.")
            sys.exit(1)
    except FileNotFoundError:
        print(f"{Colors.RED}[-] Wordlist not found at: {wordlist_path}")
        sys.exit(1)

    print(f"[*] Target URL: {base_url}")
    print(f"[*] Wordlist: {wordlist_path} ({len(words)} words)")
    print(f"[*] Threads: {num_threads}")
    print(f"[*] Log File: {output_file}")
    print("-" * 60)
    print(f"[*] Starting scan at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}...")
    print("-" * 60)

    q = Queue()
    for word in words:
        q.put(word)

    lock = threading.Lock()
    start_time = time.time()

    try:
        with open(output_file, 'a') as log_file_handle:
            log_file_handle.write(f"\n--- Scan Started for {base_url} at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---\n")
            log_file_handle.flush()

            threads = []
            for _ in range(num_threads):
                thread = threading.Thread(target=worker, args=(q, base_url, log_file_handle, lock, user_agent))
                thread.daemon = True
                thread.start()
                threads.append(thread)

            q.join()

    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}[!] User interrupted. Shutting down gracefully.")
    except Exception as e:
        print(f"{Colors.RED}[-] An unexpected error occurred: {e}")
    finally:
        end_time = time.time()
        print("-" * 60)
        print(f"[*] Scan finished in {end_time - start_time:.2f} seconds.")
        print(f"[*] Log saved to {output_file}")
        print("-" * 60)

if __name__ == '__main__':
    main()
