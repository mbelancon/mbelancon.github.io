#!/usr/bin/env python3
"""Envia uma pasta (ex.: _site) por FTP/FTPS ao servidor da UTFPR, rodando no PC dentro da rede do campus.

Uso:  python scripts/enviar_ftp.py _site [--dir public_html] [--host ftp.pb.utfpr.edu.br]
                                         [--user mbelancon] [--plain]
A senha é pedida no terminal (getpass); nunca fica em arquivo. Tenta FTPS e cai para FTP simples
se o servidor não aceitar (ou use --plain). Envia os arquivos e cria as pastas; não apaga nada no servidor.
"""
import argparse, ftplib, getpass, os, sys

def conectar(host, user, senha, plain):
    if not plain:
        try:
            f = ftplib.FTP_TLS(host, timeout=30); f.login(user, senha); f.prot_p()
            print("Conectado com FTPS"); return f
        except Exception as e:
            print("FTPS indisponível (%s); tentando FTP simples" % e)
    f = ftplib.FTP(host, timeout=30); f.login(user, senha)
    print("Conectado com FTP simples"); return f

def garantir(f, caminho):
    for parte in [p for p in caminho.split("/") if p]:
        try: f.cwd(parte)
        except ftplib.error_perm:
            f.mkd(parte); f.cwd(parte)

def main():
    a = argparse.ArgumentParser()
    a.add_argument("pasta"); a.add_argument("--dir", default="")
    a.add_argument("--host", default="ftp.pb.utfpr.edu.br"); a.add_argument("--user", default="mbelancon")
    a.add_argument("--plain", action="store_true")
    a = a.parse_args()
    if not os.path.isfile(os.path.join(a.pasta, "index.html")):
        sys.exit("Sem index.html em " + a.pasta)
    f = conectar(a.host, a.user, getpass.getpass("Senha FTP: "), a.plain)
    print("Pasta inicial no servidor:", f.pwd()); print(f.nlst()[:20])
    base = f.pwd()
    n = 0
    for raiz, _, arquivos in os.walk(a.pasta):
        rel = os.path.relpath(raiz, a.pasta).replace("\\", "/")
        f.cwd(base); garantir(f, a.dir); garantir(f, "" if rel == "." else rel)
        for nome in arquivos:
            with open(os.path.join(raiz, nome), "rb") as fh: f.storbinary("STOR " + nome, fh)
            n += 1
    f.quit(); print("Enviados %d arquivos." % n)

if __name__ == "__main__":
    main()
