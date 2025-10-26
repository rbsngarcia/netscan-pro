from __future__ import annotations
import ipaddress
from typing import Iterable, List, Set

def expand_targets(targets: str) -> List[str]:
    """Expande uma string de alvos (IPs, CIDR, ranges e listas) para lista de IPs."""
    result: Set[str] = set()
    if not targets:
        return []
    parts = [p.strip() for p in targets.split(',') if p.strip()]
    for part in parts:
        if '-' in part and '/' not in part:
            start, end = part.split('-', 1)
            start_ip = ipaddress.ip_address(start.strip())
            end_ip = ipaddress.ip_address(end.strip())
            if start_ip.version != end_ip.version:
                continue
            current = int(start_ip)
            end_int = int(end_ip)
            step = 1 if end_int >= current else -1
            while current != end_int + step:
                result.add(str(ipaddress.ip_address(current)))
                current += step
        else:
            try:
                if '/' in part:
                    net = ipaddress.ip_network(part, strict=False)
                    for ip in net.hosts():
                        result.add(str(ip))
                else:
                    # single IP
                    ipaddress.ip_address(part)
                    result.add(part)
            except ValueError:
                # ignora entradas inválidas
                continue
    return sorted(result, key=lambda x: tuple(int(n) for n in x.split('.')))