# Exemplos de uso (Linux/macOS):
netscan discover --targets 192.168.0.0/24
netscan scan --targets 192.168.0.10 --top 100
netscan quick 192.168.0.0/24 --json out.json

# Exemplos de uso (Windows PowerShell):
netscan discover --targets 192.168.0.0/24
netscan scan --targets 192.168.0.10 --ports 22,80,443
netscan quick 192.168.0.0/24 --json out.json