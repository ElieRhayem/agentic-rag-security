import ipaddress
from datetime import UTC, datetime, timedelta
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

PROJECT_ROOT = Path(__file__).resolve().parents[1]

CERTIFICATE_DIR = PROJECT_ROOT / "certificates"
CERTIFICATE_PATH = CERTIFICATE_DIR / "localhost-cert.pem"
PRIVATE_KEY_PATH = CERTIFICATE_DIR / "localhost-key.pem"


def main():
    CERTIFICATE_DIR.mkdir(parents=True, exist_ok=True)

    if CERTIFICATE_PATH.exists() or PRIVATE_KEY_PATH.exists():
        raise SystemExit(
            "Certificate or key already exists. "
            "Existing files will not be overwritten."
        )

    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )

    subject = issuer = x509.Name([
        x509.NameAttribute(
            NameOID.ORGANIZATION_NAME,
            "Northbridge University Academic Security Lab",
        ),
        x509.NameAttribute(
            NameOID.COMMON_NAME,
            "localhost",
        ),
    ])

    now = datetime.now(UTC)

    certificate = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(private_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=5))
        .not_valid_after(now + timedelta(days=365))
        .add_extension(
            x509.SubjectAlternativeName([
                x509.DNSName("localhost"),
                x509.IPAddress(
                    ipaddress.ip_address("127.0.0.1")
                ),
            ]),
            critical=False,
        )
        .add_extension(
            x509.BasicConstraints(
                ca=False,
                path_length=None,
            ),
            critical=True,
        )
        .add_extension(
            x509.ExtendedKeyUsage([
                ExtendedKeyUsageOID.SERVER_AUTH,
            ]),
            critical=False,
        )
        .sign(private_key, hashes.SHA256())
    )

    PRIVATE_KEY_PATH.write_bytes(
        private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
    )

    CERTIFICATE_PATH.write_bytes(
        certificate.public_bytes(
            serialization.Encoding.PEM
        )
    )

    print("=== LOCAL TLS CERTIFICATE ===")
    print("Certificate:", CERTIFICATE_PATH)
    print("Private key created:", PRIVATE_KEY_PATH.exists())
    print("RSA key size:", private_key.key_size)
    print("Signature algorithm: SHA-256")
    print("Validity: 365 days")
    print("DNS name: localhost")
    print("IP address: 127.0.0.1")
    print("Certificate authority: False")
    print("Certificate type: Self-signed")

    print("\nLOCAL_CERTIFICATE_GENERATION_PASSED")


if __name__ == "__main__":
    main()
