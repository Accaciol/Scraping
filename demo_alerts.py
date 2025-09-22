#!/usr/bin/env python3
"""
Demo do Sistema de Alertas - Demonstração sem dependências externas
"""
import sys
import os
import json
from datetime import datetime

# Adiciona o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from notifications.alert_system import (
    AlertSystem, AlertRule, AlertCriteria, AlertChannel, 
    AlertPriority, AlertPresets
)

def demo_alert_creation():
    """Demonstra criação de diferentes tipos de alertas"""
    print("🎯 DEMO: Criação de Alertas Personalizados")
    print("-" * 40)
    
    # 1. Alerta para smartphones baratos
    print("\n1. 📱 Alerta: Smartphones até R$ 800")
    smartphone_rule = AlertPresets.price_drop_alert(
        keywords=['smartphone', 'celular'],
        max_price=800.0
    )
    print(f"   ID: {smartphone_rule.id}")
    print(f"   Canais: {[c.value for c in smartphone_rule.channels]}")
    print(f"   Prioridade: {smartphone_rule.priority.value}")
    
    # 2. Alerta para ofertas de alto desconto
    print("\n2. 🔥 Alerta: Ofertas com 40%+ desconto")
    high_discount_rule = AlertPresets.high_discount_deals(min_discount=40.0)
    print(f"   ID: {high_discount_rule.id}")
    print(f"   Cooldown: {high_discount_rule.cooldown_minutes} minutos")
    print(f"   Max por hora: {high_discount_rule.max_alerts_per_hour}")
    
    # 3. Alerta específico por site
    print("\n3. 🏪 Alerta: Ofertas Amazon")
    amazon_rule = AlertPresets.site_specific_deals('amazon', min_discount=25.0)
    print(f"   ID: {amazon_rule.id}")
    print(f"   Descrição: {amazon_rule.description}")
    
    # 4. Alerta apenas fins de semana
    print("\n4. 🎉 Alerta: Ofertas de fim de semana")
    weekend_rule = AlertPresets.weekend_only_alerts(['notebook', 'tv'])
    print(f"   ID: {weekend_rule.id}")
    print(f"   Dias ativos: {weekend_rule.criteria.active_days} (5=sáb, 6=dom)")
    
    return [smartphone_rule, high_discount_rule, amazon_rule, weekend_rule]

def demo_alert_matching():
    """Demonstra como produtos são avaliados contra critérios"""
    print("\n\n🔍 DEMO: Avaliação de Produtos")
    print("-" * 40)
    
    # Produtos de teste
    test_products = [
        {
            'id': 1,
            'title': 'Smartphone Samsung Galaxy A54 128GB',
            'price': 699.99,
            'original_price': 999.99,
            'discount_percentage': 30.0,
            'site': 'amazon',
            'category': 'eletrônicos'
        },
        {
            'id': 2,
            'title': 'Notebook Dell Inspiron 15 i7',
            'price': 2499.99,
            'original_price': 3499.99,
            'discount_percentage': 28.6,
            'site': 'magazineluiza',
            'category': 'informática'
        },
        {
            'id': 3,
            'title': 'Smart TV Samsung 55" 4K',
            'price': 1899.99,
            'original_price': 3999.99,
            'discount_percentage': 52.5,
            'site': 'americanas',
            'category': 'eletrônicos'
        }
    ]
    
    # Critérios de teste
    criteria_tests = [
        {
            'name': 'Smartphones até R$ 800',
            'criteria': AlertCriteria(
                keywords=['smartphone'],
                max_price=800.0
            )
        },
        {
            'name': 'Alto desconto (≥40%)',
            'criteria': AlertCriteria(
                min_discount=40.0
            )
        },
        {
            'name': 'Produtos Amazon com desconto',
            'criteria': AlertCriteria(
                sites=['amazon'],
                min_discount=20.0
            )
        }
    ]
    
    for i, product in enumerate(test_products, 1):
        print(f"\n📦 Produto {i}: {product['title'][:40]}...")
        print(f"   💰 R$ {product['price']} ({product['discount_percentage']:.1f}% OFF)")
        print(f"   🏪 {product['site'].title()}")
        
        for criteria_test in criteria_tests:
            matches = criteria_test['criteria'].matches_product(product)
            status = "✅ MATCH" if matches else "❌ No match"
            print(f"   {status} - {criteria_test['name']}")

def demo_alert_system_integration():
    """Demonstra integração completa do sistema"""
    print("\n\n🔧 DEMO: Sistema Integrado")
    print("-" * 40)
    
    # Configuração simplificada (sem email real)
    config = {
        'email': {
            'enabled': False  # Desabilitado para demo
        },
        'webhook': {
            'enabled': False  # Desabilitado para demo
        },
        'desktop': {
            'enabled': False  # Desabilitado para demo
        }
    }
    
    # Inicializar sistema
    alert_system = AlertSystem(db_path="data/deals.db", config=config)
    
    # Adicionar regra de demonstração
    demo_criteria = AlertCriteria(
        keywords=['smartphone', 'notebook'],
        min_discount=25.0,
        max_price=2000.0
    )
    
    demo_rule = AlertRule(
        id="demo_rule",
        name="Demo: Eletrônicos com Desconto",
        description="Demonstração do sistema de alertas",
        criteria=demo_criteria,
        channels=[AlertChannel.LOG],  # Apenas log para demo
        priority=AlertPriority.MEDIUM,
        max_alerts_per_hour=10,
        cooldown_minutes=1  # Reduzido para demo
    )
    
    # Adicionar regra
    success = alert_system.add_rule(demo_rule)
    print(f"✅ Regra adicionada: {success}")
    
    # Produto de demonstração
    demo_product = {
        'id': 999,
        'title': 'Notebook Gamer Acer Nitro 5 RTX 3060',
        'price': 1799.99,
        'original_price': 2499.99,
        'discount_percentage': 28.0,
        'site': 'kabum',
        'category': 'informática',
        'url': 'https://example.com/notebook-gamer'
    }
    
    print(f"\n📱 Produto de teste: {demo_product['title']}")
    print(f"   💰 R$ {demo_product['price']} (era R$ {demo_product['original_price']})")
    print(f"   🔥 {demo_product['discount_percentage']}% de desconto")
    
    # Verificar produto contra regras
    alert_messages = alert_system.check_products([demo_product])
    
    print(f"\n🔔 Resultado:")
    print(f"   Alertas gerados: {len(alert_messages)}")
    
    if alert_messages:
        for msg in alert_messages:
            print(f"   📢 Canal: {msg.channel.value}")
            print(f"   📝 Assunto: {msg.subject}")
            print(f"   ⚡ Prioridade: {msg.priority.value}")
    
    # Enviar alertas (será apenas log)
    if alert_messages:
        stats = alert_system.send_alerts(alert_messages)
        print(f"\n📊 Estatísticas de envio:")
        print(f"   ✅ Enviados: {stats['sent']}")
        print(f"   ❌ Falhas: {stats['failed']}")
        print(f"   📈 Total: {stats['total']}")
    
    # Estatísticas do sistema
    system_stats = alert_system.get_alert_stats(hours=24)
    print(f"\n📈 Estatísticas do sistema (24h):")
    print(f"   Total de alertas: {system_stats['total_alerts']}")
    print(f"   Regras ativas: {system_stats['active_rules']}")

def main():
    """Função principal da demonstração"""
    print("🔔 DEMONSTRAÇÃO DO SISTEMA DE ALERTAS INTELIGENTE")
    print("=" * 60)
    
    try:
        # Executar demonstrações
        demo_rules = demo_alert_creation()
        demo_alert_matching()
        demo_alert_system_integration()
        
        print("\n" + "=" * 60)
        print("✅ DEMONSTRAÇÃO CONCLUÍDA COM SUCESSO!")
        
        print("\n🚀 Funcionalidades demonstradas:")
        print("   ✓ Criação de alertas personalizados")
        print("   ✓ Múltiplos critérios de filtragem")
        print("   ✓ Diferentes canais de notificação")
        print("   ✓ Sistema de prioridades")
        print("   ✓ Controle de frequência")
        print("   ✓ Avaliação de produtos em tempo real")
        print("   ✓ Integração com banco de dados")
        print("   ✓ Estatísticas e monitoramento")
        
        print("\n📋 Próximos passos:")
        print("   1. Configurar credenciais de email em config/alerts_config.json")
        print("   2. Adicionar webhook do Slack/Discord se desejado")
        print("   3. Integrar com sistema principal de scraping")
        print("   4. Configurar alertas personalizados via interface")
        
    except Exception as e:
        print(f"\n❌ Erro durante demonstração: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()