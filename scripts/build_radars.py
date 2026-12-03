
import csv
import json
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT_DIR = Path(__file__).resolve().parent.parent

CSV_FILE = (
    ROOT_DIR / "data" / "source" / "Base_Locais_Fiscalizados.csv"
)

OUTPUT_FILE = (
    ROOT_DIR / "data" / "BR" / "SP" / "radars.json"
)

SOURCE_URL = (
    "https://raw.githubusercontent.com/"
    "cetsp-dados/dados-fiscalizacao-eletronica/"
    "refs/heads/main/Base_Locais_Fiscalizados.csv"
)


def converter_data(valor):
    valor = (valor or "").strip()

    if not valor:
        return None

    return date.fromisoformat(valor)


def classificar_radar(enquadramento):
    codigos = {
        codigo.strip().upper()
        for codigo in (enquadramento or "").split(";")
        if codigo.strip()
    }

    categorias = []

    if "V" in codigos:
        categorias.append("speed")

    if "A" in codigos:
        categorias.append("red_light")

    return categorias


def converter_inteiro(valor):
    valor = (valor or "").strip()

    if not valor:
        return None

    try:
        return int(valor)
    except ValueError:
        return None


def main():

    print("===================================")
    print(" RADAR ALERT - GERACAO DA BASE")
    print("===================================")

    if not CSV_FILE.exists():
        raise FileNotFoundError(
            f"CSV nao encontrado: {CSV_FILE}"
        )

    # Usa a data local de Sao Paulo
    hoje = datetime.now(
        ZoneInfo("America/Sao_Paulo")
    ).date()

    radars = []

    total = 0
    descartados = 0

    with open(
        CSV_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as arquivo:

        leitor = csv.DictReader(arquivo)

        for linha in leitor:

            total += 1

            ativacao = converter_data(linha["ATIVAÇÃO"])
            desativacao = converter_data(linha["DESATIVAÇÃO"])

            # Ignora registros sem data de ativacao
            if ativacao is None:
                descartados += 1
                continue

            # Mantem somente locais ativos na data de referencia
            if ativacao > hoje:
                descartados += 1
                continue

            if desativacao is not None and desativacao <= hoje:
                descartados += 1
                continue

            enquadramento = (
                linha.get("ENQUADRAMENTO") or ""
            ).strip()

            categorias = classificar_radar(enquadramento)

            radar = {
                "id": str(linha["CÓDIGO LOCAL"]).strip(),
                "activated_at": ativacao.isoformat(),
                "deactivated_at": (
                    desativacao.isoformat()
                    if desativacao else None
                ),
                "serial_number": (
                    linha.get("NÚMERO DE SÉRIE") or ""
                ).strip(),
                "description": (
                    linha.get("DESCRIÇÃO DO LOCAL") or ""
                ).strip(),
                "latitude": float(linha["LATITUDE"]),
                "longitude": float(linha["LONGITUDE"]),
                "lanes": converter_inteiro(linha.get("FAIXAS")),
                "type": (linha.get("TIPO") or "").strip(),
                "metrological": (
                    linha.get("METROLÓGICO") or ""
                ).strip(),
                "speed_limit_text": (
                    linha.get("VELOCIDADE") or ""
                ).strip(),
                "blue_lane_enforcement": (
                    linha.get("FISCALIZA FAIXA AZUL") or ""
                ).strip(),
                "capture": (
                    linha.get("CAPTURA") or ""
                ).strip(),
                "reducer": (
                    linha.get("REDUTOR") or ""
                ).strip(),
                "infractions": enquadramento,
                "categories": categorias
            }

            radars.append(radar)

    data = {
        "schema_version": 1,
        "country": "BR",
        "region": "SP",
        "city": "Sao Paulo",
        "source": {
            "name": "CET-SP",
            "dataset": "Base de Locais Fiscalizados",
            "snapshot_date": hoje.isoformat(),
            "url": SOURCE_URL,
            "note": (
                "Registros ativos na data de referencia. "
                "Categorias selecionadas: velocidade (V) "
                "e fiscalizacao de semaforo (A)."
            )
        },
        "radars_count": len(radars),
        "radars": radars
    }

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as arquivo:

        json.dump(
            data,
            arquivo,
            ensure_ascii=False,
            indent=2
        )

        arquivo.write("\n")

    # Estatisticas
    speed = sum(
        "speed" in radar["categories"]
        for radar in radars
    )

    red_light = sum(
        "red_light" in radar["categories"]
        for radar in radars
    )

    both = sum(
        len(radar["categories"]) == 2
        for radar in radars
    )

    ignored = sum(
        not radar["categories"]
        for radar in radars
    )

    print(f"\nData de referencia: {hoje}")
    print(f"Registros no CSV: {total}")
    print(f"Registros descartados: {descartados}")
    print(f"Registros ativos: {len(radars)}")

    print("\nCLASSIFICACAO:")
    print(f"Velocidade: {speed}")
    print(f"Semaforo: {red_light}")
    print(f"Ambas as categorias: {both}")
    print(f"Sem categorias selecionadas: {ignored}")

    print(f"\nArquivo gerado: {OUTPUT_FILE}")
    print("\nGERACAO CONCLUIDA!")


if __name__ == "__main__":
    main()
