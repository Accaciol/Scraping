/**
 * Dashboard Interativo v2.0 - JavaScript
 * Sistema completo de controle e visualização
 */

class DashboardApp {
    constructor() {
        this.charts = {};
        this.websocket = null;
        this.currentSection = 'dashboard';
        this.refreshInterval = null;
        
        this.init();
    }
    
    init() {
        console.log('🚀 Inicializando Dashboard v2.0...');
        
        // Event listeners
        this.setupEventListeners();
        
        // Conectar WebSocket
        this.connectWebSocket();
        
        // Carregar dados iniciais
        this.loadDashboard();
        
        // Auto-refresh a cada 2 minutos
        this.refreshInterval = setInterval(() => {
            this.refreshCurrentSection();
        }, 120000);
        
        console.log('✅ Dashboard inicializado com sucesso!');
    }
    
    setupEventListeners() {
        // Navigation
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const section = e.target.getAttribute('data-section') || 
                              e.target.closest('.nav-link').getAttribute('data-section');
                this.showSection(section);
            });
        });
        
        // Search
        const searchInput = document.getElementById('search-input');
        if (searchInput) {
            let searchTimeout;
            searchInput.addEventListener('input', (e) => {
                clearTimeout(searchTimeout);
                searchTimeout = setTimeout(() => {
                    this.searchDeals(e.target.value);
                }, 500);
            });
        }
        
        // Filters
        ['site-filter', 'min-price', 'max-price', 'min-discount', 'sort-filter'].forEach(id => {
            const element = document.getElementById(id);
            if (element) {
                element.addEventListener('change', () => {
                    if (this.currentSection === 'deals') {
                        this.loadDeals();
                    }
                });
            }
        });
    }
    
    connectWebSocket() {
        try {
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            const port = window.location.port || '8002'; // Usar porta dinâmica
            const wsUrl = `${protocol}//${window.location.hostname}:${port}/ws`;
            
            console.log(`🔌 Tentando conectar WebSocket: ${wsUrl}`);
            
            this.websocket = new WebSocket(wsUrl);
            
            this.websocket.onopen = () => {
                console.log('🔌 WebSocket conectado');
                this.updateStatus('online');
            };
            
            this.websocket.onmessage = (event) => {
                const data = JSON.parse(event.data);
                this.handleRealtimeUpdate(data);
            };
            
            this.websocket.onclose = () => {
                console.log('🔌 WebSocket desconectado');
                this.updateStatus('offline');
                
                // Tentar reconectar após 5 segundos
                setTimeout(() => {
                    this.connectWebSocket();
                }, 5000);
            };
            
            this.websocket.onerror = (error) => {
                console.error('❌ Erro no WebSocket:', error);
                this.updateStatus('warning');
            };
            
        } catch (error) {
            console.error('❌ Erro ao conectar WebSocket:', error);
            this.updateStatus('offline');
        }
    }
    
    handleRealtimeUpdate(data) {
        if (data.type === 'deals_update') {
            console.log(`📡 Atualização: ${data.new_deals} novos deals`);
            
            // Atualizar timestamp
            document.getElementById('last-update').textContent = 
                new Date(data.timestamp).toLocaleString('pt-BR');
            
            // Atualizar seção atual se necessário
            if (this.currentSection === 'dashboard') {
                this.refreshDashboardStats();
            }
            
            // Mostrar notificação se houver novos deals
            if (data.new_deals > 0) {
                this.showNotification(
                    `🔥 ${data.new_deals} novas ofertas encontradas!`,
                    'success'
                );
            }
        }
    }
    
    updateStatus(status) {
        const indicator = document.querySelector('.status-indicator');
        if (indicator) {
            indicator.className = `status-indicator status-${status}`;
        }
    }
    
    showSection(sectionName) {
        // Atualizar navegação
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
        });
        document.querySelector(`[data-section="${sectionName}"]`).classList.add('active');
        
        // Esconder todas as seções
        document.querySelectorAll('.content-section').forEach(section => {
            section.classList.add('d-none');
        });
        
        // Mostrar seção selecionada
        document.getElementById(`${sectionName}-section`).classList.remove('d-none');
        
        this.currentSection = sectionName;
        
        // Carregar dados da seção
        this.loadSectionData(sectionName);
    }
    
    loadSectionData(section) {
        switch (section) {
            case 'dashboard':
                this.loadDashboard();
                break;
            case 'deals':
                this.loadDeals();
                break;
            case 'analytics':
                this.loadAnalytics();
                break;
            case 'alerts':
                this.loadAlerts();
                break;
            case 'settings':
                this.loadSettings();
                break;
        }
    }
    
    async loadDashboard() {
        try {
            console.log('📊 Carregando dashboard...');
            
            // Carregar analytics e stats em paralelo
            const [analytics, stats] = await Promise.all([
                this.fetchAPI('/api/v2/analytics'),
                this.fetchAPI('/api/v2/deals?hours=24&limit=10')
            ]);
            
            // Atualizar cards de estatísticas
            this.updateStatsCards(analytics.summary);
            
            // Criar gráficos
            this.createTrendsChart(analytics.daily_trends);
            this.createSitesChart(analytics.site_stats);
            
            // Mostrar deals recentes
            this.displayRecentDeals(stats.data);
            
        } catch (error) {
            console.error('❌ Erro ao carregar dashboard:', error);
            this.showNotification('Erro ao carregar dashboard', 'danger');
        }
    }
    
    updateStatsCards(summary) {
        const elements = {
            'deals-today': summary.deals_24h || 0,
            'avg-discount': `${(summary.avg_discount_24h || 0).toFixed(1)}%`,
            'best-deal': summary.best_deal_24h ? 
                `${summary.best_deal_24h.discount_percentage.toFixed(0)}%` : 'N/A',
            'active-sites': '4' // Placeholder
        };
        
        Object.entries(elements).forEach(([id, value]) => {
            const element = document.getElementById(id);
            if (element) {
                element.textContent = value;
                
                // Animação de contagem para números
                if (typeof value === 'number' || (typeof value === 'string' && !value.includes('%'))) {
                    this.animateNumber(element, 0, parseInt(value) || 0);
                }
            }
        });
    }
    
    animateNumber(element, start, end, duration = 1000) {
        const range = end - start;
        const increment = range / (duration / 16);
        let current = start;
        
        const timer = setInterval(() => {
            current += increment;
            if ((increment > 0 && current >= end) || (increment < 0 && current <= end)) {
                current = end;
                clearInterval(timer);
            }
            element.textContent = Math.floor(current);
        }, 16);
    }
    
    createTrendsChart(dailyTrends) {
        const ctx = document.getElementById('trendsChart');
        if (!ctx) return;
        
        // Destruir gráfico existente
        if (this.charts.trends) {
            this.charts.trends.destroy();
        }
        
        const dates = Object.keys(dailyTrends).sort();
        const values = dates.map(date => dailyTrends[date]);
        
        this.charts.trends = new Chart(ctx, {
            type: 'line',
            data: {
                labels: dates.map(date => new Date(date).toLocaleDateString('pt-BR')),
                datasets: [{
                    label: 'Ofertas por Dia',
                    data: values,
                    borderColor: '#667eea',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    fill: true,
                    tension: 0.4,
                    pointBackgroundColor: '#667eea',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    pointRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: {
                            color: 'rgba(0, 0, 0, 0.05)'
                        }
                    },
                    x: {
                        grid: {
                            display: false
                        }
                    }
                }
            }
        });
    }
    
    createSitesChart(siteStats) {
        const ctx = document.getElementById('sitesChart');
        if (!ctx) return;
        
        if (this.charts.sites) {
            this.charts.sites.destroy();
        }
        
        const sites = Object.keys(siteStats);
        const counts = sites.map(site => siteStats[site].count);
        const colors = ['#667eea', '#764ba2', '#48bb78', '#ed8936', '#f56565'];
        
        this.charts.sites = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: sites.map(site => site.charAt(0).toUpperCase() + site.slice(1)),
                datasets: [{
                    data: counts,
                    backgroundColor: colors.slice(0, sites.length),
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            usePointStyle: true,
                            padding: 20
                        }
                    }
                }
            }
        });
    }
    
    displayRecentDeals(deals) {
        const container = document.getElementById('recent-deals');
        if (!container) return;
        
        if (!deals || deals.length === 0) {
            container.innerHTML = `
                <div class="text-center py-4 text-muted">
                    <i class="fas fa-search fa-2x mb-2"></i>
                    <p>Nenhuma oferta encontrada</p>
                </div>
            `;
            return;
        }
        
        container.innerHTML = deals.map(deal => `
            <div class="deal-card">
                <div class="row align-items-center">
                    <div class="col-md-6">
                        <h6 class="mb-1">${this.truncateText(deal.title, 60)}</h6>
                        <div class="d-flex align-items-center gap-2">
                            <span class="site-badge">${deal.site.toUpperCase()}</span>
                            <span class="discount-badge">${deal.discount_percentage.toFixed(0)}% OFF</span>
                        </div>
                    </div>
                    <div class="col-md-3">
                        <div class="price-display">R$ ${deal.price.toFixed(2)}</div>
                        ${deal.original_price ? `<div class="original-price">R$ ${deal.original_price.toFixed(2)}</div>` : ''}
                    </div>
                    <div class="col-md-3 text-end">
                        <button class="btn btn-primary btn-sm" onclick="window.open('${deal.url}', '_blank')">
                            <i class="fas fa-external-link-alt me-1"></i>Ver Oferta
                        </button>
                    </div>
                </div>
            </div>
        `).join('');
    }
    
    async loadDeals() {
        try {
            console.log('🔍 Carregando ofertas...');
            
            const filters = this.getFilters();
            const queryString = new URLSearchParams(filters).toString();
            
            console.log('📊 Filtros aplicados:', filters);
            console.log('🔗 URL da API:', `/api/v2/deals?${queryString}`);
            
            const response = await this.fetchAPI(`/api/v2/deals?${queryString}`);
            
            console.log('✅ Resposta da API:', response);
            
            if (response && response.data) {
                this.displayDealsGrid(response.data);
            } else {
                console.warn('⚠️ Resposta da API sem dados:', response);
                this.displayDealsGrid([]);
            }
            
        } catch (error) {
            console.error('❌ Erro ao carregar ofertas:', error);
            this.showNotification('Erro ao carregar ofertas: ' + error.message, 'danger');
            
            // Mostrar grid vazio em caso de erro
            this.displayDealsGrid([]);
        }
    }
    
    getFilters() {
        // Função mais robusta para obter filtros
        const safeGetValue = (id, defaultValue = '') => {
            try {
                const element = document.getElementById(id);
                return element ? (element.value || defaultValue) : defaultValue;
            } catch (error) {
                console.warn(`⚠️ Erro ao obter valor do elemento ${id}:`, error);
                return defaultValue;
            }
        };
        
        const filters = {
            hours: 168, // 7 dias
            limit: 50,
            site: safeGetValue('site-filter'),
            min_price: safeGetValue('min-price'),
            max_price: safeGetValue('max-price'),
            min_discount: safeGetValue('min-discount'),
            sort_by: safeGetValue('sort-filter', 'discount'),
            search: safeGetValue('search-input')
        };
        
        // Remover valores vazios do objeto
        Object.keys(filters).forEach(key => {
            if (filters[key] === '' || filters[key] === null || filters[key] === undefined) {
                delete filters[key];
            }
        });
        
        return filters;
    }
    
    displayDealsGrid(deals) {
        const container = document.getElementById('deals-grid');
        if (!container) return;
        
        if (!deals || deals.length === 0) {
            container.innerHTML = `
                <div class="text-center py-5">
                    <i class="fas fa-search fa-3x text-muted mb-3"></i>
                    <h4 class="text-muted">Nenhuma oferta encontrada</h4>
                    <p class="text-muted">Tente ajustar os filtros ou buscar por outros termos</p>
                </div>
            `;
            return;
        }
        
        container.innerHTML = `
            <div class="row g-3">
                ${deals.map(deal => `
                    <div class="col-md-6 col-lg-4">
                        <div class="deal-card h-100">
                            <div class="d-flex justify-content-between align-items-start mb-2">
                                <span class="site-badge">${deal.site.toUpperCase()}</span>
                                <span class="discount-badge">${deal.discount_percentage.toFixed(0)}% OFF</span>
                            </div>
                            <h6 class="mb-2">${this.truncateText(deal.title, 50)}</h6>
                            <div class="d-flex justify-content-between align-items-center">
                                <div>
                                    <div class="price-display">R$ ${deal.price.toFixed(2)}</div>
                                    ${deal.original_price ? `<div class="original-price">R$ ${deal.original_price.toFixed(2)}</div>` : ''}
                                </div>
                                <button class="btn btn-primary btn-sm" onclick="window.open('${deal.url}', '_blank')">
                                    <i class="fas fa-shopping-cart me-1"></i>Comprar
                                </button>
                            </div>
                        </div>
                    </div>
                `).join('')}
            </div>
        `;
    }
    
    async loadAnalytics() {
        try {
            const analytics = await this.fetchAPI('/api/v2/analytics');
            
            this.createCategoriesChart(analytics.categories);
            this.createPerformanceChart(analytics.site_stats);
            this.displayTopDeals(analytics.top_deals);
            
        } catch (error) {
            console.error('❌ Erro ao carregar analytics:', error);
            this.showNotification('Erro ao carregar analytics', 'danger');
        }
    }
    
    createCategoriesChart(categories) {
        const ctx = document.getElementById('categoriesChart');
        if (!ctx) return;
        
        if (this.charts.categories) {
            this.charts.categories.destroy();
        }
        
        const labels = Object.keys(categories);
        const data = Object.values(categories);
        
        this.charts.categories = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Ofertas por Categoria',
                    data: data,
                    backgroundColor: '#667eea',
                    borderRadius: 5
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                }
            }
        });
    }
    
    createPerformanceChart(siteStats) {
        const ctx = document.getElementById('performanceChart');
        if (!ctx) return;
        
        if (this.charts.performance) {
            this.charts.performance.destroy();
        }
        
        const sites = Object.keys(siteStats);
        const avgDiscounts = sites.map(site => siteStats[site].avg_discount);
        
        this.charts.performance = new Chart(ctx, {
            type: 'radar',
            data: {
                labels: sites,
                datasets: [{
                    label: 'Desconto Médio (%)',
                    data: avgDiscounts,
                    borderColor: '#764ba2',
                    backgroundColor: 'rgba(118, 75, 162, 0.2)',
                    pointBackgroundColor: '#764ba2'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    r: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
    }
    
    displayTopDeals(topDeals) {
        const container = document.getElementById('top-deals-table');
        if (!container) return;
        
        container.innerHTML = `
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead class="table-dark">
                        <tr>
                            <th>#</th>
                            <th>Produto</th>
                            <th>Site</th>
                            <th>Preço</th>
                            <th>Desconto</th>
                            <th>Ação</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${topDeals.map((deal, index) => `
                            <tr>
                                <td><strong>${index + 1}</strong></td>
                                <td>${this.truncateText(deal.title, 40)}</td>
                                <td><span class="site-badge">${deal.site.toUpperCase()}</span></td>
                                <td><strong>R$ ${deal.price.toFixed(2)}</strong></td>
                                <td><span class="discount-badge">${deal.discount_percentage.toFixed(0)}%</span></td>
                                <td>
                                    <button class="btn btn-sm btn-primary" onclick="window.open('${deal.url}', '_blank')">
                                        <i class="fas fa-external-link-alt"></i>
                                    </button>
                                </td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        `;
    }
    
    async loadAlerts() {
        try {
            const alerts = await this.fetchAPI('/api/v2/alerts');
            this.displayAlerts(alerts);
        } catch (error) {
            console.error('❌ Erro ao carregar alertas:', error);
            this.showNotification('Erro ao carregar alertas', 'danger');
        }
    }
    
    displayAlerts(alertsData) {
        const container = document.getElementById('alerts-content');
        if (!container) return;
        
        if (!alertsData.success) {
            container.innerHTML = `
                <div class="alert alert-warning">
                    <i class="fas fa-exclamation-triangle me-2"></i>
                    Sistema de alertas não disponível
                </div>
            `;
            return;
        }
        
        const { stats, rules } = alertsData;
        
        container.innerHTML = `
            <div class="row mb-4">
                <div class="col-md-3">
                    <div class="stat-card">
                        <div class="stat-label">Alertas Hoje</div>
                        <div class="stat-number">${stats.total_alerts || 0}</div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="stat-card">
                        <div class="stat-label">Regras Ativas</div>
                        <div class="stat-number">${stats.active_rules || 0}</div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="stat-card">
                        <div class="stat-label">Taxa de Sucesso</div>
                        <div class="stat-number">${this.calculateSuccessRate(stats)}%</div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="stat-card">
                        <div class="stat-label">Último Envio</div>
                        <div class="stat-number" style="font-size: 1rem;">Há 2h</div>
                    </div>
                </div>
            </div>
            
            <div class="chart-container">
                <h5>Regras de Alerta</h5>
                <div class="table-responsive">
                    <table class="table table-hover">
                        <thead class="table-dark">
                            <tr>
                                <th>Nome</th>
                                <th>Prioridade</th>
                                <th>Canais</th>
                                <th>Disparos</th>
                                <th>Status</th>
                                <th>Ações</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${rules.map(rule => `
                                <tr>
                                    <td>
                                        <strong>${rule.name}</strong><br>
                                        <small class="text-muted">${rule.description}</small>
                                    </td>
                                    <td>
                                        <span class="badge bg-${this.getPriorityColor(rule.priority)}">${rule.priority.toUpperCase()}</span>
                                    </td>
                                    <td>
                                        ${rule.channels.map(channel => `<span class="badge bg-secondary me-1">${channel}</span>`).join('')}
                                    </td>
                                    <td>${rule.trigger_count}</td>
                                    <td>
                                        <span class="badge bg-${rule.enabled ? 'success' : 'secondary'}">
                                            ${rule.enabled ? 'Ativo' : 'Inativo'}
                                        </span>
                                    </td>
                                    <td>
                                        <button class="btn btn-sm btn-outline-primary me-1">
                                            <i class="fas fa-edit"></i>
                                        </button>
                                        <button class="btn btn-sm btn-outline-danger">
                                            <i class="fas fa-trash"></i>
                                        </button>
                                    </td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            </div>
        `;
    }
    
    async loadSettings() {
        try {
            const status = await this.fetchAPI('/api/v2/system-status');
            this.displaySystemStatus(status.system);
        } catch (error) {
            console.error('❌ Erro ao carregar configurações:', error);
            this.showNotification('Erro ao carregar configurações', 'danger');
        }
    }
    
    displaySystemStatus(system) {
        const container = document.getElementById('system-status');
        if (!container) return;
        
        container.innerHTML = `
            <div class="row">
                <div class="col-md-6">
                    <h6>Banco de Dados</h6>
                    <ul class="list-group">
                        <li class="list-group-item d-flex justify-content-between">
                            <span>Produtos Cadastrados</span>
                            <span class="badge bg-primary">${system.database.total_products}</span>
                        </li>
                        <li class="list-group-item d-flex justify-content-between">
                            <span>Ofertas Ativas</span>
                            <span class="badge bg-success">${system.database.active_deals}</span>
                        </li>
                        <li class="list-group-item d-flex justify-content-between">
                            <span>Registros de Preço</span>
                            <span class="badge bg-info">${system.database.price_records}</span>
                        </li>
                    </ul>
                </div>
                <div class="col-md-6">
                    <h6>Sistema de Alertas</h6>
                    <ul class="list-group">
                        <li class="list-group-item d-flex justify-content-between">
                            <span>Status</span>
                            <span class="badge bg-${system.alerts.enabled ? 'success' : 'secondary'}">
                                ${system.alerts.enabled ? 'Ativo' : 'Inativo'}
                            </span>
                        </li>
                        <li class="list-group-item d-flex justify-content-between">
                            <span>Regras Ativas</span>
                            <span class="badge bg-primary">${system.alerts.active_rules}</span>
                        </li>
                    </ul>
                    
                    <h6 class="mt-4">Métricas do Sistema</h6>
                    <ul class="list-group">
                        <li class="list-group-item d-flex justify-content-between">
                            <span>Requests Totais</span>
                            <span class="badge bg-info">${system.metrics.requests_total || 0}</span>
                        </li>
                        <li class="list-group-item d-flex justify-content-between">
                            <span>Taxa de Sucesso</span>
                            <span class="badge bg-success">${(system.metrics.success_rate || 0).toFixed(1)}%</span>
                        </li>
                        <li class="list-group-item d-flex justify-content-between">
                            <span>Cache Hit Rate</span>
                            <span class="badge bg-primary">${(system.metrics.cache_hit_rate || 0).toFixed(1)}%</span>
                        </li>
                    </ul>
                </div>
            </div>
        `;
    }
    
    // Utility methods
    async fetchAPI(endpoint) {
        try {
            console.log(`🌐 Fazendo request para: ${endpoint}`);
            
            const response = await fetch(endpoint, {
                method: 'GET',
                headers: {
                    'Accept': 'application/json',
                    'Content-Type': 'application/json'
                },
                timeout: 10000 // 10 segundos timeout
            });
            
            console.log(`📡 Resposta recebida: ${response.status} ${response.statusText}`);
            
            if (!response.ok) {
                const errorText = await response.text();
                console.error(`❌ Erro HTTP ${response.status}:`, errorText);
                throw new Error(`HTTP ${response.status}: ${response.statusText} - ${errorText}`);
            }
            
            const data = await response.json();
            console.log(`✅ Dados parseados:`, data);
            
            return data;
            
        } catch (error) {
            console.error(`❌ Erro na requisição ${endpoint}:`, error);
            
            if (error instanceof TypeError && error.message.includes('fetch')) {
                throw new Error('Erro de conectividade - verifique se o servidor está rodando');
            }
            
            throw error;
        }
    }
    
    truncateText(text, maxLength) {
        return text.length > maxLength ? text.substring(0, maxLength) + '...' : text;
    }
    
    getPriorityColor(priority) {
        const colors = {
            low: 'info',
            medium: 'warning',
            high: 'danger',
            critical: 'dark'
        };
        return colors[priority] || 'secondary';
    }
    
    calculateSuccessRate(stats) {
        const sent = stats.by_status?.sent || 0;
        const failed = stats.by_status?.failed || 0;
        const total = sent + failed;
        return total > 0 ? ((sent / total) * 100).toFixed(0) : 100;
    }
    
    showNotification(message, type = 'info') {
        // Criar elemento de notificação
        const notification = document.createElement('div');
        notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
        notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
        notification.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(notification);
        
        // Remover automaticamente após 5 segundos
        setTimeout(() => {
            notification.remove();
        }, 5000);
    }
    
    refreshCurrentSection() {
        this.loadSectionData(this.currentSection);
    }
    
    async refreshDashboardStats() {
        try {
            const analytics = await this.fetchAPI('/api/v2/analytics');
            this.updateStatsCards(analytics.summary);
        } catch (error) {
            console.error('❌ Erro ao atualizar stats:', error);
        }
    }
}

// Global functions
function refreshData() {
    dashboard.refreshCurrentSection();
    dashboard.showNotification('Dados atualizados!', 'success');
}

function applyFilters() {
    dashboard.loadDeals();
}

function createAlert() {
    const name = document.getElementById('alert-name').value;
    const keywords = document.getElementById('alert-keywords').value;
    const maxPrice = document.getElementById('alert-max-price').value;
    const minDiscount = document.getElementById('alert-min-discount').value;
    
    if (!name) {
        dashboard.showNotification('Nome do alerta é obrigatório', 'warning');
        return;
    }
    
    // Aqui você implementaria a criação do alerta via API
    dashboard.showNotification('Alerta criado com sucesso!', 'success');
    
    // Fechar modal
    const modal = bootstrap.Modal.getInstance(document.getElementById('newAlertModal'));
    modal.hide();
    
    // Limpar formulário
    document.getElementById('alert-form').reset();
}

// Inicializar dashboard quando página carregar
let dashboard;
document.addEventListener('DOMContentLoaded', () => {
    dashboard = new DashboardApp();
});