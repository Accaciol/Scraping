# Deal Finder - Sistema de Busca de Promoções

## Visão Geral
Sistema de scraping, monitoramento de preços, alertas e dashboard web para encontrar as melhores ofertas em sites de e-commerce.

## Funcionalidades
- Scraping de múltiplos sites (Amazon, MercadoLivre, etc)
- Monitoramento de preços históricos
- Detecção automática de promoções
- Alertas por email/SMS
- Dashboard web com analytics e filtros
- API REST para integração

## Como rodar localmente

### 1. Pré-requisitos
- Python 3.8+
- (Opcional) Docker

### 2. Instale as dependências
```bash
pip install -r requirements.txt
```

### 3. Execute o monitoramento/scraping
```bash
python main.py --run-once
```

### 4. Inicie o dashboard
```bash
python dashboard_stable.py
# ou
python start_stable_dashboard.bat
```
Acesse: http://localhost:8004

### 5. Teste as APIs
- Analytics: http://localhost:8004/api/v2/analytics
- Alertas: http://localhost:8004/api/v2/alerts

## Docker (opcional)
```bash
docker build -t deal-finder .
docker run -p 8004:8004 deal-finder
```

## Troubleshooting
- Se não aparecerem ofertas, execute o scraping (`main.py --run-once`)
- Se a tela de analytics não carregar, veja o console do navegador (F12)
- Para problemas de porta, altere a porta no script de inicialização

## Melhorias Sugeridas
- Adicionar autenticação no dashboard
- Migrar para PostgreSQL para grandes volumes
- Implementar fila de tarefas para scraping
- Melhorar responsividade e acessibilidade do frontend

---

Desenvolvido por Lucas - 2025