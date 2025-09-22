#!/usr/bin/env python3
"""
Gerenciador de Alertas - Interface para o sistema de alertas
"""
import json
import sys
import os
from typing import Dict, List, Any, Optional
from datetime import datetime

# Adiciona o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from notifications.alert_system import (
    AlertSystem, AlertRule, AlertCriteria, AlertChannel, 
    AlertPriority, AlertPresets
)
from price_monitor.price_tracker import PriceTracker
from config.settings import Settings

class AlertManager:
    """Gerenciador principal do sistema de alertas"""
    
    def __init__(self, config_path: str = "config/alerts_config.json"):
        self.config_path = config_path
        self.config = self._load_config()
        
        # Inicializar componentes
        self.settings = Settings()
        self.price_tracker = PriceTracker(self.settings)
        self.alert_system = AlertSystem(
            db_path="data/deals.db",
            config=self.config.get('alerts', {})
        )
        
        # Carregar regras padrão se necessário
        self._setup_default_rules()
    
    def _load_config(self) -> Dict[str, Any]:
        """Carrega configuração de alertas"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"⚠️ Arquivo de configuração não encontrado: {self.config_path}")
            return {'alerts': {'enabled': False}}
        except json.JSONDecodeError as e:
            print(f"❌ Erro ao decodificar configuração: {e}")
            return {'alerts': {'enabled': False}}
    
    def _setup_default_rules(self):
        """Configura regras padrão se não existirem"""
        existing_rules = list(self.alert_system.rules.keys())
        default_rules_config = self.config.get('alerts', {}).get('default_rules', [])
        
        for rule_config in default_rules_config:
            rule_id = rule_config['id']
            
            if rule_id not in existing_rules:
                # Converter configuração para objetos
                criteria = AlertCriteria(**rule_config['criteria'])
                channels = [AlertChannel(c) for c in rule_config['channels']]
                priority = AlertPriority(rule_config['priority'])
                
                rule = AlertRule(
                    id=rule_id,
                    name=rule_config['name'],
                    description=rule_config['description'],
                    criteria=criteria,
                    channels=channels,
                    priority=priority,
                    max_alerts_per_hour=rule_config.get('max_alerts_per_hour', 5),
                    cooldown_minutes=rule_config.get('cooldown_minutes', 30)
                )
                
                self.alert_system.add_rule(rule)
                print(f"✅ Regra padrão adicionada: {rule.name}")
    
    def add_quick_alert(self, name: str, keywords: List[str], max_price: Optional[float] = None, 
                       min_discount: Optional[float] = None, sites: Optional[List[str]] = None) -> bool:
        """Adiciona alerta rápido com parâmetros simples"""
        
        criteria = AlertCriteria(
            keywords=keywords,
            max_price=max_price,
            min_discount=min_discount,
            sites=sites
        )
        
        # Determinar prioridade baseada nos critérios
        if min_discount and min_discount >= 40:
            priority = AlertPriority.HIGH
        elif min_discount and min_discount >= 25:
            priority = AlertPriority.MEDIUM
        else:
            priority = AlertPriority.LOW
        
        # Gerar ID único
        rule_id = f"quick_{name.lower().replace(' ', '_')}_{int(datetime.now().timestamp())}"
        
        rule = AlertRule(
            id=rule_id,
            name=name,
            description=f"Alerta rápido para: {', '.join(keywords)}",
            criteria=criteria,
            channels=[AlertChannel.EMAIL, AlertChannel.LOG],
            priority=priority,
            max_alerts_per_hour=3,
            cooldown_minutes=60
        )
        
        return self.alert_system.add_rule(rule)
    
    def check_new_deals(self) -> Dict[str, Any]:
        """Verifica novos deals e envia alertas"""
        if not self.config.get('alerts', {}).get('enabled', False):
            return {'status': 'disabled', 'message': 'Sistema de alertas desabilitado'}
        
        try:
            # Buscar deals recentes (últimas 2 horas)
            recent_deals = self.price_tracker.get_recent_deals(hours=2)
            
            if not recent_deals:
                return {
                    'status': 'no_deals',
                    'message': 'Nenhum deal recente encontrado',
                    'alerts_sent': 0
                }
            
            # Verificar contra regras de alerta
            alert_messages = self.alert_system.check_products(recent_deals)
            
            if not alert_messages:
                return {
                    'status': 'no_matches',
                    'message': f'{len(recent_deals)} deals verificados, nenhum match',
                    'alerts_sent': 0,
                    'deals_checked': len(recent_deals)
                }
            
            # Enviar alertas
            send_stats = self.alert_system.send_alerts(alert_messages)
            
            return {
                'status': 'success',
                'message': f'Alertas processados com sucesso',
                'deals_checked': len(recent_deals),
                'alerts_generated': len(alert_messages),
                'alerts_sent': send_stats['sent'],
                'alerts_failed': send_stats['failed']
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Erro ao processar alertas: {e}',
                'alerts_sent': 0
            }
    
    def get_alert_dashboard(self) -> Dict[str, Any]:
        """Retorna dados para dashboard de alertas"""
        stats_24h = self.alert_system.get_alert_stats(hours=24)
        stats_7d = self.alert_system.get_alert_stats(hours=168)  # 7 dias
        
        active_rules = [
            {
                'id': rule.id,
                'name': rule.name,
                'description': rule.description,
                'channels': [c.value for c in rule.channels],
                'priority': rule.priority.value,
                'trigger_count': rule.trigger_count,
                'last_triggered': rule.last_triggered,
                'enabled': rule.enabled
            }
            for rule in self.alert_system.rules.values()
            if rule.enabled
        ]
        
        return {
            'stats': {
                '24h': stats_24h,
                '7d': stats_7d
            },
            'active_rules': active_rules,
            'total_rules': len(self.alert_system.rules),
            'config_status': {
                'email_enabled': self.config.get('alerts', {}).get('email', {}).get('enabled', False),
                'webhook_enabled': self.config.get('alerts', {}).get('webhook', {}).get('enabled', False),
                'desktop_enabled': self.config.get('alerts', {}).get('desktop', {}).get('enabled', False)
            }
        }
    
    def test_alert_system(self) -> Dict[str, Any]:
        """Testa o sistema de alertas com dados simulados"""
        print("🧪 Testando sistema de alertas...")
        
        # Produto de teste
        test_product = {
            'id': 999999,
            'title': 'Smartphone Samsung Galaxy S24 Ultra 256GB',
            'price': 2999.99,
            'original_price': 4999.99,
            'discount_percentage': 40.0,
            'site': 'amazon',
            'category': 'eletrônicos',
            'url': 'https://example.com/test-product',
            'has_deal': True
        }
        
        # Verificar contra regras
        alert_messages = self.alert_system.check_products([test_product])
        
        if not alert_messages:
            return {
                'status': 'no_matches',
                'message': 'Produto de teste não atende a nenhuma regra ativa',
                'active_rules': len(self.alert_system.rules),
                'test_product': test_product
            }
        
        # Enviar alertas de teste
        send_stats = self.alert_system.send_alerts(alert_messages)
        
        return {
            'status': 'success',
            'message': 'Teste de alertas executado com sucesso',
            'alerts_generated': len(alert_messages),
            'alerts_sent': send_stats['sent'],
            'alerts_failed': send_stats['failed'],
            'test_product': test_product,
            'triggered_rules': list(set(msg.rule_id for msg in alert_messages))
        }

def main():
    """Função principal para testes"""
    print("🔔 SISTEMA DE ALERTAS INTELIGENTE - TESTE")
    print("=" * 50)
    
    try:
        # Inicializar gerenciador
        manager = AlertManager()
        
        # Mostrar status do sistema
        dashboard = manager.get_alert_dashboard()
        print(f"\n📊 Status do Sistema:")
        print(f"   Regras ativas: {len(dashboard['active_rules'])}")
        print(f"   Email: {'✅' if dashboard['config_status']['email_enabled'] else '❌'}")
        print(f"   Webhook: {'✅' if dashboard['config_status']['webhook_enabled'] else '❌'}")
        print(f"   Desktop: {'✅' if dashboard['config_status']['desktop_enabled'] else '❌'}")
        
        # Estatísticas 24h
        stats_24h = dashboard['stats']['24h']
        print(f"\n📈 Últimas 24h:")
        print(f"   Total de alertas: {stats_24h['total_alerts']}")
        print(f"   Por status: {stats_24h['by_status']}")
        print(f"   Por canal: {stats_24h['by_channel']}")
        
        # Mostrar regras ativas
        print(f"\n🎯 Regras Ativas ({len(dashboard['active_rules'])}):")
        for rule in dashboard['active_rules'][:5]:  # Mostrar apenas as primeiras 5
            triggered = f" (Disparada {rule['trigger_count']}x)" if rule['trigger_count'] > 0 else ""
            print(f"   • {rule['name']} - {rule['priority'].upper()}{triggered}")
        
        # Teste do sistema
        print("\n🧪 Executando teste...")
        test_result = manager.test_alert_system()
        
        print(f"\n✅ Resultado do teste:")
        print(f"   Status: {test_result['status']}")
        print(f"   Mensagem: {test_result['message']}")
        
        if 'alerts_generated' in test_result:
            print(f"   Alertas gerados: {test_result['alerts_generated']}")
            print(f"   Alertas enviados: {test_result['alerts_sent']}")
            print(f"   Regras disparadas: {test_result['triggered_rules']}")
        
        # Verificar novos deals
        print("\n🔍 Verificando deals recentes...")
        check_result = manager.check_new_deals()
        
        print(f"\n📊 Resultado da verificação:")
        print(f"   Status: {check_result['status']}")
        print(f"   Mensagem: {check_result['message']}")
        
        if 'deals_checked' in check_result:
            print(f"   Deals verificados: {check_result['deals_checked']}")
            print(f"   Alertas enviados: {check_result['alerts_sent']}")
        
        print("\n" + "=" * 50)
        print("✅ TESTE DO SISTEMA DE ALERTAS CONCLUÍDO!")
        
    except Exception as e:
        print(f"\n❌ Erro durante teste: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()