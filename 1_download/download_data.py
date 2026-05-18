"""
CFLA Datu Lejupielade — data.gov.lv

Lejupielade CSV datus no data.gov.lv atvertie datu portala
visiem trim periodiem: 2014-2020, 2021-2027, AF (Atveselosanas fonds).

Lietosana:
    python download_data.py           # lejupielade tikai trukstoaos failus
    python download_data.py --force   # parraksta visus failus
    python download_data.py --check   # tikai parbauda, vai faili eksiste
"""

import argparse
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = BASE_DIR / "csv_data"

sys.stdout.reconfigure(encoding="utf-8")


# =============================================================================
#  1. data.gov.lv resursi
# =============================================================================

DATAGOV_RESOURCES = [
    # -- 2021-2027 --
    ("2021_2027", "projekti.csv", "Projektu saraksts",
     "https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/80aca232-54ad-4a9e-b1e3-c06623c1020b/download/es_fondu_projektu_saraksts.csv"),
    ("2021_2027", "partneri.csv", "Sadarbibas partneri",
     "https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/5d9b36b2-6ff4-44b7-8bb3-d99d8043a271/download/es_fondu_projektu_sadarbibas_partneri.csv"),
    ("2021_2027", "vietas.csv", "Istenosanas vietas",
     "https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/27733f45-ef48-41bf-9a9c-cc818ed9f32f/download/es_fondu_projektu_istenosanas_vietas.csv"),
    ("2021_2027", "intervences.csv", "Intervences kategorijas",
     "https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/053c8c8f-461c-481f-99a6-c95b5ad18d57/download/es_fondu_projektu_intervences_kategorijas.csv"),
    ("2021_2027", "raditaji.csv", "Projektu raditaji",
     "https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/70baa2e5-9f40-481e-a035-1fea0fe8fbec/download/es_fondu_projektu_raditaji.csv"),
    ("2021_2027", "hp_raditaji.csv", "HP raditaji",
     "https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/cd916da9-0506-49ca-8f57-9b5fdbf45e3d/download/es_fondu_projektu_hp_raditaji.csv"),
    ("2021_2027", "maksajumi.csv", "Veiktie maksajumi",
     "https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/b4a9c3e9-4202-417f-b825-a2824e9f471b/download/es_fondu_projektu_veiktie_maksajumi.csv"),
    ("2021_2027", "iepirkumi.csv", "Iepirkumu ligumi",
     "https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/ce976d97-e701-42a0-8cb5-b2569c640186/download/es_fondu_projektu_iepirkumu_ligumi.csv"),
    ("2021_2027", "iepirkumu_plans.csv", "Iepirkumu plans",
     "https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/4f492e16-1d9f-43eb-aa83-16d0d9aadf33/download/es_fondu_projektu_iepirkumu_plans.csv"),
    ("2021_2027", "grozijumi.csv", "Ligumu grozijumi",
     "https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/9b1119fa-8127-496f-80a5-c37c05637619/download/es_fondu_projektu_ligumu_grozijumi.csv"),

    # -- 2014-2020 --
    ("2014_2020", "projekti.csv", "Projektu saraksts",
     "https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/9c2d6bf2-41a4-4a58-a5ba-3a4ad6d7e79f/download/es_fondu_projektu_saraksts.csv"),
    ("2014_2020", "partneri.csv", "Sadarbibas partneri",
     "https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/12f8a44f-e1a9-4f7e-8a32-7f472ac28de8/download/es_fondu_projektu_sadarbibas_partneri.csv"),
    ("2014_2020", "vietas.csv", "Istenosanas vietas",
     "https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/35da9d99-7750-4be8-85d9-4aaa920d4583/download/es_fondu_projektu_istenosanas_vietas.csv"),
    ("2014_2020", "intervences.csv", "Intervences kategorijas",
     "https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/86cff961-1ec7-47e5-aad8-b5a9da5b8bf5/download/es_fondu_projektu_intervences_kategorijas.csv"),
    ("2014_2020", "publicitates.csv", "Publicitates pasakumi",
     "https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/00005914-0971-4b11-b99a-4694be2f7177/download/es_fondu_projektu_publicitates_pasakumi.csv"),
    ("2014_2020", "raditaji.csv", "Iznakuma raditaji",
     "https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/4a008b7d-de8b-4d87-890f-9c0189842591/download/es_fondu_projektu_iznakuma_raditaji.csv"),
    ("2014_2020", "darbibas.csv", "Darbibas un rezultati",
     "https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/91757732-95a8-477a-ab76-11bdb0431e29/download/es_fondu_projektu_darbibas_un_rezultati.csv"),
    ("2014_2020", "maksajumi.csv", "Veiktie maksajumi",
     "https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/8ce38e54-41ee-4532-972d-ddb5df190323/download/es_fondu_projektu_veiktie_maksajumi.csv"),
    ("2014_2020", "iepirkumi.csv", "Iepirkumu ligumi",
     "https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/3eb18493-11bf-495c-b609-40fea4a27244/download/es_fondu_projektu_iepirkumu_ligumi.csv"),
    ("2014_2020", "iepirkumu_plans.csv", "Iepirkumu plans",
     "https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/3595e3d1-81a8-4c24-9afe-303ab0d47653/download/es_fondu_projektu_iepirkumu_plans.csv"),
    ("2014_2020", "grozijumi.csv", "Ligumu grozijumi",
     "https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/fd3cf8b1-608b-4b7c-866a-4641710b83df/download/es_fondu_projektu_ligumu_grozijumi.csv"),

    # -- AF (Atveselosanas fonds) --
    ("af", "projekti.csv", "Projektu saraksts",
     "https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/bfcae357-328c-423f-9835-215e7fd3db4e/download/es_fondu_projektu_saraksts.csv"),
    ("af", "partneri.csv", "Sadarbibas partneri",
     "https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/ad29f6bb-4183-4dd3-9b81-eb62c8959c92/download/es_fondu_projektu_sadarbibas_partneri.csv"),
    ("af", "maksajumi.csv", "Veiktie maksajumi",
     "https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/69b685a4-9b44-4664-b1ba-0ffed7addfbd/download/es_fondu_projektu_veiktie_maksajumi.csv"),
    ("af", "iepirkumi.csv", "Iepirkumu ligumi",
     "https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/9fd9a783-325f-46e0-b699-26eea3f85fe4/download/es_fondu_projektu_iepirkumu_ligumi.csv"),
    ("af", "vietas.csv", "Istenosanas vietas",
     "https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/fec77132-7058-4e28-b4fc-0772454b8041/download/es_fondu_projektu_istenosanas_vietas.csv"),
    ("af", "intervences.csv", "Intervences kategorijas",
     "https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/12011b9b-9404-49d0-8e86-79a825968929/download/es_fondu_projektu_intervences_kategorijas.csv"),
    ("af", "raditaji.csv", "Projektu raditaji",
     "https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/bc1797fa-f5d9-4da6-8d51-4ef258b050d3/download/es_fondu_projektu_raditaji.csv"),
    ("af", "hp_raditaji.csv", "HP raditaji",
     "https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/f379284d-55b3-466b-b2a4-1825aa489522/download/es_fondu_projektu_hp_raditaji.csv.csv"),
    ("af", "iepirkumu_plans.csv", "Iepirkumu plans",
     "https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/2e9a37ca-f9da-441e-952d-99602fffc759/download/es_fondu_projektu_iepirkumu_plans.csv"),
    ("af", "grozijumi.csv", "Ligumu grozijumi",
     "https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/47276bfd-21bb-4ba7-85cc-7ab4c278e3ca/download/es_fondu_projektu_ligumu_grozijumi.csv"),
]


# =============================================================================
#  2. Utilitas
# =============================================================================

def file_size_str(size_bytes: int) -> str:
    if size_bytes >= 1_048_576:
        return f"{size_bytes / 1_048_576:.1f} MB"
    if size_bytes >= 1024:
        return f"{size_bytes / 1024:.0f} KB"
    return f"{size_bytes} B"


def download_file(url: str, dest: Path) -> tuple:
    """Lejupielade failu no URL. Atgriez (success, message)."""
    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": "CFLA-Data-Downloader/2.0"}
        )
        with urllib.request.urlopen(req, timeout=120) as response:
            data = response.read()
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            return True, file_size_str(len(data))
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code}: {e.reason}"
    except urllib.error.URLError as e:
        return False, f"URL error: {e.reason}"
    except Exception as e:
        return False, f"Error: {e}"


def download_datagov_resources(resources: list, force: bool = False) -> tuple:
    """Lejupielade CSV failus no data.gov.lv."""
    if not force:
        to_download = [
            r for r in resources if not (CSV_DIR / r[0] / r[1]).exists()
        ]
        if not to_download:
            return len(resources), 0, []
    else:
        to_download = resources

    success = 0
    errors = []
    for i, (period_dir, filename, desc, url) in enumerate(to_download, 1):
        dest = CSV_DIR / period_dir / filename
        label = f"[{i}/{len(to_download)}] {period_dir}/{filename}"
        print(f"    {label} ... ", end="", flush=True)
        ok, msg = download_file(url, dest)
        if ok:
            print(f"OK ({msg})")
            success += 1
        else:
            print(f"KLUDA: {msg}")
            errors.append((period_dir, filename, msg))

    existing = len(resources) - len(to_download)
    return existing + success, len(errors), errors


# =============================================================================
#  3. Failu parbaude
# =============================================================================

def check_all_files() -> tuple:
    """Parbauda vai visi faili eksiste."""
    all_files = []
    for period_dir, filename, desc, _ in DATAGOV_RESOURCES:
        path = CSV_DIR / period_dir / filename
        all_files.append((period_dir, filename, desc, path.exists()))

    existing = sum(1 for _, _, _, e in all_files if e)
    missing = [(d, f, desc) for d, f, desc, e in all_files if not e]
    return existing, missing


# =============================================================================
#  4. Galvena logika
# =============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="CFLA datu lejupielade no data.gov.lv"
    )
    parser.add_argument("--force", action="store_true",
                        help="Parrakstit visus failus")
    parser.add_argument("--check", action="store_true",
                        help="Tikai parbaudit, vai faili eksiste")
    args = parser.parse_args()

    print("=" * 65)
    print("CFLA Datu Lejupielade — data.gov.lv")
    print("  Periodi: 2014-2020, 2021-2027, AF")
    print(f"  Merka direktorija: {CSV_DIR}")
    print("=" * 65)

    if args.check:
        existing, missing = check_all_files()
        print(f"\nPasreizejais stavoklis: {existing} ir, {len(missing)} trukst")
        if not missing:
            print("Visi faili ir lejupieladeti!")
        else:
            print(f"\nTrukst {len(missing)} faili:")
            for d, f, desc in missing:
                print(f"  {d}/{f} — {desc}")
        return 0 if not missing else 1

    # Lejupielade visus resursus
    print(f"\n--- Lejupielade no data.gov.lv ---")
    ok, errs, err_list = download_datagov_resources(DATAGOV_RESOURCES, args.force)
    if errs > 0:
        print(f"\n  KLUDAS: {errs}")
        for d, f, msg in err_list:
            print(f"    {d}/{f}: {msg}")

    # Kopsavilkums
    print("\n" + "=" * 65)
    print("FAILU PARSKATS")
    print("=" * 65)
    total_size = 0
    for period in ["2021_2027", "af", "2014_2020"]:
        period_dir = CSV_DIR / period
        if not period_dir.exists():
            continue
        period_size = 0
        print(f"\n  {period}/")
        for f in sorted(period_dir.glob("*.csv")):
            sz = f.stat().st_size
            period_size += sz
            total_size += sz
            print(f"    {f.name:30s} {file_size_str(sz):>10s}")
        print(f"    {'':30s} {'---':>10s}")
        print(f"    {'Kopa:':30s} {file_size_str(period_size):>10s}")

    print(f"\nKopejais izmers: {file_size_str(total_size)}")
    print("Gatavs! Tagad varat palaist: python 2_build_db/build_db.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
