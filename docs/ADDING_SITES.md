# Adicionando Novos Sites

Para adicionar suporte a novos sites de e-commerce:

## 1. Criar Novo Scraper

Crie um arquivo em `scrapers/` seguindo o padrão:

```python
from scrapers.base_scraper import BaseScraper
from bs4 import BeautifulSoup

class NovoSiteScraper(BaseScraper):
    def __init__(self, site_config):
        super().__init__(site_config)
        self.search_url = "URL_DE_BUSCA_DO_SITE"
    
    async def search_products(self, search_term):
        # Implementar lógica de busca
        pass
    
    def parse_product(self, product_html):
        # Implementar extração de dados
        pass
```

## 2. Registrar no Manager

Adicione no `scrapers/scraper_manager.py`:

```python
elif site_name == 'novosite':
    scrapers[site_name] = NovoSiteScraper(site)
```

## 3. Configurar no settings.json

Adicione nas configurações:

```json
{
    "name": "NovoSite",
    "base_url": "https://www.novosite.com",
    "enabled": true,
    "delay": 2
}
```

## Dicas Importantes

- Sempre respeite os termos de uso dos sites
- Use delays apropriados entre requisições
- Teste com poucos produtos primeiro
- Monitore logs para identificar problemas