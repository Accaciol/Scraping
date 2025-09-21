# Deal Finder - Comando de Inicialização Rápida

## Comando Único (PowerShell)
```powershell
python main.py --run-once; python main.py --dashboard
```

## Comando Único (CMD)
```cmd
python main.py --run-once && python main.py --dashboard
```

## Scripts Disponíveis

### Windows:
- **`start.bat`** - Script batch para Windows
- **`start.ps1`** - Script PowerShell com cores e status
- **Comando direto**: `python main.py --run-once && python main.py --dashboard`

### Linux/Mac:
- **`start.sh`** - Script bash para Linux/Mac
- **Comando direto**: `python main.py --run-once && python main.py --dashboard`

## Como Usar

### Método 1: Script Batch (Mais Simples)
```cmd
start.bat
```

### Método 2: Script PowerShell (Mais Bonito)
```powershell
.\start.ps1
```

### Método 3: Comando Direto
```cmd
python main.py --run-once && python main.py --dashboard
```

### Método 4: Passo a Passo Manual
```cmd
# 1. Executar busca
python main.py --run-once

# 2. Abrir dashboard
python main.py --dashboard
```

## O que cada comando faz:

1. **`python main.py --run-once`**
   - Executa uma busca completa em todos os sites
   - Salva produtos e ofertas no banco de dados
   - Detecta promoções automáticamente

2. **`python main.py --dashboard`**
   - Inicia o servidor web na porta 8000
   - Disponibiliza interface para ver ofertas
   - Acessível em http://localhost:8000