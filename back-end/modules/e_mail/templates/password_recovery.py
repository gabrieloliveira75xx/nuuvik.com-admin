"""
Template de e-mail de recuperação de senha
"""

from jinja2 import Template


class PasswordRecoveryTemplate:
    """Template para e-mail de recuperação de senha"""
    
    def __init__(self):
        self.html_template = Template("""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Recuperação de Senha - Nuuvik</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f8fafc;
        }
        .container {
            background: white;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%);
            color: white;
            padding: 40px 30px;
            text-align: center;
        }
        .logo {
            font-size: 32px;
            font-weight: bold;
            margin-bottom: 10px;
        }
        .content {
            padding: 40px 30px;
        }
        .title {
            font-size: 28px;
            font-weight: bold;
            color: #1f2937;
            margin-bottom: 20px;
            text-align: center;
        }
        .text {
            font-size: 16px;
            color: #6b7280;
            margin-bottom: 30px;
            text-align: center;
        }
        .password-box {
            background: #f8fafc;
            border: 2px solid #e5e7eb;
            border-radius: 8px;
            padding: 20px;
            margin: 30px 0;
            text-align: center;
        }
        .password-label {
            font-size: 14px;
            color: #6b7280;
            margin-bottom: 10px;
        }
        .password-value {
            font-size: 24px;
            font-weight: bold;
            color: #1f2937;
            font-family: 'Courier New', monospace;
            letter-spacing: 2px;
            background: white;
            padding: 15px;
            border-radius: 6px;
            border: 1px solid #e5e7eb;
        }
        .security-warning {
            background: #fee2e2;
            border-left: 4px solid #ef4444;
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0;
        }
        .security-warning-title {
            font-weight: bold;
            color: #991b1b;
            margin-bottom: 5px;
        }
        .security-warning-text {
            color: #7f1d1d;
            font-size: 14px;
        }
        .recommendation {
            background: #dbeafe;
            border-left: 4px solid #2563eb;
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0;
        }
        .recommendation-title {
            font-weight: bold;
            color: #1e3a8a;
            margin-bottom: 5px;
        }
        .recommendation-text {
            color: #1e40af;
            font-size: 14px;
        }
        .footer {
            background: #f8fafc;
            padding: 30px;
            text-align: center;
            border-top: 1px solid #e5e7eb;
        }
        .footer-text {
            color: #6b7280;
            font-size: 14px;
            margin-bottom: 15px;
        }
        @media (max-width: 600px) {
            .header, .content, .footer {
                padding: 20px;
            }
            .password-value {
                font-size: 18px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="logo">🔑 Nuuvik</div>
            <p style="margin: 0; opacity: 0.9;">Recuperação de Senha</p>
        </div>
        
        <div class="content">
            <h1 class="title">Olá, {{ user_name }}!</h1>
            
            <p class="text">
                Você solicitou a recuperação de senha da sua conta. Conforme solicitado, 
                aqui está sua senha atual:
            </p>
            
            <div class="password-box">
                <div class="password-label">Sua senha atual é:</div>
                <div class="password-value">{{ password }}</div>
            </div>
            
            <div class="security-warning">
                <div class="security-warning-title">⚠️ Importante!</div>
                <div class="security-warning-text">
                    Se você não solicitou esta recuperação de senha, entre em contato com nosso 
                    suporte imediatamente. Alguém pode estar tentando acessar sua conta.
                </div>
            </div>
            
            <div class="recommendation">
                <div class="recommendation-title">💡 Recomendação de Segurança</div>
                <div class="recommendation-text">
                    Para manter sua conta segura, recomendamos que você:
                    <ul style="margin: 10px 0; padding-left: 20px;">
                        <li>Use senhas únicas para cada serviço</li>
                        <li>Não compartilhe sua senha com ninguém</li>
                        <li>Utilize um gerenciador de senhas confiável</li>
                    </ul>
                </div>
            </div>
            
            <p style="text-align: center; color: #6b7280; font-size: 14px; margin-top: 30px;">
                Após fazer login, você pode acessar sua conta normalmente com esta senha.
            </p>
        </div>
        
        <div class="footer">
            <p class="footer-text">
                <strong>Nuuvik</strong><br>
                Transformando visões em soluções digitais
            </p>
            
            <p style="color: #9ca3af; font-size: 12px; margin-top: 20px;">
                Este e-mail foi enviado para {{ user_email }} em resposta a uma solicitação 
                de recuperação de senha. Se você não fez esta solicitação, entre em contato 
                com nosso suporte imediatamente.
            </p>
        </div>
    </div>
</body>
</html>
        """)
        
        self.text_template = Template("""
Recuperação de Senha - Nuuvik

Olá, {{ user_name }}!

Você solicitou a recuperação de senha da sua conta. Conforme solicitado, 
aqui está sua senha atual:

═══════════════════════════════
    {{ password }}
═══════════════════════════════

⚠️ IMPORTANTE!
Se você não solicitou esta recuperação de senha, entre em contato com nosso 
suporte imediatamente. Alguém pode estar tentando acessar sua conta.

💡 RECOMENDAÇÃO DE SEGURANÇA
Para manter sua conta segura, recomendamos que você:
• Use senhas únicas para cada serviço
• Não compartilhe sua senha com ninguém
• Utilize um gerenciador de senhas confiável

Após fazer login, você pode acessar sua conta normalmente com esta senha.

---
Nuuvik - Transformando visões em soluções digitais
Website: https://nuuvik.com
Suporte: contato@nuuvik.com

Este e-mail foi enviado para {{ user_email }} em resposta a uma solicitação 
de recuperação de senha. Se você não fez esta solicitação, entre em contato 
com nosso suporte imediatamente.
        """)
    
    def render(self, user_name: str, user_email: str, password: str) -> str:
        """Renderiza o template HTML"""
        return self.html_template.render(
            user_name=user_name,
            user_email=user_email,
            password=password
        )
    
    def render_text(self, user_name: str, user_email: str, password: str) -> str:
        """Renderiza o template em texto simples"""
        return self.text_template.render(
            user_name=user_name,
            user_email=user_email,
            password=password
        )

