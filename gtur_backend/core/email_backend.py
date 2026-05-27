import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend


class BrevoEmailBackend(BaseEmailBackend):

    def open(self):
        pass

    def close(self):
        pass

    def send_messages(self, email_messages):

        configuration = sib_api_v3_sdk.Configuration()

        # CONFIGURA A API KEY
        configuration.api_key['api-key'] = settings.BREVO_API_KEY

        api_client = sib_api_v3_sdk.ApiClient(configuration)

        api_instance = sib_api_v3_sdk.TransactionalEmailsApi(api_client)

        sent_count = 0

        print("BREVO_API_KEY:", settings.BREVO_API_KEY)

        for message in email_messages:

            to_list = [{"email": addr} for addr in message.to]

            html_content = None
            text_content = None

            if hasattr(message, "alternatives"):
                for content, mimetype in message.alternatives:
                    if mimetype == "text/html":
                        html_content = content
                        break

            if not html_content:
                text_content = message.body

            email = sib_api_v3_sdk.SendSmtpEmail(
                to=to_list,
                sender={
                    "email": settings.BREVO_SENDER_EMAIL,
                    "name": settings.BREVO_SENDER_NAME,
                },
                subject=message.subject,
                html_content=html_content,
                text_content=text_content,
            )

            try:

                print("[Brevo] Enviando para:", message.to)

                response = api_instance.send_transac_email(email)

                print("[Brevo] Sucesso:", response)

                sent_count += 1

            except ApiException as e:

                print("[Brevo] ERRO:", e)

                raise

        return sent_count