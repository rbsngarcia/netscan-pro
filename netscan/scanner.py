from __future__ import annotations
import asyncio
import sys
import platform
from pathlib import Path
from typing import Dict, List, Tuple, Optional

# Carrega lista de portas Top 100
DEFAULT_PORTS = []
try:
    text = (Path(__file__).with_name("ports_top100.txt")).read_text(encoding="utf-8")
    DEFAULT_PORTS = [int(p) for p in text.split(',') if p.strip().isdigit()]
except Exception:
    DEFAULT_PORTS = [80, 443, 22, 3389, 3306, 5432]

async def _ping_system(host: str, timeout: float = 1.0) -> bool:
    """Tenta executar 'ping' do sistema operacional (melhor esforço)."""
    is_windows = platform.system().lower().startswith('win')
    if is_windows:
        # -n 1 (um echo), -w timeout(ms)
        cmd = ["ping", "-n", "1", "-w", str(int(timeout * 1000)), host]
    else:
        # -c 1 (um echo), -W timeout(s)
        cmd = ["ping", "-c", "1", "-W", str(int(timeout)), host]
    try:
        proc = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
        try:
            await asyncio.wait_for(proc.communicate(), timeout=timeout + 0.5)
        except asyncio.TimeoutError:
            proc.kill()
            return False
        return proc.returncode == 0
    except Exception:
        return False

async def _tcp_probe(host: str, ports: List[int], timeout: float = 1.0) -> bool:
    for port in ports:
        try:
            reader, writer = await asyncio.wait_for(asyncio.open_connection(host, port), timeout=timeout)
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass
            return True
        except Exception:
            continue
    return False

async def host_is_up(host: str, timeout: float = 1.0) -> bool:
    if await _ping_system(host, timeout=timeout):
        return True
    # fallback TCP em algumas portas comuns
    return await _tcp_probe(host, [80, 443, 22, 3389], timeout=timeout)

async def _scan_port(host: str, port: int, timeout: float) -> Tuple[int, bool]:
    try:
        reader, writer = await asyncio.wait_for(asyncio.open_connection(host, port), timeout=timeout)
        writer.close()
        try:
            await writer.wait_closed()
        except Exception:
            pass
        return port, True
    except Exception:
        return port, False

async def scan_ports(host: str, ports: List[int], timeout: float = 1.0, concurrency: int = 500) -> List[int]:
    sem = asyncio.Semaphore(concurrency)
    results: List[int] = []

    async def worker(p: int):
        async with sem:
            port, is_open = await _scan_port(host, p, timeout)
            if is_open:
                results.append(port)

    await asyncio.gather(*(worker(p) for p in ports))
    return sorted(results)

async def discover_hosts(hosts: List[str], timeout: float = 1.0, concurrency: int = 500) -> List[str]:
    sem = asyncio.Semaphore(concurrency)
    up: List[str] = []

    async def worker(h: str):
        async with sem:
            if await host_is_up(h, timeout=timeout):
                up.append(h)

    await asyncio.gather(*(worker(h) for h in hosts))
    # ordena por IP
    def keyf(ip: str):
        try:
            return tuple(int(n) for n in ip.split('.'))
        except Exception:
            return (999,)
    return sorted(up, key=keyf)

def normalize_ports(ports: Optional[str], top: Optional[int]) -> List[int]:
    if ports:
        parts = []
        for token in ports.split(','):
            token = token.strip()
            if '-' in token:
                a, b = token.split('-', 1)
                try:
                    a, b = int(a), int(b)
                    if a > b:
                        a, b = b, a
                    parts.extend(range(a, b+1))
                except ValueError:
                    continue
            else:
                try:
                    parts.append(int(token))
                except ValueError:
                    continue
        return sorted(set(p for p in parts if 1 <= p <= 65535))
    # top N baseado na lista default
    if top:
        return DEFAULT_PORTS[:top]
    return DEFAULT_PORTS