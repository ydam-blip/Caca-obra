#!/usr/bin/env python3
"""Monta a pasta _site/ que vai para o GitHub Pages.

Se existir a senha APP_SENHA (segredo do GitHub), a lista de obras vai TRANCADA:
dados/obras.cifrado.json (AES-256-GCM, chave tirada da senha com PBKDF2-SHA256).
O app pede a senha uma vez e guarda a chave no próprio celular.
Os arquivos com as obras abertas (obras*.json, geocache.json) e o robô (coletor/) não vão para o site.
Sem a senha, publica como antes (obras.json aberto).
"""
import base64, json, os, shutil

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(B, "_site")
ITER = 600_000
ARQUIVOS = ["index.html", "sw.js", "manifest.webmanifest", "icone.svg", "icone-192.png", "icone-512.png",
            "dados/municipios.json", "dados/relatorio.json"]


def cifrar(dados: bytes, senha: str, sal: bytes) -> dict:
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    chave = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=sal, iterations=ITER).derive(senha.encode("utf-8"))
    iv = os.urandom(12)
    ct = AESGCM(chave).encrypt(iv, dados, None)       # texto cifrado + etiqueta, igual ao WebCrypto
    e = lambda b: base64.b64encode(b).decode()
    return {"v": 1, "iter": ITER, "sal": e(sal), "iv": e(iv), "dados": e(ct)}


def main():
    shutil.rmtree(SITE, ignore_errors=True)
    for a in ARQUIVOS:
        orig = os.path.join(B, a)
        if os.path.exists(orig):
            os.makedirs(os.path.dirname(os.path.join(SITE, a)), exist_ok=True)
            shutil.copy2(orig, os.path.join(SITE, a))
    senha = os.environ.get("APP_SENHA", "")
    obras = open(os.path.join(B, "dados/obras.json"), "rb").read()
    if senha:
        sal = bytes.fromhex(open(os.path.join(B, "coletor/sal.txt")).read().strip())
        with open(os.path.join(SITE, "dados/obras.cifrado.json"), "w") as f:
            json.dump(cifrar(obras, senha, sal), f)
        print("site montado com a lista TRANCADA por senha")
    else:
        shutil.copy2(os.path.join(B, "dados/obras.json"), os.path.join(SITE, "dados/obras.json"))
        print("AVISO: sem APP_SENHA – lista publicada aberta")


if __name__ == "__main__":
    main()
