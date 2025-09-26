# Tela de Analytics - Guia Visual

## 📊 Visão Geral da Tela de Analytics

A tela de Analytics do Dashboard apresenta insights detalhados sobre as ofertas encontradas pelo sistema Deal Finder.

### 🎯 Como Acessar
1. Abra o navegador em: `http://localhost:8001`
2. Clique na aba **"Analytics"** no menu lateral
3. A página carregará automaticamente os dados mais recentes

---

## 📈 Componentes da Tela

### 1. **Gráfico de Categorias** (Gráfico de Barras)
**Localização:** Lado esquerdo superior
**Tipo:** Gráfico de barras vertical
**Dados mostrados:**
- 📊 **outros**: 28 ofertas
- 📊 **áudio**: 54 ofertas  
- 📊 **notebooks**: 12 ofertas
- 📊 **smartphones**: 10 ofertas
- 📊 **calçados**: 10 ofertas

**Cor:** Azul (#667eea)
**Interatividade:** Hover mostra valores exatos

### 2. **Gráfico de Performance por Site** (Gráfico Radar)
**Localização:** Lado direito superior
**Tipo:** Gráfico radar/spider
**Dados mostrados:**
- 🌐 **Amazon**: 29.6% desconto médio (99 deals)
- 🌐 **MercadoLivre**: 29.1% desconto médio (15 deals)

**Cor:** Roxo (#764ba2)
**Escala:** 0-100% (desconto médio)

### 3. **Tabela de Top Deals** 
**Localização:** Parte inferior
**Tipo:** Tabela responsiva
**Colunas:**
- **#** - Ranking
- **Produto** - Nome do produto (truncado)
- **Site** - Badge com nome do site
- **Preço** - Valor atual
- **Desconto** - Percentual de desconto
- **Ação** - Botão para ver oferta

**Dados atuais:**
1. 🔥 **The History of Tennis** - 66% OFF - R$ 205.00 (Amazon)
2. 🔥 **Kit de Bola de Rebote para Treinador de Tênis** - 38% OFF - R$ 59.00 (Amazon)
3. E mais 8 ofertas...

---

## 🎨 Elementos Visuais

### Cores do Sistema
- **Primária**: #667eea (azul gradiente)
- **Secundária**: #764ba2 (roxo gradiente)
- **Sucesso**: #48bb78 (verde)
- **Texto**: #2d3748 (cinza escuro)

### Badges e Indicadores
- **Site Badges**: Fundo gradiente, texto branco, bordas arredondadas
- **Desconto Badges**: Fundo gradiente secundário, destaque em negrito
- **Botões**: Estilo moderno com hover effects

### Responsividade
- **Desktop**: Layout de 2 colunas para gráficos
- **Tablet**: Gráficos empilhados
- **Mobile**: Layout single-column com gráficos redimensionados

---

## 🔄 Dados em Tempo Real

### Atualização Automática
- ⏱️ **Intervalo**: A cada 2 minutos via WebSocket
- 📡 **Indicador**: Status online/offline no header
- 🔄 **Manual**: Botão "Atualizar Dados" no topo

### Métricas Atuais (22/09/2025)
```
📊 ESTATÍSTICAS ATUAIS:
├── Deals nas últimas 24h: 114
├── Desconto médio: 29.5%
├── Melhor deal: 66% OFF
├── Sites ativos: 2 (Amazon, MercadoLivre)
├── Categorias: 5
└── Última atualização: Tempo real
```

---

## 🛠️ Funcionalidades Interativas

### 1. **Hover nos Gráficos**
- Mostra valores exatos ao passar o mouse
- Destaque visual do elemento selecionado
- Tooltips informativos

### 2. **Filtros e Ordenação**
- Tabela ordenável por coluna
- Filtros de categoria (futuro)
- Período personalizável (futuro)

### 3. **Links Diretos**
- Botões "Ver Oferta" abrem em nova aba
- Links diretos para produtos
- Rastreamento de clicks (futuro)

---

## 🐛 Solução de Problemas

### Se os gráficos não aparecem:
1. ✅ Verifique se Chart.js está carregado (F12 → Console)
2. ✅ Confirme que a API retorna dados: `http://localhost:8001/api/v2/analytics`
3. ✅ Limpe o cache do navegador (Ctrl+F5)
4. ✅ Verifique o console para erros JavaScript

### Se a tabela está vazia:
1. ✅ Execute: `python main.py --run-once` para coletar dados
2. ✅ Verifique se há produtos no banco: `python consultar_banco.py`
3. ✅ Confirme que deals foram detectados recentemente

### Se há erros de conectividade:
1. ✅ Verifique se o dashboard está rodando: `http://localhost:8001`
2. ✅ Execute diagnóstico: `python diagnose_dashboard.py`
3. ✅ Reinicie o servidor se necessário

---

## 📱 Testes de Funcionalidade

Para verificar se tudo está funcionando:

```bash
# Teste completo da tela
python test_analytics.py

# Resultado esperado:
✅ Testes aprovados: 3/3
🎉 Analytics funcionando perfeitamente!
```

---

## 🎯 Status Atual: ✅ **FUNCIONANDO PERFEITAMENTE**

- ✅ API de analytics operacional
- ✅ Gráficos renderizando corretamente  
- ✅ Dados em tempo real
- ✅ Interface responsiva
- ✅ Todas as interações funcionando

**A tela de Analytics está totalmente funcional e mostrando insights valiosos sobre as ofertas encontradas pelo sistema!** 🎉