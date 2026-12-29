"""Parts lists of the keyboards, and what to buy for the ones to be built. Needs only Python, no packages.

    python bom/bom.py docs                    writes docs/parts.md from the lists
    python bom/bom.py need E480 T420=2        parts for one E480 and two T420s, less what is in stock
    python bom/bom.py need E480=5 --boards    adapter boards that aren't in stock as their components (Mouser, DigiKey numbers)
    python bom/bom.py orders                  open orders, and parts for all of them
    python bom/bom.py init                    makes the private folder with empty stock, orders and clients lists
`need` and `orders` take --csv FILE: the list into a file too.

In git:      parts.csv (every part once), <keyboard>.csv (part, how many), the adapter board's BOMs from KiCad.
Private:     stock.csv, orders.csv, clients.csv in ../ReThink_private, beside the repository, never in it. Another
             place: set RETHINK_PRIVATE. Without that folder everything counts as not in stock.
The lists open in Excel or LibreOffice; saved with ; instead of , they work too.
"""

import argparse
import csv
import os
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DOCS = REPO / "docs" / "parts.md"
PRIVATE_FILES = {
    "stock.csv": ("part", "have", "price", "supplier", "link", "note"),
    "orders.csv": ("order", "date", "client", "keyboard", "qty", "status", "price", "note"),
    "clients.csv": ("client", "name", "email", "address", "note"),
}
OPEN, CLOSED = ("open", "paid"), ("built", "sent", "cancelled")  # an order's status: OPEN ones still need their parts


def read(file: Path) -> list[dict[str, str]]:
    text = file.read_text(encoding="utf-8-sig")
    head = text.split("\n", 1)[0]
    rows = csv.DictReader(text.splitlines(), delimiter=";" if head.count(";") > head.count(",") else ",")
    return [{k: (v or "").strip() for k, v in row.items() if k} for row in rows]


def number(text: str, where: str) -> float:
    try:
        return float(text.replace(",", "."))
    except ValueError:
        raise SystemExit(f"{where}: {text!r} is not a number") from None


def parts() -> dict[str, dict[str, str]]:
    return {row["part"]: row for row in read(HERE / "parts.csv")}


def keyboards() -> dict[str, dict[str, float]]:
    """Keyboard -> part -> how many."""
    known, found = parts(), {}
    for file in sorted(HERE.glob("*.csv")):
        if file.name != "parts.csv":
            found[file.stem] = {row["part"]: number(row["qty"], file.name) for row in read(file)}
            if unknown := sorted(set(found[file.stem]) - set(known)):
                raise SystemExit(f"{file.name}: not in parts.csv: {', '.join(unknown)}")
    return found


def private() -> Path:
    folder = Path(os.environ.get("RETHINK_PRIVATE") or REPO.parent / "ReThink_private").resolve()
    if folder == REPO or REPO in folder.parents:
        raise SystemExit(f"{folder} is inside the repository: clients' data doesn't belong there")
    return folder


def stock() -> dict[str, float]:
    file, have = private() / "stock.csv", defaultdict(float)
    for row in read(file) if file.exists() else ():
        have[row["part"]] += number(row["have"] or "0", "stock.csv")
    return have


def components(board: dict[str, str]) -> list[dict[str, str]]:
    """The components on an adapter board: its KiCad BOM without what isn't fitted."""
    return [row for row in read(REPO / board["bom"]) if not row["DNP"] and not row["Exclude from BOM"]]


def need(wanted: dict[str, float], boards: bool = False) -> list[dict]:
    """What the wanted keyboards take: a row for each part (part, name, unit, need, have, buy, order numbers)."""
    lists, known, have = keyboards(), parts(), stock()
    if unknown := sorted(set(wanted) - set(lists)):
        raise SystemExit(f"no list for {', '.join(unknown)}; there are: {', '.join(lists)}")
    total = defaultdict(float)
    for keyboard, n in wanted.items():
        for part, qty in lists[keyboard].items():
            total[part] += n * qty
    rows, smd = [], {}
    for part, n in total.items():
        buy = max(n - have[part], 0)
        rows.append({"part": part, "name": known[part]["name"], "unit": known[part]["unit"], "need": n, "have": have[part], "buy": buy})
        if boards and buy and known[part]["bom"]:
            rows[-1]["name"] += " (to assemble: components below)"
            for c in components(known[part]):
                mpn = c["MPN"]
                row = smd.setdefault(mpn, {"part": mpn, "name": c["Value"], "unit": "pcs", "need": 0, "have": have[mpn],
                                           "mouser": c["Mouser_PN"], "digikey": c["DigiKey_PN"]})  # fmt: skip
                row["need"] += buy * number(c["Qty"], known[part]["bom"])
    for row in smd.values():
        row["buy"] = max(row["need"] - row["have"], 0)
    return rows + list(smd.values())


def show(rows: list[dict], file: str | None) -> None:
    wide = max(len(r["part"]) for r in rows)
    print(f"{'part':{wide}} {'need':>7} {'have':>7} {'buy':>7}  name")
    for r in rows:
        print(f"{r['part']:{wide}} {r['need']:7g} {r['have']:7g} {r['buy']:7g}  {r['name']}" + (f" [{r['unit']}]" if r["unit"] != "pcs" else ""))
    if not (private() / "stock.csv").exists():
        print("(no stock.csv: nothing counted as in stock; `init` makes one)")
    if file:
        with open(file, "w", newline="", encoding="utf-8-sig") as f:
            out = csv.DictWriter(f, ("part", "name", "unit", "need", "have", "buy", "mouser", "digikey"), restval="")
            out.writeheader()
            out.writerows(rows)
        print(f"written: {file}")


def orders() -> dict[str, float]:
    """The open orders, listed; keyboard -> how many they need."""
    file, wanted = private() / "orders.csv", defaultdict(float)
    if not file.exists():
        raise SystemExit(f"no {file}: `init` makes one")
    for row in read(file):
        if row["status"] not in OPEN + CLOSED:
            raise SystemExit(f"orders.csv, order {row['order']}: status {row['status']!r}, not one of {', '.join(OPEN + CLOSED)}")
        if row["status"] in OPEN:
            wanted[row["keyboard"]] += number(row["qty"], f"orders.csv, order {row['order']}")
            print(f"  {row['order']:8} {row['date']:10} {row['qty']} x {row['keyboard']:8} {row['status']:6} {row['client']}")
    return wanted


def init() -> None:
    folder = private()
    folder.mkdir(parents=True, exist_ok=True)
    for name, columns in PRIVATE_FILES.items():
        file = folder / name
        if file.exists():
            print(f"{file}: there already, left as it is")
            continue
        with open(file, "w", newline="", encoding="utf-8-sig") as f:
            out = csv.writer(f)
            out.writerow(columns)
            if name == "stock.csv":
                out.writerows([part, 0, *[""] * (len(columns) - 2)] for part in parts())
        print(f"{file}: made")


def markdown() -> str:
    """docs/parts.md: a table with a column for each keyboard, the adapter board's variants."""
    lists, known = keyboards(), parts()
    lines = ["# Parts", "", "<!-- Made by `python bom/bom.py docs` from the lists in bom/: change those, not this file. -->", ""]
    lines += ["What to buy or make for one keyboard. How it goes together: [Assembly](assembly.md).", ""]
    lines += [f"| Part | {' | '.join(lists)} | Notes |", f"| --- |{' :---: |' * len(lists)} --- |"]
    for part, row in known.items():
        counts = [bom.get(part, 0) for bom in lists.values()]
        if any(counts):
            name = f"[{row['name']}]({row['link']})" if row["link"] else row["name"]
            unit = "" if row["unit"] in ("pcs", "set") else f" {row['unit']}"
            lines.append(f"| {name} | {' | '.join(f'{n:g}{unit}' if n else '' for n in counts)} | {row['note']} |")
    lines += ["", "You also need: PETG, a little translucent filament for the LED windows, a small Phillips screwdriver."]
    if any("insert_M2x4" in bom for bom in lists.values()):
        lines[-1] += " For the E480 also a soldering iron, for the inserts."
    lines += ["", "## Adapter board", "", "Gerbers, BOMs and placement for each variant are in the `adapter` zip of the [releases](https://github.com/Ziemniaczenka/ReThink_keyboard/releases).", ""]
    lines += ["| Variant | Components | BOM |", "| --- | :---: | --- |"]
    for row in known.values():
        if row["bom"]:
            fitted = sum(number(c["Qty"], row["bom"]) for c in components(row))
            lines.append(f"| {row['name'].removeprefix('ReThink adapter board, ').removesuffix(' variant')} | {fitted:g} | [{Path(row['bom']).name}](../{row['bom']}) |")
    lines += ["", "## For several keyboards", "", "`python bom/bom.py need E480 T420=2` adds the parts up, with `--boards` down to the adapter board's components. See [bom.py](../bom/bom.py)."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> None:
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("do", choices=("docs", "need", "orders", "init"))
    ask.add_argument("keyboards", nargs="*", help="E480 or E480=3")
    ask.add_argument("--boards", action="store_true", help="adapter boards as their components")
    ask.add_argument("--csv", metavar="FILE", help="the list into a file too")
    args = ask.parse_args(argv)
    if args.do == "docs":
        DOCS.write_text(markdown(), encoding="utf-8")
        print(f"written: {DOCS}")
    elif args.do == "init":
        init()
    else:
        wanted = defaultdict(float)
        for item in args.keyboards:
            keyboard, _, n = item.partition("=")
            wanted[keyboard] += number(n or "1", item)
        if args.do == "orders":
            print("open orders:")
            wanted = orders()
        if not wanted:
            raise SystemExit("nothing to build")
        show(need(wanted, args.boards), args.csv)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
