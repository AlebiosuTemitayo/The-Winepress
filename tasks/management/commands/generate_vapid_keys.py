"""
Generate a VAPID key pair for Web Push notifications.

Usage:
    python manage.py generate_vapid_keys

Outputs the keys and instructions for setting them as environment variables.
"""
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Generate a VAPID key pair for Web Push notifications'

    def handle(self, *args, **options):
        try:
            from py_vapid import Vapid
        except ImportError:
            self.stderr.write(self.style.ERROR(
                'py-vapid is not installed. Run: pip install pywebpush'
            ))
            return

        vapid = Vapid()
        vapid.generate_keys()

        private_key = vapid.private_pem().decode()
        public_key = vapid.public_pem().decode()

        # Also extract the raw public key bytes for the client-side subscription
        import base64
        from cryptography.hazmat.primitives.serialization import (
            Encoding, PublicFormat
        )
        pub_key_der = vapid.public_key.public_bytes(
            Encoding.DER, PublicFormat.SubjectPublicKeyInfo
        )
        # Web Push uses the uncompressed EC point (x, y coordinates)
        raw_pub = pub_key_der[-65:]  # last 65 bytes are the uncompressed point
        urlsafe_pub = base64.urlsafe_b64encode(raw_pub).rstrip(b'=').decode()

        self.stdout.write(self.style.SUCCESS('\n═══ VAPID Keys Generated ═══\n'))
        self.stdout.write(f'\nPrivate Key (set as VAPID_PRIVATE_KEY env var):\n{private_key}\n')
        self.stdout.write(f'\nPublic Key (set as VAPID_PUBLIC_KEY env var):\n{public_key}\n')
        self.stdout.write(f'\nPublic Key for JavaScript (copy into template):\n{urlsafe_pub}\n')
        self.stdout.write(self.style.SUCCESS(
            '\n─── Setup Instructions ───\n'
            '1. Add these env vars to your Render dashboard:\n'
            '   VAPID_PRIVATE_KEY=<the private key above>\n'
            '   VAPID_PUBLIC_KEY=<the public key above>\n'
            '   VAPID_CLAIM_EMAIL=admin@thewinepress.local\n\n'
            '2. The public key above is also needed in the frontend JS\n'
            '   (it\'s auto-injected via the push_vapid_key context processor).\n'
        ))
