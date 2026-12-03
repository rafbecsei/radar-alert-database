
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

RADARS_FILE = (
    ROOT_DIR / "data" / "BR" / "SP" / "radars.json"
)

OUTPUT_FILE = RADARS_FILE


def classificar_radar(infractions):
    """
    Classifica o local conforme os códigos
    oficiais de enquadramento da CET-SP.
    """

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
    print(" RADAR ALERT - CLASSIFICACAO")
    print("===================================")

    with open(RADARS_FILE, "r", encoding="utf-8") as arquivo:
        data = json.load(arquivo)

    contagem = {
        "speed": 0,
        "red_light": 0,
        "both": 0,
        "ignored": 0
    }

    for radar in data["radars"]:

        categorias = classificar_radar(
            radar.get("infractions")
        )

        radar["categories"] = categorias

        if "speed" in categorias:
            contagem["speed"] += 1

        if "red_light" in categorias:
            contagem["red_light"] += 1

        if len(categorias) == 2:
            contagem["both"] += 1

        if not categorias:
            contagem["ignored"] += 1

    with open(OUTPUT_FILE, "w", encoding="utf-8") as arquivo:
        json.dump(
            data,
            arquivo,
            ensure_ascii=False,
            indent=2
        )
        arquivo.write("\n")

    print("\nCLASSIFICACAO CONCLUIDA!")
    print(f"Radares de velocidade: {contagem['speed']}")
    print(f"Fiscalizacao de semaforo: {contagem['red_light']}")
    print(f"Ambas as categorias: {contagem['both']}")
    print(f"Sem categorias selecionadas: {contagem['ignored']}")

    print("\nArquivo radars.json atualizado.")


if __name__ == "__main__":
    main()
