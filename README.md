# 🔎 NetScan Pro — Scanner de Rede em Python (async)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-informational)

Scanner de rede **rápido, simples e multiplataforma** feito em **Python assíncrono** (sem dependências externas).  
Ideal para descoberta de hosts e **varredura de portas TCP** com saída em **tabela** e **JSON**.

> Projeto criado para compor um portfólio profissional no GitHub. Estrutura limpa, testes iniciais e CLI elegante.

## ✨ Recursos
- Descoberta de hosts por *ping* (com *fallback* TCP).
- Scan TCP **async** com limite de concorrência.
- Portas **customizadas** ou lista **Top 100** embutida.
- Saída **JSON** (para integração) e **tabela** (para leitura rápida).
- **Sem dependências** (apenas biblioteca padrão do Python).

## 🚀 Instalação
```bash
# clone o repositório
git clone https://github.com/rbsngarcia/netscan-pro.git
cd netscan-pro

# opcional: crie um ambiente virtual
python -m venv .venv && source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate                          # Windows

# instalação em modo dev (usando pyproject)
pip install -e .
```

## 🧰 Uso rápido (CLI)
```bash
# Descobrir hosts em uma rede /24
netscan discover --targets 192.168.0.0/24

# Escanear portas padrão (Top 100) em um host
netscan scan --targets 192.168.0.10 --top 100

# Descobrir e escanear (pipeline rápido)
netscan quick 192.168.0.0/24 --json out.json

# Portas customizadas
netscan scan --targets 10.0.0.5 --ports 22,80,443,3389

# Aumentar concorrência (cuidado para não saturar a rede)
netscan scan --targets 10.0.0.5 --top 100 --concurrency 800
```

## 🔧 Comandos
```
netscan discover   # apenas descoberta de hosts
netscan scan       # varredura de portas TCP
netscan quick      # discover + scan top 100
```

### Opções comuns
- `--targets`: IPs, ranges e CIDR (ex: `192.168.0.10`, `192.168.0.1-192.168.0.50`, `192.168.0.0/24`, lista separada por vírgula).
- `--ports`: Ex.: `80,443,22` ou `1-1024` (padrão: top 100).
- `--top`: Usa a lista embutida das **Top 100** portas comuns.
- `--json`: Caminho para salvar o resultado detalhado.
- `--concurrency`: Conexões simultâneas (padrão: 500).
- `--timeout`: Timeout em segundos por tentativa (padrão: 1.0).

## 📦 Exemplo de saída
```
Host            Status   Portas abertas
--------------  -------  ----------------------------------------
192.168.0.10    UP       22,80
192.168.0.20    UP       80,443,3306
```

## 🧪 Testes
```bash
pip install pytest
pytest -q
```

## ⚠️ Notas
- O *ping* via sistema pode variar entre plataformas. Caso não esteja disponível, o **fallback TCP** é usado (pode gerar falso negativo se o host não tiver portas abertas).
- Para resultados mais completos, rode com privilégios de administrador e/ou ajuste o `--timeout`.
- Este projeto é para **uso autorizado** em ambientes sob sua responsabilidade.

## 📄 Licença
[MIT](LICENSE)

---

Feito com por Robson Garcia • Rondosoft Systems