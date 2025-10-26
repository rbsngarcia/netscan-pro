from __future__ import annotations
import argparse
import asyncio
import json
import sys
from typing import List, Dict, Any
from .utils import expand_targets
from .scanner import discover_hosts, scan_ports, normalize_ports

def print_table(rows: List[Dict[str, Any]]):
    # largura fixa simples
    h_host, h_status, h_ports = "Host", "Status", "Portas abertas"
    print(f"{h_host:14}  {h_status:7}  {h_ports}")
    print(f"{'-'*14}  {'-'*7}  {'-'*40}")
    for r in rows:
        host = r['host']
        status = "UP" if r.get('up') else "DOWN"
        ports = ",".join(str(p) for p in r.get('open_ports', [])) if r.get('open_ports') else ""
        print(f"{host:14}  {status:7}  {ports}")

async def cmd_discover(args):
    targets = expand_targets(args.targets)
    if not targets:
        print("Nenhum alvo válido informado.", file=sys.stderr)
        sys.exit(2)
    up = await discover_hosts(targets, timeout=args.timeout, concurrency=args.concurrency)
    rows = [{"host": h, "up": True, "open_ports": []} for h in up]
    print_table(rows)
    if args.json:
        json.dump(rows, open(args.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        print(f"\nJSON salvo em: {args.json}")

async def cmd_scan(args):
    targets = expand_targets(args.targets)
    if not targets:
        print("Nenhum alvo válido informado.", file=sys.stderr)
        sys.exit(2)
    ports = normalize_ports(args.ports, args.top)
    rows = []
    for host in targets:
        open_ports = await scan_ports(host, ports, timeout=args.timeout, concurrency=args.concurrency)
        rows.append({"host": host, "up": bool(open_ports), "open_ports": open_ports})
    print_table(rows)
    if args.json:
        json.dump(rows, open(args.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        print(f"\nJSON salvo em: {args.json}")

async def cmd_quick(args):
    # discover + scan top N (default 100)
    targets = expand_targets(args.targets)
    if not targets:
        print("Nenhum alvo válido informado.", file=sys.stderr)
        sys.exit(2)
    up = await discover_hosts(targets, timeout=args.timeout, concurrency=args.concurrency)
    ports = normalize_ports(None, args.top or 100)
    rows = []
    for host in up:
        open_ports = await scan_ports(host, ports, timeout=args.timeout, concurrency=args.concurrency)
        rows.append({"host": host, "up": True, "open_ports": open_ports})
    print_table(rows)
    if args.json:
        json.dump(rows, open(args.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        print(f"\nJSON salvo em: {args.json}")

def build_parser():
    p = argparse.ArgumentParser(prog="netscan", description="Scanner de rede (descoberta + portas) rápido e assíncrono.")
    sub = p.add_subparsers(dest="cmd", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--timeout", type=float, default=1.0, help="Timeout por tentativa (s). Padrão: 1.0")
    common.add_argument("--concurrency", type=int, default=500, help="Concorrência máxima. Padrão: 500")
    common.add_argument("--json", type=str, help="Caminho para salvar saída JSON.")

    # discover
    d = sub.add_parser("discover", parents=[common], help="Descoberta de hosts (ping + fallback TCP)")
    d.add_argument("--targets", required=True, help="IPs, listas, ranges ou CIDR (ex.: 192.168.0.0/24)")
    d.set_defaults(func=cmd_discover)

    # scan
    s = sub.add_parser("scan", parents=[common], help="Varredura de portas TCP")
    s.add_argument("--targets", required=True, help="IPs, listas ou ranges (ex.: 192.168.0.10,192.168.0.20)")
    s.add_argument("--ports", help="Lista ou range de portas (ex.: 22,80,443 ou 1-1024)")
    s.add_argument("--top", type=int, help="Usa Top N da lista embutida (ex.: --top 100)")
    s.set_defaults(func=cmd_scan)

    # quick
    q = sub.add_parser("quick", parents=[common], help="Discover + Scan top 100 (por padrão)")
    q.add_argument("targets", help="IPs, listas, ranges ou CIDR (ex.: 10.0.0.0/24)")
    q.add_argument("--top", type=int, default=100, help="N de portas do Top 100. Padrão: 100")
    q.set_defaults(func=cmd_quick)

    return p

def main(argv=None):
    argv = argv or sys.argv[1:]
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        asyncio.run(args.func(args))
    except KeyboardInterrupt:
        print("\nCancelado pelo usuário", file=sys.stderr)
        sys.exit(130)