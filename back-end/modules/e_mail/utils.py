"""
Utilitários para o módulo de e-mail
"""

import secrets
import string
from datetime import datetime, timedelta
from typing import Optional
import hashlib


def generate_reset_token(length: int = 32) -> str:
    """
    Gera um token seguro para redefinição de senha
    
    Args:
        length: Comprimento do token
        
    Returns:
        str: Token gerado
    """
    alphabet = string.ascii_letters + string.digits
    token = ''.join(secrets.choice(alphabet) for _ in range(length))
    return token


def generate_reset_url(base_url: str, token: str, user_id: Optional[str] = None) -> str:
    """
    Gera URL completa para redefinição de senha
    
    Args:
        base_url: URL base da aplicação
        token: Token de redefinição
        user_id: ID do usuário (opcional)
        
    Returns:
        str: URL completa
    """
    url = f"{base_url}/auth/reset-password?token={token}"
    if user_id:
        url += f"&user_id={user_id}"
    return url


def is_token_expired(created_at: datetime, expiration_hours: int = 1) -> bool:
    """
    Verifica se um token expirou
    
    Args:
        created_at: Data de criação do token
        expiration_hours: Horas de expiração
        
    Returns:
        bool: True se expirado
    """
    expiration_time = created_at + timedelta(hours=expiration_hours)
    return datetime.utcnow() > expiration_time


def hash_token(token: str) -> str:
    """
    Cria hash do token para armazenamento seguro
    
    Args:
        token: Token original
        
    Returns:
        str: Hash do token
    """
    return hashlib.sha256(token.encode()).hexdigest()


def validate_email_format(email: str) -> bool:
    """
    Valida formato básico de e-mail
    
    Args:
        email: E-mail a ser validado
        
    Returns:
        bool: True se válido
    """
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def sanitize_email_content(content: str) -> str:
    """
    Sanitiza conteúdo de e-mail removendo caracteres perigosos
    
    Args:
        content: Conteúdo a ser sanitizado
        
    Returns:
        str: Conteúdo sanitizado
    """
    # Remove scripts e tags perigosas
    import re
    
    # Remove scripts
    content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.IGNORECASE | re.DOTALL)
    
    # Remove javascript: links
    content = re.sub(r'javascript:', '', content, flags=re.IGNORECASE)
    
    # Remove on* attributes
    content = re.sub(r'\s+on\w+\s*=\s*["\'][^"\']*["\']', '', content, flags=re.IGNORECASE)
    
    return content


def format_email_list(emails: list) -> str:
    """
    Formata lista de e-mails para exibição
    
    Args:
        emails: Lista de e-mails
        
    Returns:
        str: Lista formatada
    """
    if not emails:
        return ""
    
    if len(emails) == 1:
        return emails[0]
    
    if len(emails) == 2:
        return f"{emails[0]} e {emails[1]}"
    
    return f"{', '.join(emails[:-1])} e {emails[-1]}"


def get_email_domain(email: str) -> str:
    """
    Extrai o domínio de um e-mail
    
    Args:
        email: E-mail
        
    Returns:
        str: Domínio do e-mail
    """
    if '@' not in email:
        return ""
    
    return email.split('@')[1].lower()


def is_disposable_email(email: str) -> bool:
    """
    Verifica se é um e-mail descartável (básico)
    
    Args:
        email: E-mail a ser verificado
        
    Returns:
        bool: True se for descartável
    """
    disposable_domains = {
        '10minutemail.com', 'tempmail.org', 'guerrillamail.com',
        'mailinator.com', 'yopmail.com', 'temp-mail.org'
    }
    
    domain = get_email_domain(email)
    return domain in disposable_domains
