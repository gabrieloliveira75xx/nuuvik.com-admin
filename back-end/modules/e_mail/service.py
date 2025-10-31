"""
Serviço principal de envio de e-mails
"""

import asyncio
import logging
from typing import List, Optional, Dict, Any
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import aiosmtplib
from pydantic import EmailStr

from .config import email_config

logger = logging.getLogger(__name__)


class EmailService:
    """Serviço para envio de e-mails transacionais"""
    
    def __init__(self):
        self.config = email_config
        self.smtp_host = self.config.smtp_host
        self.smtp_port = self.config.smtp_port
        self.smtp_user = self.config.smtp_user
        self.smtp_password = self.config.smtp_password
        self.mail_from = self.config.mail_from
        
    async def send_email(
        self,
        to: List[EmailStr],
        subject: str,
        html_content: str,
        text_content: Optional[str] = None,
        cc: Optional[List[EmailStr]] = None,
        bcc: Optional[List[EmailStr]] = None,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> bool:
        """
        Envia um e-mail
        
        Args:
            to: Lista de destinatários
            subject: Assunto do e-mail
            html_content: Conteúdo HTML do e-mail
            text_content: Conteúdo em texto simples (opcional)
            cc: Lista de cópia (opcional)
            bcc: Lista de cópia oculta (opcional)
            attachments: Lista de anexos (opcional)
            
        Returns:
            bool: True se o e-mail foi enviado com sucesso
        """
        try:
            # Criar mensagem
            message = MIMEMultipart("alternative")
            message["From"] = self.mail_from
            message["To"] = ", ".join(to)
            message["Subject"] = subject
            
            if cc:
                message["Cc"] = ", ".join(cc)
            
            # Adicionar conteúdo HTML
            html_part = MIMEText(html_content, "html", "utf-8")
            message.attach(html_part)
            
            # Adicionar conteúdo texto se fornecido
            if text_content:
                text_part = MIMEText(text_content, "plain", "utf-8")
                message.attach(text_part)
            
            # Adicionar anexos se fornecidos
            if attachments:
                for attachment in attachments:
                    self._add_attachment(message, attachment)
            
            # Preparar lista de destinatários
            recipients = to.copy()
            if cc:
                recipients.extend(cc)
            if bcc:
                recipients.extend(bcc)
            
            # Enviar e-mail
            await self._send_smtp(message, recipients)
            
            logger.info(f"E-mail enviado com sucesso para: {', '.join(to)}")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao enviar e-mail: {str(e)}")
            return False
    
    async def _send_smtp(self, message: MIMEMultipart, recipients: List[str]) -> None:
        """Envia e-mail via SMTP"""
        try:
            # Configurar TLS adequado por porta
            use_tls = self.smtp_port == 465
            start_tls = self.smtp_port in (587, 25)

            # Conectar ao servidor SMTP
            smtp = aiosmtplib.SMTP(
                hostname=self.smtp_host,
                port=self.smtp_port,
                use_tls=use_tls,
                start_tls=start_tls
            )
            
            await smtp.connect()
            
            # Autenticar se necessário
            if self.smtp_user and self.smtp_password:
                await smtp.login(self.smtp_user, self.smtp_password)
            
            # Enviar e-mail
            await smtp.send_message(message, recipients=recipients)
            await smtp.quit()
            
        except Exception as e:
            logger.error(f"Erro SMTP: {str(e)}")
            raise
    
    def _add_attachment(self, message: MIMEMultipart, attachment: Dict[str, Any]) -> None:
        """Adiciona anexo à mensagem"""
        try:
            filename = attachment.get("filename")
            content = attachment.get("content")
            content_type = attachment.get("content_type", "application/octet-stream")
            
            if not filename or not content:
                logger.warning("Anexo inválido: filename ou content ausente")
                return
            
            part = MIMEBase(*content_type.split("/"))
            part.set_payload(content)
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename= {filename}"
            )
            message.attach(part)
            
        except Exception as e:
            logger.error(f"Erro ao adicionar anexo: {str(e)}")
    
    async def send_password_reset_email(
        self, 
        user_email: EmailStr, 
        user_name: str, 
        reset_token: str,
        reset_url: str
    ) -> bool:
        """
        Envia e-mail de redefinição de senha
        
        Args:
            user_email: E-mail do usuário
            user_name: Nome do usuário
            reset_token: Token de redefinição
            reset_url: URL completa para redefinição
            
        Returns:
            bool: True se enviado com sucesso
        """
        from .templates.reset_password import ResetPasswordEmailTemplate
        
        template = ResetPasswordEmailTemplate()
        html_content = template.render(
            user_name=user_name,
            reset_url=reset_url,
            reset_token=reset_token
        )
        text_content = template.render_text(
            user_name=user_name,
            reset_url=reset_url,
            reset_token=reset_token
        )
        
        return await self.send_email(
            to=[user_email],
            subject="Redefinição de senha - Nuuvik",
            html_content=html_content,
            text_content=text_content
        )
    
    async def send_password_recovery_email(
        self, 
        user_email: EmailStr, 
        user_name: str, 
        password: str
    ) -> bool:
        """
        Envia e-mail de recuperação de senha (com a senha atual)
        
        Args:
            user_email: E-mail do usuário
            user_name: Nome do usuário
            password: Senha atual do usuário
            
        Returns:
            bool: True se enviado com sucesso
        """
        from .templates.password_recovery import PasswordRecoveryTemplate
        
        template = PasswordRecoveryTemplate()
        html_content = template.render(
            user_name=user_name,
            user_email=user_email,
            password=password
        )
        text_content = template.render_text(
            user_name=user_name,
            user_email=user_email,
            password=password
        )
        
        return await self.send_email(
            to=[user_email],
            subject="Recuperação de Senha - Nuuvik",
            html_content=html_content,
            text_content=text_content
        )


# Instância global do serviço
email_service = EmailService()
