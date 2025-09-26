# Sistema de Monitoramento Contínuo

## Visão Geral

O Deal Finder agora possui um sistema completo de monitoramento contínuo que executa verificações automáticas em intervalos regulares para garantir que todos os componentes estejam funcionando corretamente.

## Componentes do Sistema

### 1. Monitor Rápido (`quick_monitor.py`)
Monitor leve e eficiente para verificações frequentes.

**Funcionalidades:**
- ✅ Verifica se o dashboard está respondendo
- ✅ Monitora status do banco de dados  
- ✅ Verifica espaço em disco disponível
- ✅ Execução rápida (< 5 segundos por verificação)

**Uso:**
```bash
# Verificação única
python quick_monitor.py --once

# Monitoramento contínuo (5 minutos)
python quick_monitor.py

# Intervalo personalizado (ex: 2 minutos)
python quick_monitor.py --interval 2
```

### 2. Monitor Completo (`continuous_monitor.py`)
Sistema abrangente com verificações detalhadas e relatórios.

**Funcionalidades:**
- 🖥️ Monitoramento de saúde do dashboard
- 🗄️ Análise detalhada do banco de dados
- 🕷️ Verificação do sistema de scraping
- ⚡ Métricas de saúde do sistema (CPU, memória, disco)
- 🚀 Análise de performance e tempo de resposta
- 📋 Relatórios diários automáticos
- 🧹 Limpeza automática de logs antigos

**Intervalos de Verificação:**
- Dashboard: a cada 5 minutos
- Database: a cada 10 minutos  
- Scraping: a cada 30 minutos
- Sistema: a cada 15 minutos
- Performance: a cada 60 minutos

**Uso:**
```bash
python continuous_monitor.py
```

### 3. Script Windows (`monitor.bat`)
Interface amigável para Windows com menu interativo.

**Opções:**
1. Monitor Rápido (5 minutos)
2. Monitor Rápido (intervalo personalizado)
3. Monitor Completo
4. Verificação única
5. Sair

**Uso:**
```cmd
monitor.bat
```

## Exemplos de Uso

### Verificação Rápida do Sistema
```bash
# Executa uma verificação única e sai
python quick_monitor.py --once
```

**Saída esperada:**
```
🚀 Monitor Rápido inicializado
⏰ Intervalo: 5 minutos
🎯 Dashboard: http://localhost:8001

🔍 [09:54:18] Executando verificação rápida...
  🖥️ Dashboard OK (2076 produtos)
  🗄️ Database OK (2076 total, 385 atualizados na última hora)
  💾 Disco OK (758GB livres)
✅ Verificação concluída - 09:54:18
```

### Monitoramento de Produção
Para ambiente de produção, recomenda-se:

```bash
# Monitor rápido a cada 10 minutos
python quick_monitor.py --interval 10
```

### Monitoramento de Desenvolvimento
Para desenvolvimento ativo:

```bash
# Monitor rápido a cada 2 minutos
python quick_monitor.py --interval 2
```

### Monitoramento Detalhado
Para análise completa do sistema:

```bash
# Monitor completo com todas as verificações
python continuous_monitor.py
```

## Arquivos de Log

### Logs do Monitor Completo
- **Local:** `logs/monitoring.log`
- **Formato:** Estruturado com timestamp
- **Rotação:** Automática

### Estatísticas de Monitoramento
- **Local:** `logs/monitoring_stats.json`
- **Conteúdo:** Histórico de métricas em JSON
- **Retenção:** Últimas 24 horas (288 registros)

### Exemplo de Estatísticas
```json
{
  "timestamp": "2025-09-22T09:54:18",
  "type": "dashboard_health",
  "status": "healthy",
  "products": 2076,
  "active_deals": 385,
  "response_time": 0.156
}
```

## Alertas e Notificações

### Condições de Alerta
- 🔴 **Dashboard não responde:** Status HTTP != 200
- 🟡 **CPU alta:** > 80%
- 🟡 **Memória alta:** > 85%  
- 🔴 **Disco cheio:** > 90%
- 🟡 **Scraping parado:** Sem atualizações por 2+ horas

### Níveis de Log
- **INFO:** Operações normais
- **WARNING:** Situações que requerem atenção
- **ERROR:** Problemas que impedem funcionamento

## Configurações Avançadas

### Personalizar Intervalos (Monitor Completo)
Edite as configurações em `continuous_monitor.py`:

```python
self.config = {
    'dashboard_check_interval': 5,      # minutos
    'database_check_interval': 10,     # minutos
    'scraping_check_interval': 30,     # minutos
    'system_health_interval': 15,      # minutos
    'performance_check_interval': 60,  # minutos
}
```

### Configurar Alertas por Email
O sistema pode ser integrado com o sistema de alertas existente:

```python
# No continuous_monitor.py, adicione:
from notifications.alert_system import AlertSystem

# Enviar alerta quando dashboard falhar
alert_system.send_alert(
    title="Dashboard Down",
    message="Dashboard não está respondendo",
    priority="high"
)
```

## Integração com Outras Ferramentas

### Systemd (Linux)
```ini
[Unit]
Description=Deal Finder Monitor
After=network.target

[Service]
Type=simple
User=dealfinder
WorkingDirectory=/path/to/dealfinder
ExecStart=/usr/bin/python3 quick_monitor.py --interval 10
Restart=always

[Install]
WantedBy=multi-user.target
```

### Task Scheduler (Windows)
1. Abrir Task Scheduler
2. Criar Tarefa Básica
3. Configurar para executar `python quick_monitor.py --interval 10`
4. Definir repetição a cada 10 minutos

### Docker
```dockerfile
# Adicionar ao Dockerfile
COPY quick_monitor.py .
CMD ["python", "quick_monitor.py", "--interval", "15"]
```

## Métricas e KPIs

### Métricas Coletadas
- **Disponibilidade do Dashboard:** % uptime
- **Performance de API:** Tempo de resposta médio
- **Atividade de Scraping:** Produtos atualizados/hora
- **Saúde do Sistema:** CPU, memória, disco
- **Integridade do Database:** Verificações PRAGMA

### Dashboard de Métricas
As métricas são exibidas no dashboard web em:
- `http://localhost:8001` → Seção "Configurações"
- Gráficos em tempo real
- Histórico de performance

## Solução de Problemas

### Monitor não inicia
```bash
# Verificar dependências
pip install requests schedule psutil

# Verificar permissões de arquivo
chmod +x quick_monitor.py continuous_monitor.py
```

### Dashboard não responde
1. Verificar se o dashboard está rodando: `http://localhost:8001`
2. Reiniciar dashboard: `python start_dashboard.py`
3. Verificar logs: `logs/deal_finder.log`

### Database não acessível
1. Verificar se arquivo existe: `data/deals.db`
2. Verificar permissões de leitura
3. Testar conexão manual

### Alto uso de recursos
1. Aumentar intervalos de verificação
2. Usar apenas monitor rápido
3. Verificar logs para loops infinitos

## Próximos Passos

### Melhorias Planejadas
- 📊 Dashboard de métricas dedicado
- 📧 Integração completa com alertas por email
- 🔔 Notificações push para mobile
- 📈 Análise preditiva de tendências
- 🤖 Auto-healing para problemas comuns

### Contribuição
Para adicionar novas verificações:

1. Edite `quick_monitor.py` ou `continuous_monitor.py`
2. Adicione método `check_nova_funcionalidade()`
3. Integre no loop principal
4. Teste com `--once`
5. Documente a nova funcionalidade

---

**Status:** ✅ **IMPLEMENTADO E TESTADO**  
**Versão:** 2.0  
**Última atualização:** 22/09/2025