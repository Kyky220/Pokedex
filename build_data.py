import json
import re
from datetime import datetime
from pathlib import Path

PLAYERS_DIR = Path(r"D:\Streaming\Pokedex MixItUp\Pokedex\Viewers")
PSEUDOS_FILE = Path(r"D:\Streaming\Pokedex MixItUp\Pokedex\pseudos.csv")
OUT_JSON = Path(r"D:\Streaming\Pokedex MixItUp\Pokedex\data.json")

SHINY_RE = re.compile(r"\bshiny\b", re.IGNORECASE)


def load_pseudos() -> dict[str, str]:
    if not PSEUDOS_FILE.exists():
        return {}
    pseudos: dict[str, str] = {}
    for raw in PSEUDOS_FILE.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        line = raw.strip()
        if not line or ";" not in line:
            continue
        player_id, pseudo = line.split(";", 1)
        pseudos[player_id.strip()] = pseudo.strip()
    return pseudos


def parse_player_file(path: Path) -> list[dict]:
    captures = []
    lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()

    for poke_id, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line or line.isdigit():
            continue

        is_shiny = bool(SHINY_RE.search(line))
        name = SHINY_RE.sub("", line).strip()
        captures.append({"id": poke_id, "name": name, "shiny": is_shiny})

    return captures


def main() -> None:
    pseudos = load_pseudos()
    dresseurs = {}

    for txt_file in sorted(PLAYERS_DIR.glob("*.txt")):
        player_id = txt_file.stem
        captures = parse_player_file(txt_file)
        dresseurs[player_id] = {
            "pseudo": pseudos.get(player_id, f"Dresseur_{player_id[:8]}"),
            "captures": captures,
        }

    payload = {
        "derniere_maj": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "dresseurs": dresseurs,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"OK : {len(dresseurs)} dresseurs exportés vers {OUT_JSON}")


if __name__ == "__main__":
    main()