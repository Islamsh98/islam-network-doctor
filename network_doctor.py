"""Local, dependency-free network diagnostic tool."""
import argparse
import ipaddress
import json
import platform
import re
import shutil
import socket
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path


def validate_host(value):
    value = value.strip()
    try:
        return str(ipaddress.ip_address(value))
    except ValueError:
        pass
    value = value.rstrip('.').encode('idna').decode('ascii')
    if len(value) > 253 or not all(re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?', part) for part in value.split('.')):
        raise ValueError('Invalid hostname or IP address')
    return value


def resolve(host):
    started = time.monotonic()
    try:
        addresses = sorted({r[4][0] for r in socket.getaddrinfo(host, None)})
        return {'ok': True, 'addresses': addresses, 'ms': round((time.monotonic()-started)*1000, 2)}
    except OSError as exc:
        return {'ok': False, 'error': str(exc)}


def tcp_check(host, port=443, timeout=3):
    started = time.monotonic()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return {'ok': True, 'port': port, 'ms': round((time.monotonic()-started)*1000, 2)}
    except OSError as exc:
        return {'ok': False, 'port': port, 'error': str(exc)}


def run_command(args, timeout=20):
    if not shutil.which(args[0]):
        return {'ok': False, 'error': 'System command unavailable: '+args[0]}
    try:
        p = subprocess.run(args, capture_output=True, text=True, errors='replace', timeout=timeout, shell=False)
        return {'ok': p.returncode == 0, 'returncode': p.returncode, 'output': (p.stdout+'\n'+p.stderr).strip()}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {'ok': False, 'error': str(exc)}


def ping(host):
    return run_command(['ping', '-n' if platform.system() == 'Windows' else '-c', '4', host])


def trace(host):
    args = ['tracert', '-d', '-h', '12', '-w', '1000', host] if platform.system() == 'Windows' else ['traceroute', '-n', '-m', '12', '-w', '1', host]
    return run_command(args, timeout=50)


def diagnose(host, port=443, include_trace=False):
    host = validate_host(host)
    report = {'version': '0.1.0', 'timestamp': datetime.now(timezone.utc).isoformat(), 'target': host, 'dns': resolve(host), 'ping': ping(host), 'tcp': tcp_check(host, port)}
    if include_trace:
        report['trace'] = trace(host)
    return report


def main():
    parser = argparse.ArgumentParser(description='Islam Network Doctor – network diagnostics')
    parser.add_argument('host', help='Hostname or IP you are authorized to test')
    parser.add_argument('--port', type=int, default=443)
    parser.add_argument('--trace', action='store_true')
    parser.add_argument('--output', type=Path, help='Write JSON report locally')
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error('Port must be between 1 and 65535')
    try:
        report = diagnose(args.host, args.port, args.trace)
    except (ValueError, UnicodeError) as exc:
        parser.error(str(exc))
    content = json.dumps(report, ensure_ascii=False, indent=2)
    print(content)
    if args.output:
        args.output.write_text(content+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
