# Troubleshooting - Erro 403 (Forbidden)

## O que é o erro 403?

O erro HTTP 403 (Forbidden) indica que o servidor entendeu sua requisição, mas se recusa a autorizá-la. No contexto de web scraping, isso geralmente significa que o site detectou que você é um bot e está bloqueando suas requisições.

## Causas Comuns:

### 1. **Proteções Anti-Bot**
- Sites como Casas Bahia, Submarino e Magazine Luiza usam tecnologias como:
  - Cloudflare
  - DataDome
  - Imperva
  - reCAPTCHA

### 2. **User-Agent Suspeito**
- Requisições com User-Agent de bibliotecas (aiohttp, requests)
- Falta de headers realistas de navegador

### 3. **Rate Limiting**
- Muitas requisições em pouco tempo
- Padrões de acesso não humanos

### 4. **Detecção de Automação**
- JavaScript que detecta Selenium/WebDriver
- Análise comportamental da navegação

## Soluções Implementadas:

### ✅ **Selenium com Chrome Headless**
```python
chrome_options = Options()
chrome_options.add_argument('--headless')
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')
chrome_options.add_argument('--disable-blink-features=AutomationControlled')
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option('useAutomationExtension', False)

driver = webdriver.Chrome(options=chrome_options)
driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
```

### ✅ **Headers Realistas**
```python
headers = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'pt-BR,pt;q=0.8,en;q=0.5,en-US;q=0.3',
    'Accept-Encoding': 'gzip, deflate, br',
    'DNT': '1',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}
```

### ✅ **Múltiplas URLs de Teste**
```python
search_urls = [
    f"https://site.com/busca?q={search_term}",
    f"https://site.com/busca/{search_term}",
    f"https://site.com/{search_term}",
]
```

## Soluções Avançadas (Para Implementar):

### 🔄 **Rotação de Proxies**
```python
proxies = [
    "http://proxy1:port",
    "http://proxy2:port",
    "http://proxy3:port"
]

# Usar proxy aleatório
proxy = random.choice(proxies)
chrome_options.add_argument(f'--proxy-server={proxy}')
```

### 🔄 **Delays Randomizados**
```python
import random
delay = random.uniform(3, 8)  # Entre 3 e 8 segundos
await asyncio.sleep(delay)
```

### 🔄 **Sessões Persistentes**
```python
# Manter cookies e sessão entre requisições
session = requests.Session()
session.headers.update(headers)
```

### 🔄 **Bypass de Cloudflare**
```python
# Usar bibliotecas específicas
from cloudscraper import create_scraper
scraper = create_scraper()
```

## Status Atual dos Sites:

| Site | Status | Erro | Solução |
|------|--------|------|---------|
| Amazon | ✅ Funcionando | - | Selenium implementado |
| MercadoLivre | ✅ Funcionando | - | Requests simples |
| Casas Bahia | ❌ Bloqueado | 403 | Selenium implementado, precisa teste |
| Submarino | ❌ Bloqueado | 403 | Selenium implementado, precisa teste |
| Magazine Luiza | ❌ Bloqueado | Sem produtos | Precisa investigação |
| Americanas | ❌ Bloqueado | Sem produtos | Precisa investigação |

## Como Testar as Correções:

### 1. **Teste Individual**
```bash
python test_new_scrapers.py
```

### 2. **Teste com Selenium Habilitado**
```bash
# Editar config/settings.json para enabled: true
python main.py --run-once
```

### 3. **Verificar no Dashboard**
```bash
python main.py --dashboard
# Acessar http://localhost:8000
```

## Alternativas Recomendadas:

### 🎯 **Sites Mais Acessíveis**
- **Shoptime** - Mesmo grupo B2W, pode ser mais flexível
- **Fast Shop** - Menor proteção
- **KaBuM** - Foco em eletrônicos, APIs mais abertas
- **Ponto Frio** - Mesmo grupo Via, pode funcionar

### 🎯 **APIs Oficiais**
- Alguns sites oferecem APIs para parceiros
- Afiliados têm acesso a feeds de produtos
- Considerar parcerias comerciais

## Configuração Atual:

Por enquanto, os sites problemáticos estão **desabilitados** no `config/settings.json`:

```json
{
    "name": "CasasBahia",
    "enabled": false,
    "note": "Desabilitado - erro 403"
}
```

Isso garante que o sistema continue funcionando perfeitamente com **Amazon** e **MercadoLivre** enquanto trabalhamos nas correções dos outros sites.

## Próximos Passos:

1. ✅ Sistema funcionando com 2 sites principais
2. 🔄 Testar correções Selenium nos sites bloqueados
3. 🔄 Implementar rotação de proxies se necessário
4. 🔄 Adicionar sites alternativos mais acessíveis
5. 🔄 Considerar APIs oficiais para alguns sites