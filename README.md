# Deal Finder - Sistema de Busca por Promoções

Sistema automatizado para encontrar promoções e monitorar preços em sites de e-commerce.

## Funcionalidades

- 🔍 **Web Scraping**: Busca automática de produtos em múltiplos sites
- 📊 **Monitoramento de Preços**: Acompanha histórico de preços
- 🚨 **Alertas**: Notificações por email quando encontrar promoções
- 📱 **Dashboard Web**: Interface para visualizar ofertas encontradas
- 🤖 **API REST**: Endpoints para integração com outros sistemas

## Estrutura do Projeto

```
├── scrapers/           # Módulos de web scraping
├── price_monitor/      # Sistema de monitoramento de preços
├── notifications/      # Sistema de notificações
├── dashboard/          # Interface web (FastAPI)
├── data/              # Banco de dados e arquivos de dados
├── config/            # Arquivos de configuração
└── main.py            # Arquivo principal
```

## Tecnologias Utilizadas

- **Python 3.8+**
- **BeautifulSoup4** - Web scraping
- **Selenium** - Sites dinâmicos
- **FastAPI** - Dashboard web
- **SQLite** - Banco de dados
- **Requests** - Requisições HTTP
- **Schedule** - Agendamento de tarefas

## Instalação

1. Clone o repositório:
```bash
git clone <repository-url>
cd scraping
```

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Configure o arquivo `config/settings.json` com suas preferências

4. Execute o sistema:
```bash
python main.py
```

## Configuração

Edite o arquivo `config/settings.json` para:
- Adicionar sites para monitorar
- Configurar notificações por email
- Definir palavras-chave de busca
- Ajustar intervalos de verificação

## Uso

### Executar o scraper uma vez:
```bash
python main.py --run-once
```

### Iniciar monitoramento contínuo:
```bash
python main.py --monitor
```

### Abrir dashboard web:
```bash
python main.py --dashboard
```
Acesse: http://localhost:8000

## Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## Licença

Este projeto está sob a licença MIT.