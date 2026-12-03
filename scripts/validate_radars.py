
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

RADARS_FILE = (
    ROOT_DIR / "data" / "BR" / "SP" / "radars.json"
)


def classificar_radar(infractions):
    codigos = {
        codigo.strip().upper()
        for codigo in (infractions or "").split(";")
        if codigo.strip()
    }

    categorias = []

    if "V" in codigos:
        categorias.append("speed")

    if "A" in codigos:
        categorias.append("red_light")

    return categorias


def main():

    print("===================================")
    print(" RADAR ALERT - VALIDACAO DA BASE")
    print("===================================")

    erros = []

    if not RADARS_FILE.exists():
        print("\nERRO: Arquivo radars.json nao encontrado.")
        return

    try:
        with open(RADARS_FILE, "r", encoding="utf-8") as arquivo:
            data = json.load(arquivo)
    except json.JSONDecodeError as erro:
        print(f"\nERRO: JSON invalido: {erro}")
        return

    if not isinstance(data, dict):
        print("\nERRO: A raiz do JSON deve ser um objeto.")
        return

    # Validacoes gerais
    if data.get("schema_version") != 1:
        erros.append("schema_version deve ser 1.")

    if data.get("country") != "BR":
        erros.append("country deve ser BR.")

    if data.get("region") != "SP":
        erros.append("region deve ser SP.")

    radars = data.get("radars")

    if not isinstance(radars, list):
        erros.append("O campo radars deve ser uma lista.")
        radars = []

    if data.get("radars_count") != len(radars):
        erros.append(
            "radars_count nao corresponde a quantidade de registros."
        )

    if not radars:
        erros.append("A lista de radares esta vazia.")

    # Validacao individual e classificacao
    ids = set()

    contagem = {
        "speed": 0,
        "red_light": 0,
        "both": 0,
        "ignored": 0
    }

    for indice, radar in enumerate(radars):

        if not isinstance(radar, dict):
            erros.append(
                f"Registro {indice}: deve ser um objeto."
            )
            continue

        radar_id = radar.get("id")

        if not isinstance(radar_id, str) or not radar_id.strip():
            erros.append(
                f"Registro {indice}: ID ausente ou invalido."
            )
        elif radar_id in ids:
            erros.append(
                f"Registro {indice}: ID duplicado ({radar_id})."
            )
        else:
            ids.add(radar_id)

        latitude = radar.get("latitude")
        longitude = radar.get("longitude")

        if (
            not isinstance(latitude, (int, float))
            or isinstance(latitude, bool)
            or not -90 <= latitude <= 90
        ):
            erros.append(
                f"Radar {radar_id}: latitude invalida."
            )

        if (
            not isinstance(longitude, (int, float))
            or isinstance(longitude, bool)
            or not -180 <= longitude <= 180
        ):
            erros.append(
                f"Radar {radar_id}: longitude invalida."
            )

        if not isinstance(radar.get("description"), str) or not radar["description"].strip():
            erros.append(
                f"Radar {radar_id}: descricao ausente."
            )

        # Confere a classificacao
        categorias_esperadas = classificar_radar(
            radar.get("infractions")
        )

        categorias_atuais = radar.get("categories")

        if categorias_atuais != categorias_esperadas:
            erros.append(
                f"Radar {radar_id}: categories incorretas. "
                f"Esperado: {categorias_esperadas}; "
                f"Encontrado: {categorias_atuais}."
            )
            continue

        if "speed" in categorias_atuais:
            contagem["speed"] += 1

        if "red_light" in categorias_atuais:
            contagem["red_light"] += 1

        if len(categorias_atuais) == 2:
            contagem["both"] += 1

        if not categorias_atuais:
            contagem["ignored"] += 1

    # Resultado
    print(f"\nPais: {data.get('country')}")
    print(f"Regiao: {data.get('region')}")
    print(f"Radares encontrados: {len(radars)}")

    print("\nCLASSIFICACAO:")
    print(f"Radares de velocidade: {contagem['speed']}")
    print(f"Fiscalizacao de semaforo: {contagem['red_light']}")
    print(f"Ambas as categorias: {contagem['both']}")
    print(f"Sem categorias selecionadas: {contagem['ignored']}")

    print("\n===================================")

    if erros:
        print(f"VALIDACAO REPROVADA! Erros encontrados: {len(erros)}")

        for erro in erros:
            print(f"- {erro}")

    else:
        print("VALIDACAO APROVADA!")
        print("Todos os registros passaram nas verificacoes.")

    print("===================================")


if __name__ == "__main__":
    main()
