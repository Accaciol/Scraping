"""
Sistema de notificações por email
"""

import smtplib
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import List, Dict, Any

class Notifier:
    def __init__(self, settings):
        self.settings = settings
        self.email_config = settings.get_email_config()
    
    async def send_deal_notifications(self, deals: List[Dict[str, Any]]):
        """Envia notificações sobre ofertas encontradas"""
        if not deals:
            return
        
        if self.email_config.get('enabled', False):
            await self._send_email_notification(deals)
        
        # Adicione aqui outros tipos de notificação (webhook, SMS, etc.)
    
    async def _send_email_notification(self, deals: List[Dict[str, Any]]):
        """Envia notificação por email"""
        try:
            # Configurações do email
            smtp_server = self.email_config.get('smtp_server', 'smtp.gmail.com')
            smtp_port = self.email_config.get('smtp_port', 587)
            username = self.email_config.get('username', '')
            password = self.email_config.get('password', '')
            recipients = self.email_config.get('recipients', [])
            
            if not username or not password or not recipients:
                print("Configurações de email incompletas")
                return
            
            # Cria mensagem
            subject = f"🔥 {len(deals)} Promoções Encontradas!"
            body = self._create_email_body(deals)
            
            msg = MIMEMultipart()
            msg['From'] = username
            msg['To'] = ', '.join(recipients)
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'html'))
            
            # Envia email
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(username, password)
                text = msg.as_string()
                server.sendmail(username, recipients, text)
            
            print(f"Email enviado para {len(recipients)} destinatário(s)")
            
        except Exception as e:
            print(f"Erro ao enviar email: {e}")
    
    def _create_email_body(self, deals: List[Dict[str, Any]]) -> str:
        """Cria corpo do email em HTML"""
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; }}
                .deal {{ 
                    border: 1px solid #ddd; 
                    margin: 10px 0; 
                    padding: 15px; 
                    border-radius: 5px;
                    background-color: #f9f9f9;
                }}
                .deal-title {{ 
                    font-size: 18px; 
                    font-weight: bold; 
                    color: #333;
                    margin-bottom: 10px;
                }}
                .deal-price {{ 
                    font-size: 24px; 
                    color: #e74c3c; 
                    font-weight: bold;
                }}
                .deal-discount {{ 
                    background-color: #2ecc71; 
                    color: white; 
                    padding: 5px 10px; 
                    border-radius: 3px;
                    font-weight: bold;
                }}
                .deal-site {{ 
                    color: #7f8c8d; 
                    font-size: 14px;
                }}
                .deal-link {{ 
                    display: inline-block; 
                    margin-top: 10px; 
                    padding: 10px 20px; 
                    background-color: #3498db; 
                    color: white; 
                    text-decoration: none; 
                    border-radius: 5px;
                }}
            </style>
        </head>
        <body>
            <h1>🔥 Promoções Encontradas!</h1>
            <p>Encontramos {len(deals)} ofertas imperdíveis para você:</p>
        """
        
        for deal in deals:
            discount_text = f"{deal['discount_percentage']:.0f}% OFF"
            price_text = f"R$ {deal['price']:.2f}"
            
            if deal['original_price'] > deal['price']:
                price_text += f" <s style='color: #999;'>R$ {deal['original_price']:.2f}</s>"
            
            html += f"""
            <div class="deal">
                <div class="deal-title">{deal['title']}</div>
                <div class="deal-price">{price_text}</div>
                <span class="deal-discount">{discount_text}</span>
                <div class="deal-site">Site: {deal['site']}</div>
                <a href="{deal['url']}" class="deal-link">Ver Oferta</a>
            </div>
            """
        
        html += f"""
            <hr>
            <p style="color: #7f8c8d; font-size: 12px;">
                Email gerado automaticamente pelo Deal Finder em {datetime.now().strftime('%d/%m/%Y às %H:%M')}
            </p>
        </body>
        </html>
        """
        
        return html
    
    def send_test_notification(self):
        """Envia notificação de teste"""
        test_deal = {
            'title': 'Produto de Teste',
            'price': 99.99,
            'original_price': 199.99,
            'discount_percentage': 50.0,
            'site': 'Teste',
            'url': 'https://exemplo.com'
        }
        
        import asyncio
        asyncio.run(self._send_email_notification([test_deal]))