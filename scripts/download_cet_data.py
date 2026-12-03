
import urllib.request
from pathlib import Path

URL_CET = (
    "https://raw.githubusercontent.com/"
    "cetsp-dados/dados-fiscalizacao-eletronica/"
    "refs/heads/main/Base_Locais_Fiscalizados.csv"
)

ROOT_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = ROOT_DIR / "data" / "source"
OUTPUT_FILE = OUTPUT_DIR / "Base_Locais_Fiscalizados.csv"


def main():

    print("===================================")
    print(" RADAR ALERT - DOWNLOAD CET")
    print("===================================")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    request = urllib.request.Request(
        URL_CET,
        headers={"User-Agent": "RadarAlert/1.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            conteudo = response.read()

            if response.status != 200:
                raise Exception(
                    f"Resposta HTTP inesperada: {response.status}"
                )

        if not conteudo:
            raise Exception("O arquivo recebido esta vazio.")

        if conteudo.lstrip().startswith(b"<!DOCTYPE html"):
            raise Exception("O endereco retornou HTML em vez de CSV.")

        OUTPUT_FILE.write_bytes(conteudo)

        print("\nDOWNLOAD CONCLUIDO!")
        print(f"Arquivo: {OUTPUT_FILE}")
        print(f"Tamanho: {len(conteudo):,} bytes")

    except Exception as erro:
        print(f"\nERRO NO DOWNLOAD: {erro}")


if __name__ == "__main__":
    main()
