"""
Sistema de Alertas Inteligente - Melhoria 5
Notificações personalizadas com múltiplos canais e critérios específicos
"""

import json
import sqlite3
import smtplib
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import email.mime.text
import email.mime.multipart
import logging

# Configuração de logging
logger = logging.getLogger('deal_finder.alerts')

class AlertChannel(Enum):
    """Canais de notificação disponíveis"""
    EMAIL = "email"
    WEBHOOK = "webhook"
    SMS = "sms"
    DESKTOP = "desktop"
    LOG = "log"

class AlertPriority(Enum):
    """Prioridades de alerta"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class AlertStatus(Enum):
    """Status do alerta"""
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"
    DISABLED = "disabled"

@dataclass
class AlertCriteria:
    """Critérios para disparar alertas"""
    # Filtros de produto
    keywords: Optional[List[str]] = None
    sites: Optional[List[str]] = None
    categories: Optional[List[str]] = None
    
    # Filtros de preço
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    min_discount: Optional[float] = None
    max_discount: Optional[float] = None
    
    # Filtros especiais
    min_rating: Optional[float] = None
    free_shipping: Optional[bool] = None
    in_stock: Optional[bool] = None
    
    # Filtros temporais
    active_hours: Optional[List[int]] = None  # Horas do dia para alertas
    active_days: Optional[List[int]] = None   # Dias da semana (0=segunda)
    
    def matches_product(self, product: Dict[str, Any]) -> bool:
        """Verifica se produto atende aos critérios"""
        # Verificar palavras-chave
        if self.keywords:
            title = product.get('title', '').lower()
            if not any(keyword.lower() in title for keyword in self.keywords):
                return False
        
        # Verificar sites
        if self.sites:
            if product.get('site', '').lower() not in [s.lower() for s in self.sites]:
                return False
        
        # Verificar categorias
        if self.categories:
            category = product.get('category', '').lower()
            if not any(cat.lower() in category for cat in self.categories):
                return False
        
        # Verificar preço
        price = product.get('price', 0)
        if self.min_price and price < self.min_price:
            return False
        if self.max_price and price > self.max_price:
            return False
        
        # Verificar desconto
        discount = product.get('discount_percentage', 0)
        if self.min_discount and discount < self.min_discount:
            return False
        if self.max_discount and discount > self.max_discount:
            return False
        
        # Verificar horário ativo
        now = datetime.now()
        if self.active_hours and now.hour not in self.active_hours:
            return False
        if self.active_days and now.weekday() not in self.active_days:
            return False
        
        return True

@dataclass 
class AlertRule:
    """Regra de alerta completa"""
    id: str
    name: str
    description: str
    criteria: AlertCriteria
    channels: List[AlertChannel]
    priority: AlertPriority
    enabled: bool = True
    created_at: str = None
    last_triggered: str = None
    trigger_count: int = 0
    
    # Configurações de frequência
    max_alerts_per_hour: int = 5
    max_alerts_per_day: int = 20
    cooldown_minutes: int = 30
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()

@dataclass
class AlertMessage:
    """Mensagem de alerta a ser enviada"""
    rule_id: str
    product: Dict[str, Any]
    channel: AlertChannel
    priority: AlertPriority
    subject: str
    content: str
    created_at: str = None
    status: AlertStatus = AlertStatus.PENDING
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()

class EmailNotifier:
    """Notificador por email"""
    
    def __init__(self, smtp_server: str, smtp_port: int, username: str, password: str):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
    
    def send(self, to_email: str, subject: str, content: str) -> bool:
        """Envia email"""
        try:
            msg = email.mime.multipart.MIMEMultipart()
            msg['From'] = self.username
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(email.mime.text.MIMEText(content, 'html'))
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)
            
            logger.info(f"Email enviado para {to_email}: {subject}")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao enviar email: {e}")
            return False

class WebhookNotifier:
    """Notificador por webhook"""
    
    def __init__(self, webhook_url: str, headers: Dict[str, str] = None):
        self.webhook_url = webhook_url
        self.headers = headers or {'Content-Type': 'application/json'}
    
    def send(self, data: Dict[str, Any]) -> bool:
        """Envia webhook"""
        try:
            response = requests.post(
                self.webhook_url,
                json=data,
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            
            logger.info(f"Webhook enviado: {response.status_code}")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao enviar webhook: {e}")
            return False

class DesktopNotifier:
    """Notificador desktop (Windows)"""
    
    @staticmethod
    def send(title: str, message: str) -> bool:
        """Envia notificação desktop"""
        try:
            import win10toast
            toaster = win10toast.ToastNotifier()
            toaster.show_toast(title, message, duration=10)
            
            logger.info(f"Notificação desktop enviada: {title}")
            return True
            
        except ImportError:
            logger.warning("win10toast não instalado - notificação desktop não disponível")
            return False
        except Exception as e:
            logger.error(f"Erro ao enviar notificação desktop: {e}")
            return False

class AlertSystem:
    """Sistema principal de alertas"""
    
    def __init__(self, db_path: str = "data/deals.db", config: Dict[str, Any] = None):
        self.db_path = db_path
        self.config = config or {}
        self.rules: Dict[str, AlertRule] = {}
        self.message_queue: List[AlertMessage] = []
        
        # Inicializar notificadores
        self.email_notifier = None
        self.webhook_notifier = None
        
        if 'email' in self.config:
            email_config = self.config['email']
            self.email_notifier = EmailNotifier(
                email_config.get('smtp_server'),
                email_config.get('smtp_port', 587),
                email_config.get('username'),
                email_config.get('password')
            )
        
        if 'webhook' in self.config:
            webhook_config = self.config['webhook']
            self.webhook_notifier = WebhookNotifier(
                webhook_config.get('url'),
                webhook_config.get('headers')
            )
        
        self._init_database()
        self._load_rules()
    
    def _init_database(self):
        """Inicializa tabelas de alertas no banco"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS alert_rules (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT,
                    criteria TEXT NOT NULL,
                    channels TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    enabled BOOLEAN DEFAULT 1,
                    created_at TEXT NOT NULL,
                    last_triggered TEXT,
                    trigger_count INTEGER DEFAULT 0,
                    max_alerts_per_hour INTEGER DEFAULT 5,
                    max_alerts_per_day INTEGER DEFAULT 20,
                    cooldown_minutes INTEGER DEFAULT 30
                )
            ''')
            
            conn.execute('''
                CREATE TABLE IF NOT EXISTS alert_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    rule_id TEXT NOT NULL,
                    product_id INTEGER,
                    channel TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    content TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    sent_at TEXT,
                    error_message TEXT,
                    FOREIGN KEY (rule_id) REFERENCES alert_rules (id),
                    FOREIGN KEY (product_id) REFERENCES products (id)
                )
            ''')
            
            conn.commit()
    
    def _load_rules(self):
        """Carrega regras do banco de dados"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('SELECT * FROM alert_rules WHERE enabled = 1')
            
            for row in cursor.fetchall():
                rule_data = {
                    'id': row[0],
                    'name': row[1], 
                    'description': row[2],
                    'criteria': AlertCriteria(**json.loads(row[3])),
                    'channels': [AlertChannel(c) for c in json.loads(row[4])],
                    'priority': AlertPriority(row[5]),
                    'enabled': bool(row[6]),
                    'created_at': row[7],
                    'last_triggered': row[8],
                    'trigger_count': row[9],
                    'max_alerts_per_hour': row[10],
                    'max_alerts_per_day': row[11],
                    'cooldown_minutes': row[12]
                }
                
                self.rules[row[0]] = AlertRule(**rule_data)
    
    def add_rule(self, rule: AlertRule) -> bool:
        """Adiciona nova regra de alerta"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    INSERT OR REPLACE INTO alert_rules 
                    (id, name, description, criteria, channels, priority, enabled, 
                     created_at, last_triggered, trigger_count, max_alerts_per_hour,
                     max_alerts_per_day, cooldown_minutes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    rule.id, rule.name, rule.description,
                    json.dumps(asdict(rule.criteria)),
                    json.dumps([c.value for c in rule.channels]),
                    rule.priority.value, rule.enabled, rule.created_at,
                    rule.last_triggered, rule.trigger_count,
                    rule.max_alerts_per_hour, rule.max_alerts_per_day,
                    rule.cooldown_minutes
                ))
                conn.commit()
            
            self.rules[rule.id] = rule
            logger.info(f"Regra de alerta adicionada: {rule.name}")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao adicionar regra: {e}")
            return False
    
    def remove_rule(self, rule_id: str) -> bool:
        """Remove regra de alerta"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('DELETE FROM alert_rules WHERE id = ?', (rule_id,))
                conn.commit()
            
            if rule_id in self.rules:
                del self.rules[rule_id]
            
            logger.info(f"Regra removida: {rule_id}")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao remover regra: {e}")
            return False
    
    def check_products(self, products: List[Dict[str, Any]]) -> List[AlertMessage]:
        """Verifica produtos contra todas as regras ativas"""
        messages = []
        
        for product in products:
            for rule in self.rules.values():
                if not rule.enabled:
                    continue
                
                # Verificar se produto atende aos critérios
                if rule.criteria.matches_product(product):
                    # Verificar limitações de frequência
                    if self._can_trigger_alert(rule):
                        # Criar mensagens para todos os canais da regra
                        for channel in rule.channels:
                            message = self._create_alert_message(rule, product, channel)
                            messages.append(message)
                        
                        # Atualizar estatísticas da regra
                        self._update_rule_stats(rule)
        
        return messages
    
    def _can_trigger_alert(self, rule: AlertRule) -> bool:
        """Verifica se regra pode disparar alerta (limitações de frequência)"""
        now = datetime.now()
        
        # Verificar cooldown
        if rule.last_triggered:
            last_trigger = datetime.fromisoformat(rule.last_triggered)
            cooldown_delta = timedelta(minutes=rule.cooldown_minutes)
            if now - last_trigger < cooldown_delta:
                return False
        
        # Verificar limite por hora/dia
        with sqlite3.connect(self.db_path) as conn:
            # Alertas na última hora
            hour_ago = (now - timedelta(hours=1)).isoformat()
            cursor = conn.execute(
                'SELECT COUNT(*) FROM alert_history WHERE rule_id = ? AND created_at > ?',
                (rule.id, hour_ago)
            )
            hour_count = cursor.fetchone()[0]
            
            if hour_count >= rule.max_alerts_per_hour:
                return False
            
            # Alertas no último dia
            day_ago = (now - timedelta(days=1)).isoformat()
            cursor = conn.execute(
                'SELECT COUNT(*) FROM alert_history WHERE rule_id = ? AND created_at > ?',
                (rule.id, day_ago)
            )
            day_count = cursor.fetchone()[0]
            
            if day_count >= rule.max_alerts_per_day:
                return False
        
        return True
    
    def _create_alert_message(self, rule: AlertRule, product: Dict[str, Any], channel: AlertChannel) -> AlertMessage:
        """Cria mensagem de alerta formatada"""
        # Formatação baseada no canal
        if channel == AlertChannel.EMAIL:
            subject = self._format_email_subject(rule, product)
            content = self._format_email_content(rule, product)
        else:
            subject = f"🔔 {rule.name}"
            content = self._format_generic_content(rule, product)
        
        return AlertMessage(
            rule_id=rule.id,
            product=product,
            channel=channel,
            priority=rule.priority,
            subject=subject,
            content=content
        )
    
    def _format_email_subject(self, rule: AlertRule, product: Dict[str, Any]) -> str:
        """Formata subject do email"""
        price = product.get('price', 0)
        discount = product.get('discount_percentage', 0)
        
        if discount > 0:
            return f"🔥 Oferta: {product.get('title', 'Produto')} - {discount:.0f}% OFF (R$ {price:.2f})"
        else:
            return f"📢 Alerta: {product.get('title', 'Produto')} - R$ {price:.2f}"
    
    def _format_email_content(self, rule: AlertRule, product: Dict[str, Any]) -> str:
        """Formata conteúdo HTML do email"""
        price = product.get('price', 0)
        original_price = product.get('original_price', price)
        discount = product.get('discount_percentage', 0)
        site = product.get('site', 'N/A')
        url = product.get('url', '#')
        
        savings = original_price - price if original_price > price else 0
        
        html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #e74c3c;">🔔 Alerta de Oferta - {rule.name}</h2>
                
                <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h3 style="margin-top: 0; color: #2c3e50;">{product.get('title', 'Produto')}</h3>
                    
                    <div style="display: flex; gap: 20px; margin: 15px 0;">
                        <div>
                            <strong style="color: #27ae60; font-size: 24px;">R$ {price:.2f}</strong>
                            {f'<span style="color: #7f8c8d; text-decoration: line-through; margin-left: 10px;">R$ {original_price:.2f}</span>' if discount > 0 else ''}
                        </div>
                    </div>
                    
                    {f'<div style="background: #27ae60; color: white; padding: 8px 15px; border-radius: 20px; display: inline-block; margin: 10px 0;"><strong>{discount:.0f}% OFF - Economia de R$ {savings:.2f}</strong></div>' if discount > 0 else ''}
                    
                    <p><strong>Site:</strong> {site.title()}</p>
                    <p><strong>Detectado em:</strong> {datetime.now().strftime('%d/%m/%Y às %H:%M')}</p>
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{url}" style="background: #3498db; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; font-weight: bold; display: inline-block;">🛒 Ver Oferta</a>
                </div>
                
                <hr style="border: none; border-top: 1px solid #eee; margin: 30px 0;">
                <p style="color: #7f8c8d; font-size: 12px; text-align: center;">
                    Este alerta foi enviado pelo sistema Deal Finder<br>
                    Para gerenciar seus alertas, acesse o dashboard
                </p>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def _format_generic_content(self, rule: AlertRule, product: Dict[str, Any]) -> str:
        """Formata conteúdo genérico para outros canais"""
        price = product.get('price', 0)
        discount = product.get('discount_percentage', 0)
        site = product.get('site', 'N/A')
        
        content = f"""
🔔 {rule.name}

📦 {product.get('title', 'Produto')}
💰 R$ {price:.2f}
{f'🔥 {discount:.0f}% OFF' if discount > 0 else ''}
🏪 {site.title()}
⏰ {datetime.now().strftime('%d/%m/%Y %H:%M')}

{product.get('url', '')}
        """.strip()
        
        return content
    
    def _update_rule_stats(self, rule: AlertRule):
        """Atualiza estatísticas da regra"""
        rule.last_triggered = datetime.now().isoformat()
        rule.trigger_count += 1
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                UPDATE alert_rules 
                SET last_triggered = ?, trigger_count = ?
                WHERE id = ?
            ''', (rule.last_triggered, rule.trigger_count, rule.id))
            conn.commit()
    
    def send_alerts(self, messages: List[AlertMessage]) -> Dict[str, int]:
        """Envia todas as mensagens de alerta"""
        stats = {
            'sent': 0,
            'failed': 0,
            'total': len(messages)
        }
        
        for message in messages:
            success = self._send_single_alert(message)
            
            if success:
                message.status = AlertStatus.SENT
                stats['sent'] += 1
            else:
                message.status = AlertStatus.FAILED
                stats['failed'] += 1
            
            # Salvar no histórico
            self._save_alert_history(message)
        
        logger.info(f"Alertas enviados: {stats['sent']}/{stats['total']}")
        return stats
    
    def _send_single_alert(self, message: AlertMessage) -> bool:
        """Envia um único alerta"""
        try:
            if message.channel == AlertChannel.EMAIL and self.email_notifier:
                to_email = self.config.get('email', {}).get('to_email')
                if to_email:
                    return self.email_notifier.send(to_email, message.subject, message.content)
            
            elif message.channel == AlertChannel.WEBHOOK and self.webhook_notifier:
                webhook_data = {
                    'rule_id': message.rule_id,
                    'priority': message.priority.value,
                    'subject': message.subject,
                    'content': message.content,
                    'product': message.product,
                    'timestamp': message.created_at
                }
                return self.webhook_notifier.send(webhook_data)
            
            elif message.channel == AlertChannel.DESKTOP:
                return DesktopNotifier.send(message.subject, message.content)
            
            elif message.channel == AlertChannel.LOG:
                logger.info(f"ALERTA: {message.subject} | {message.content}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Erro ao enviar alerta {message.channel.value}: {e}")
            return False
    
    def _save_alert_history(self, message: AlertMessage):
        """Salva alerta no histórico"""
        try:
            product_id = message.product.get('id')
            
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    INSERT INTO alert_history 
                    (rule_id, product_id, channel, priority, subject, content, 
                     status, created_at, sent_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    message.rule_id, product_id, message.channel.value,
                    message.priority.value, message.subject, message.content,
                    message.status.value, message.created_at,
                    datetime.now().isoformat() if message.status == AlertStatus.SENT else None
                ))
                conn.commit()
                
        except Exception as e:
            logger.error(f"Erro ao salvar histórico de alerta: {e}")
    
    def get_alert_stats(self, hours: int = 24) -> Dict[str, Any]:
        """Retorna estatísticas de alertas"""
        since = (datetime.now() - timedelta(hours=hours)).isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('''
                SELECT 
                    status,
                    channel,
                    priority,
                    COUNT(*) as count
                FROM alert_history 
                WHERE created_at > ?
                GROUP BY status, channel, priority
            ''', (since,))
            
            stats = {
                'total_alerts': 0,
                'by_status': {},
                'by_channel': {},
                'by_priority': {},
                'active_rules': len([r for r in self.rules.values() if r.enabled]),
                'period_hours': hours
            }
            
            for row in cursor.fetchall():
                status, channel, priority, count = row
                stats['total_alerts'] += count
                
                stats['by_status'][status] = stats['by_status'].get(status, 0) + count
                stats['by_channel'][channel] = stats['by_channel'].get(channel, 0) + count
                stats['by_priority'][priority] = stats['by_priority'].get(priority, 0) + count
        
        return stats

class AlertPresets:
    """Regras de alerta pré-definidas"""
    
    @staticmethod
    def high_discount_deals(min_discount: float = 40.0) -> AlertRule:
        """Alertas para ofertas com alto desconto"""
        criteria = AlertCriteria(
            min_discount=min_discount,
            in_stock=True
        )
        
        return AlertRule(
            id="high_discount_deals",
            name="Ofertas com Alto Desconto",
            description=f"Produtos com desconto ≥ {min_discount}%",
            criteria=criteria,
            channels=[AlertChannel.EMAIL, AlertChannel.LOG],
            priority=AlertPriority.HIGH,
            max_alerts_per_hour=3,
            cooldown_minutes=60
        )
    
    @staticmethod
    def price_drop_alert(keywords: List[str], max_price: float) -> AlertRule:
        """Alerta quando produtos específicos ficam abaixo de um preço"""
        criteria = AlertCriteria(
            keywords=keywords,
            max_price=max_price
        )
        
        return AlertRule(
            id=f"price_drop_{'_'.join(keywords[:2])}",
            name=f"Preço Baixo: {', '.join(keywords)}",
            description=f"Quando {', '.join(keywords)} ficarem abaixo de R$ {max_price}",
            criteria=criteria,
            channels=[AlertChannel.EMAIL, AlertChannel.DESKTOP],
            priority=AlertPriority.MEDIUM,
            max_alerts_per_hour=2,
            cooldown_minutes=120
        )
    
    @staticmethod
    def site_specific_deals(site: str, min_discount: float = 25.0) -> AlertRule:
        """Alertas para ofertas de site específico"""
        criteria = AlertCriteria(
            sites=[site],
            min_discount=min_discount
        )
        
        return AlertRule(
            id=f"deals_{site}",
            name=f"Ofertas {site.title()}",
            description=f"Ofertas com ≥{min_discount}% de desconto no {site.title()}",
            criteria=criteria,
            channels=[AlertChannel.LOG, AlertChannel.WEBHOOK],
            priority=AlertPriority.MEDIUM,
            max_alerts_per_hour=5,
            cooldown_minutes=30
        )
    
    @staticmethod
    def weekend_only_alerts(keywords: List[str]) -> AlertRule:
        """Alertas apenas nos finais de semana"""
        criteria = AlertCriteria(
            keywords=keywords,
            active_days=[5, 6],  # Sábado e domingo
            min_discount=20.0
        )
        
        return AlertRule(
            id=f"weekend_{'_'.join(keywords[:2])}",
            name=f"Ofertas de Fim de Semana: {', '.join(keywords)}",
            description=f"Alertas para {', '.join(keywords)} apenas nos finais de semana",
            criteria=criteria,
            channels=[AlertChannel.EMAIL],
            priority=AlertPriority.LOW,
            max_alerts_per_day=5,
            cooldown_minutes=180
        )