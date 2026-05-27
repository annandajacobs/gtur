import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException
from django.conf import settings


def send_password_reset_email(to_email: str, to_name: str, reset_link: str) -> bool:
    """Envia e-mail de recuperação de senha via Brevo API."""

    configuration = sib_api_v3_sdk.Configuration()
    configuration.api_key['api-key'] = settings.BREVO_API_KEY

    api_instance = sib_api_v3_sdk.TransactionalEmailsApi(
        sib_api_v3_sdk.ApiClient(configuration)
    )

    email = sib_api_v3_sdk.SendSmtpEmail(
        to=[{"email": to_email, "name": to_name}],
        sender={
            "email": settings.BREVO_SENDER_EMAIL,
            "name":  settings.BREVO_SENDER_NAME,
        },
        subject="Recuperação de senha",
        html_content=f"""
        <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;padding:32px;">
            <h2 style="color:#0081b0;">Recuperação de Senha</h2>
            <p>Olá, <strong>{to_name}</strong>!</p>
            <p>Recebemos uma solicitação para redefinir a senha da sua conta.<br>
               Clique no botão abaixo para criar uma nova senha:</p>

            <a href="{reset_link}"
               style="display:inline-block;background:#09acd3;color:#fff;
                      padding:12px 28px;border-radius:6px;text-decoration:none;
                      font-weight:bold;margin:20px 0;">
                Redefinir Senha
            </a>

            <p style="color:#6b7280;font-size:14px;">
                ⏱ Este link expira em <strong>1 hora</strong>.<br>
                Se você não solicitou a recuperação, ignore este e-mail.
            </p>
            <hr style="border:none;border-top:1px solid #e5e7eb;margin:24px 0;">
            <p style="color:#9ca3af;font-size:12px;">
                Link direto: <a href="{reset_link}" style="color:#09acd3;">{reset_link}</a>
            </p>
        </div>
        """,
    )

    try:
        api_instance.send_transac_email(email)
        return True
    except ApiException as e:
        print(f"[Brevo] Erro ao enviar e-mail para {to_email}: {e}")
        return False