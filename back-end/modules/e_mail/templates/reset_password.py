"""
Template de e-mail de redefinição de senha
"""

from jinja2 import Template


class ResetPasswordEmailTemplate:
    """Template para e-mail de redefinição de senha"""
    
    def __init__(self):
        self.html_template = Template("""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Redefinição de Senha - Nuuvik</title>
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
            background: linear-gradient(135deg, #dc2626 0%, #ea580c 100%);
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
        .subtitle {
            font-size: 18px;
            color: #6b7280;
            margin-bottom: 30px;
            text-align: center;
        }
        .alert-box {
            background: #fef2f2;
            border: 1px solid #fecaca;
            border-radius: 8px;
            padding: 20px;
            margin: 20px 0;
            text-align: center;
        }
        .alert-icon {
            font-size: 24px;
            margin-bottom: 10px;
        }
        .alert-text {
            color: #dc2626;
            font-weight: bold;
        }
        .reset-button {
            display: inline-block;
            background: linear-gradient(135deg, #dc2626 0%, #ea580c 100%);
            color: white;
            padding: 15px 30px;
            text-decoration: none;
            border-radius: 8px;
            font-weight: bold;
            text-align: center;
            margin: 20px 0;
            transition: transform 0.2s;
        }
        .reset-button:hover {
            transform: translateY(-2px);
        }
        .info-box {
            background: #f0f9ff;
            border: 1px solid #bae6fd;
            border-radius: 8px;
            padding: 20px;
            margin: 20px 0;
        }
        .info-title {
            font-weight: bold;
            color: #0369a1;
            margin-bottom: 10px;
        }
        .info-text {
            color: #0c4a6e;
            font-size: 14px;
            line-height: 1.5;
        }
        .token-info {
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 6px;
            padding: 15px;
            margin: 15px 0;
            font-family: monospace;
            font-size: 12px;
            color: #64748b;
            word-break: break-all;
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
        .security-tips {
            background: #fefce8;
            border: 1px solid #fde047;
            border-radius: 8px;
            padding: 20px;
            margin: 20px 0;
        }
        .security-title {
            font-weight: bold;
            color: #a16207;
            margin-bottom: 10px;
        }
        .security-list {
            color: #a16207;
            font-size: 14px;
            margin: 0;
            padding-left: 20px;
        }
        .security-list li {
            margin-bottom: 5px;
        }
        @media (max-width: 600px) {
            .header, .content, .footer {
                padding: 20px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="logo">🔐 Nuuvik</div>
            <p style="margin: 0; opacity: 0.9;">Redefinição de Senha</p>
        </div>
        
        <div class="content">
            <h1 class="title">Redefinir sua senha</h1>
            <p class="subtitle">Olá, {{ user_name }}!</p>
            
            <div class="alert-box">
                <div class="alert-icon">⚠️</div>
                <div class="alert-text">
                    Foi solicitada a redefinição da senha da sua conta
                </div>
            </div>
            
            <p style="text-align: center; color: #6b7280; margin: 20px 0;">
                Clique no botão abaixo para criar uma nova senha segura:
            </p>
            
            <div style="text-align: center;">
                <a href="{{ reset_url }}" class="reset-button">
                    Redefinir Senha
                </a>
            </div>
            
            <div class="info-box">
                <div class="info-title">ℹ️ Informações importantes:</div>
                <div class="info-text">
                    • Este link é válido por 1 hora<br>
                    • Após redefinir, você precisará fazer login novamente<br>
                    • Se você não solicitou esta redefinição, ignore este e-mail
                </div>
            </div>
            
            <div class="security-tips">
                <div class="security-title">🛡️ Dicas de segurança:</div>
                <ul class="security-list">
                    <li>Use uma senha forte com pelo menos 8 caracteres</li>
                    <li>Combine letras maiúsculas, minúsculas, números e símbolos</li>
                    <li>Não compartilhe sua senha com ninguém</li>
                    <li>Use senhas diferentes para cada conta</li>
                </ul>
            </div>
            
            <div class="token-info">
                <strong>Token de redefinição:</strong><br>
                {{ reset_token }}
            </div>
            
            <p style="text-align: center; color: #6b7280; font-size: 14px; margin-top: 30px;">
                Se o botão não funcionar, copie e cole este link no seu navegador:<br>
                <a href="{{ reset_url }}" style="color: #2563eb; word-break: break-all;">{{ reset_url }}</a>
            </p>
        </div>
        
        <div class="footer">
            <p class="footer-text">
                <strong>Nuuvik</strong><br>
                Transformando visões em soluções digitais
            </p>
            
            <p style="color: #9ca3af; font-size: 12px; margin-top: 20px;">
                Este e-mail foi enviado para {{ user_name }}. Se você não solicitou a redefinição 
                de senha, pode ignorar esta mensagem com segurança.
            </p>
        </div>
    </div>
</body>
</html>
        """)
        
        self.text_template = Template("""
Redefinição de Senha - Nuuvik
==============================

Olá, {{ user_name }}!

⚠️ Foi solicitada a redefinição da senha da sua conta

Clique no link abaixo para criar uma nova senha segura:

{{ reset_url }}

Token de redefinição: {{ reset_token }}

ℹ️ Informações importantes:
• Este link é válido por 1 hora
• Após redefinir, você precisará fazer login novamente  
• Se você não solicitou esta redefinição, ignore este e-mail

🛡️ Dicas de segurança:
• Use uma senha forte com pelo menos 8 caracteres
• Combine letras maiúsculas, minúsculas, números e símbolos
• Não compartilhe sua senha com ninguém
• Use senhas diferentes para cada conta

---
Nuuvik - Transformando visões em soluções digitais

Este e-mail foi enviado para {{ user_name }}. Se você não solicitou a redefinição 
de senha, pode ignorar esta mensagem com segurança.
        """)
    
    def render(self, user_name: str, reset_url: str, reset_token: str) -> str:
        """Renderiza o template HTML"""
        return self.html_template.render(
            user_name=user_name,
            reset_url=reset_url,
            reset_token=reset_token
        )
    
    def render_text(self, user_name: str, reset_url: str, reset_token: str) -> str:
        """Renderiza o template em texto simples"""
        return self.text_template.render(
            user_name=user_name,
            reset_url=reset_url,
            reset_token=reset_token
        )
