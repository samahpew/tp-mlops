"""Equivalent de `python -m trustme -d certs` avec la bibliotheque cryptography :
une autorite de certification locale (client.pem) et un certificat serveur
pour localhost, 127.0.0.1 et ::1 (server.pem + server.key)."""
import datetime as dt
import ipaddress
import os

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

os.makedirs("certs", exist_ok=True)
maintenant = dt.datetime.now(dt.timezone.utc)
debut, fin = maintenant - dt.timedelta(days=1), maintenant + dt.timedelta(days=365)

# 1. autorite de certification locale (le client lui fait confiance)
cle_ca = ec.generate_private_key(ec.SECP256R1())
nom_ca = x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME, "tp10 CA locale")])
ca = (x509.CertificateBuilder().subject_name(nom_ca).issuer_name(nom_ca)
      .public_key(cle_ca.public_key()).serial_number(x509.random_serial_number())
      .not_valid_before(debut).not_valid_after(fin)
      .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
      .add_extension(x509.KeyUsage(digital_signature=True, key_cert_sign=True, crl_sign=True,
                                   content_commitment=False, key_encipherment=False,
                                   data_encipherment=False, key_agreement=False,
                                   encipher_only=False, decipher_only=False), critical=True)
      .add_extension(x509.SubjectKeyIdentifier.from_public_key(cle_ca.public_key()), critical=False)
      .sign(cle_ca, hashes.SHA256()))

# 2. certificat du serveur, signe par l'autorite
cle_srv = ec.generate_private_key(ec.SECP256R1())
noms = x509.SubjectAlternativeName([x509.DNSName("localhost"),
                                    x509.IPAddress(ipaddress.ip_address("127.0.0.1")),
                                    x509.IPAddress(ipaddress.ip_address("::1"))])
srv = (x509.CertificateBuilder()
       .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "localhost")]))
       .issuer_name(nom_ca).public_key(cle_srv.public_key())
       .serial_number(x509.random_serial_number())
       .not_valid_before(debut).not_valid_after(fin)
       .add_extension(noms, critical=False)
       .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
       .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
       .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(cle_ca.public_key()),
                      critical=False)
       .sign(cle_ca, hashes.SHA256()))

pem = serialization.Encoding.PEM
open("certs/client.pem", "wb").write(ca.public_bytes(pem))
open("certs/server.pem", "wb").write(srv.public_bytes(pem) + ca.public_bytes(pem))
open("certs/server.key", "wb").write(cle_srv.private_bytes(
    pem, serialization.PrivateFormat.TraditionalOpenSSL, serialization.NoEncryption()))
print("Generated a certificate for 'localhost', '127.0.0.1', '::1'")
print("Configure your server to use the following files:")
print("  cert=certs/server.pem")
print("  key=certs/server.key")
print("Configure your client to use the following files:")
print("  cert=certs/client.pem")
