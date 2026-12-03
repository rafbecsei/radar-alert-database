
import csv
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

CSV_FILE = (
    ROOT_DIR / "data" / "source" / "Base_Locais_Fiscalizados.csv"
)


def main():

    print("===================================")
    print(" RADAR ALERT - INSPECAO CET")
    print("===================================")

    # Tenta identificar a codificacao
    conteudo = None
    codificacao = None

    for encoding in ["utf-8-sig", "cp1252", "latin-1"]:
        try:
            conteudo = CSV_FILE.read_text(encoding=encoding)
            codificacao = encoding
            break
        except UnicodeDecodeError:
            continue

    if conteudo is None:
        print("ERRO: Nao foi possivel ler o arquivo.")
        return

    # Identifica o delimitador
    try:
        delimitador = csv.Sniffer().sniff(
            conteudo[:10000],
            delimiters=";,|\t"
        ).delimiter
    except csv.Error:
        delimitador = ";"

    leitor = csv.DictReader(
        conteudo.splitlines(),
        delimiter=delimitador
    )

    linhas = list(leitor)

    print(f"\nCodificacao: {codificacao}")
    print(f"Delimitador: {repr(delimitador)}")
    print(f"Total de registros: {len(linhas)}")

    print("\nCOLUNAS ENCONTRADAS:")

    for coluna in leitor.fieldnames or []:
        print(f"- {coluna}")

    print("\nPRIMEIRO REGISTRO:")

    if linhas:
        for coluna, valor in linhas[0].items():
            print(f"{coluna}: {valor}")

    print("\n===================================")


if __name__ == "__main__":
    main()
