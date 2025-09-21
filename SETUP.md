# Deal Finder - Sistema de Busca por Promoções

## ⚠️ Configuração Inicial

1. **Configure o arquivo `config/settings.json`** com suas preferências:
   - Adicione seus dados de email para receber notificações
   - Ajuste os termos de busca
   - Defina valores mínimos de desconto

2. **Para usar notificações por email com Gmail**:
   - Ative a verificação em 2 etapas na sua conta Google
   - Gere uma "Senha de app" em vez de usar sua senha normal
   - Use a senha de app no campo `password` das configurações

## 🚀 Como Usar

### Execução Única (teste)
```bash
python main.py --run-once
```

### Monitoramento Contínuo
```bash
python main.py --monitor
```

### Dashboard Web
```bash
python main.py --dashboard
```
Depois acesse: http://localhost:8000

## 📁 Estrutura dos Dados

O sistema cria um banco SQLite em `data/deals.db` com:
- **products**: Produtos monitorados
- **price_history**: Histórico de preços
- **deals**: Ofertas detectadas

## ⚙️ Configurações Avançadas

Edite `config/settings.json` para:
- Adicionar novos sites (requer implementação de scraper)
- Ajustar intervalos de monitoramento
- Configurar critérios de detecção de ofertas
- Personalizar notificações

## 🔧 Solução de Problemas

- **Erro 403/blocked**: Sites podem detectar bots, tente ajustar delays
- **Email não enviado**: Verifique configurações e senha de app
- **Poucos produtos**: Experimente termos de busca mais específicos