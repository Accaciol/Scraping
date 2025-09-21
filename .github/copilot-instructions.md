# Deal Finder Project - Copilot Instructions

Este projeto é um sistema de busca por promoções em sites de compra que utiliza web scraping, análise de preços e notificações.

## Estrutura do Projeto
- `scrapers/`: Módulos de web scraping para diferentes sites
- `price_monitor/`: Sistema de monitoramento de preços
- `notifications/`: Sistema de notificações por email/SMS
- `dashboard/`: Interface web para visualizar ofertas
- `data/`: Armazenamento de dados de produtos e preços
- `config/`: Arquivos de configuração

## Tecnologias Utilizadas
- Python 3.8+
- BeautifulSoup4 para web scraping
- Selenium para sites dinâmicos
- FastAPI para dashboard web
- SQLite para banco de dados
- Requests para requisições HTTP

## Funcionalidades
- Scraping de múltiplos sites de e-commerce
- Detecção automática de promoções
- Monitoramento de preços históricos
- Sistema de alertas por email
- Dashboard web para visualização
- API REST para integração