"""
CFLA Atvērto Datu ETL — CSV → SQLite
Lejupielādētos CSV failus no csv_data/ pārveido normalizētā SQLite datubāzē.
Atbilstoši CFLA_ATVERTIE_DATI_MODELIS.md 11. sadaļai.
"""

import csv
import os
import sqlite3
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = BASE_DIR / "csv_data"
DB_PATH = BASE_DIR / "cfla.db"

# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────


def clean_col(name: str) -> str:
    """Remove BOM and surrounding quotes from a column name."""
    return name.strip("\ufeff").strip('"').strip()


def read_csv(path: str) -> list[dict]:
    """Read a CSV file with BOM-safe encoding, return list of cleaned dicts."""
    rows = []
    with open(path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cleaned = {}
            for k, v in row.items():
                k = clean_col(k)
                v = v.strip() if v else None
                if v == "":
                    v = None
                cleaned[k] = v
            rows.append(cleaned)
    return rows


def to_numeric(val):
    """Convert string to float, or None."""
    if val is None:
        return None
    val = val.strip().replace(",", ".")
    if val == "":
        return None
    try:
        return float(val)
    except ValueError:
        return None


def to_bool(val):
    """Convert various boolean representations."""
    if val is None:
        return None
    val = val.strip().lower()
    if val in ("jā", "ja", "true", "1", "yes"):
        return 1
    if val in ("nē", "ne", "false", "0", "no"):
        return 0
    return None


def to_int(val):
    if val is None:
        return None
    try:
        return int(float(val))
    except (ValueError, TypeError):
        return None


# ─────────────────────────────────────────────
# Schema
# ─────────────────────────────────────────────

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS projekti (
    projekta_numurs       TEXT PRIMARY KEY,
    periods               TEXT NOT NULL,
    programmas_numurs     TEXT,
    programmas_nosaukums  TEXT,
    pasakuma_numurs       TEXT,
    pasakuma_nosaukums    TEXT,
    atbildiga_iestade     TEXT,
    projekta_nosaukums    TEXT,
    ir_strategisks        INTEGER,
    pvn_ir_attiecinamas   INTEGER,
    ir_ppp                INTEGER,
    atlases_veids         TEXT,
    pecuzraudzibas_periods INTEGER,
    nace_kods             TEXT,
    iesniedzeja_nosaukums TEXT,
    iesniedzeja_reg_nr    TEXT,
    iesniedzeja_adrese    TEXT,
    fs_epasts             TEXT,
    fs_vietne             TEXT,
    iesniedzeja_tips      TEXT,
    ir_vbfi               INTEGER,
    statuss               TEXT,
    liguma_datums         TEXT,
    sakuma_datums         TEXT,
    beigu_datums          TEXT,
    kopsavilkums          TEXT,
    merkis                TEXT,
    merka_grupa           TEXT,
    fonds                 TEXT,
    kopejais_finansejums  REAL,
    kopejais_attiecinamais REAL,
    es_lidzfinansejums    REAL,
    nacionalais_publiskais REAL,
    nacionalais_privatais REAL,
    lidzfinansejuma_likme REAL,
    jni                   TEXT,
    jni_finansejums       REAL,
    datu_atjauninasanas_datums TEXT
);

CREATE INDEX IF NOT EXISTS idx_projekti_periods ON projekti(periods);
CREATE INDEX IF NOT EXISTS idx_projekti_reg_nr ON projekti(iesniedzeja_reg_nr);
CREATE INDEX IF NOT EXISTS idx_projekti_fonds ON projekti(fonds);
CREATE INDEX IF NOT EXISTS idx_projekti_sam ON projekti(programmas_numurs);
CREATE INDEX IF NOT EXISTS idx_projekti_statuss ON projekti(statuss);

CREATE TABLE IF NOT EXISTS sadarbibas_partneri (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    nosaukums             TEXT,
    reg_nr                TEXT,
    adrese                TEXT
);
CREATE INDEX IF NOT EXISTS idx_partneri_projekts ON sadarbibas_partneri(projekta_numurs);
CREATE INDEX IF NOT EXISTS idx_partneri_reg_nr ON sadarbibas_partneri(reg_nr);

CREATE TABLE IF NOT EXISTS istenosanas_vietas (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    adrese                TEXT,
    kadastra_numurs       TEXT,
    regions               TEXT
);
CREATE INDEX IF NOT EXISTS idx_vietas_projekts ON istenosanas_vietas(projekta_numurs);
CREATE INDEX IF NOT EXISTS idx_vietas_regions ON istenosanas_vietas(regions);

CREATE TABLE IF NOT EXISTS intervences_kategorijas (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    kods                  TEXT,
    nosaukums             TEXT,
    procenti              REAL,
    kategorija            TEXT
);
CREATE INDEX IF NOT EXISTS idx_interv_projekts ON intervences_kategorijas(projekta_numurs);

CREATE TABLE IF NOT EXISTS raditaji (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    nosaukums             TEXT,
    raditaja_veids        TEXT,
    planota_vertiba       REAL,
    sasniegta_vertiba     REAL,
    sasniegta_sievietem   REAL,
    sasniegta_viriesiem   REAL,
    mervieniba            TEXT,
    kategorija            TEXT,
    planotais_termins     TEXT
);
CREATE INDEX IF NOT EXISTS idx_raditaji_projekts ON raditaji(projekta_numurs);

CREATE TABLE IF NOT EXISTS hp_raditaji (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    nosaukums             TEXT NOT NULL,
    raditaja_veids        TEXT,
    planota_vertiba       REAL,
    sasniegta_vertiba     REAL,
    sasniegta_sievietem   REAL,
    sasniegta_viriesiem   REAL,
    mervieniba            TEXT,
    vertiba_teksts        TEXT
);
CREATE INDEX IF NOT EXISTS idx_hp_projekts ON hp_raditaji(projekta_numurs);

CREATE TABLE IF NOT EXISTS maksajumi (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    datums                TEXT,
    summa                 REAL
);
CREATE INDEX IF NOT EXISTS idx_maksajumi_projekts ON maksajumi(projekta_numurs);

CREATE TABLE IF NOT EXISTS iepirkumu_ligumi (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    proceduras_veids      TEXT,
    proceduras_nr         TEXT,
    izsludinasanas_datums TEXT,
    lemuma_datums         TEXT,
    summa_bez_pvn         REAL,
    izpilditaja_nosaukums TEXT,
    izpilditaja_reg_nr    TEXT
);
CREATE INDEX IF NOT EXISTS idx_iepirkumi_projekts ON iepirkumu_ligumi(projekta_numurs);
CREATE INDEX IF NOT EXISTS idx_iepirkumi_izpilditajs ON iepirkumu_ligumi(izpilditaja_reg_nr);

CREATE TABLE IF NOT EXISTS iepirkumu_plans (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    liguma_prieksmets     TEXT,
    tiesiskais_regulejums TEXT,
    planota_procedura     TEXT,
    izsludinasanas_termins TEXT
);
CREATE INDEX IF NOT EXISTS idx_iep_plans_projekts ON iepirkumu_plans(projekta_numurs);

CREATE TABLE IF NOT EXISTS ligumu_grozijumi (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    numurs                TEXT,
    speka_stasanas_datums TEXT,
    statuss               TEXT
);
CREATE INDEX IF NOT EXISTS idx_grozijumi_projekts ON ligumu_grozijumi(projekta_numurs);

CREATE TABLE IF NOT EXISTS publicitates_pasakumi (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    apraksts              TEXT,
    istenosanas_periods   TEXT,
    skaits                INTEGER
);
CREATE INDEX IF NOT EXISTS idx_public_projekts ON publicitates_pasakumi(projekta_numurs);

CREATE TABLE IF NOT EXISTS darbibas_un_rezultati (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    planotas_darbibas     TEXT,
    planotie_rezultati    TEXT,
    rezultatu_skaits      REAL,
    rezultatu_mervieniba  TEXT,
    veiktie_pasakumi      TEXT
);
CREATE INDEX IF NOT EXISTS idx_darbibas_projekts ON darbibas_un_rezultati(projekta_numurs);

-- AI bagatinatais saturs — NEKAD netiek dzests pie rebuild
CREATE TABLE IF NOT EXISTS ai_enrichments (
    projekta_numurs TEXT PRIMARY KEY,
    apraksts        TEXT,
    merkis_md       TEXT,
    kopsavilkums_md TEXT,
    merka_grupa_md  TEXT,
    updated_at      TEXT
);
"""


# ─────────────────────────────────────────────
# ETL: Projekti
# ─────────────────────────────────────────────


def load_projekti(cur):
    """Load projects from all 3 periods into unified projekti table."""
    total = 0

    # --- 2021-2027 ---
    rows = read_csv(CSV_DIR / "2021_2027" / "projekti.csv")
    for r in rows:
        cur.execute(
            """
            INSERT OR IGNORE INTO projekti VALUES (
                ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
            )
        """,
            (
                r["ProjektaNumurs"],
                "2021-2027",
                r.get("SamNumurs"),
                r.get("SamNosaukums"),
                r.get("PasakumaNumurs"),
                r.get("PasakumaNosaukums"),
                r.get("AtbildigaIestade"),
                r.get("ProjektaNosaukums"),
                to_bool(r.get("ProjektsIrStrategiskiSvarigs")),
                to_bool(r.get("PvnIrAttiecinamasIzmaksas")),
                to_bool(
                    r.get(
                        "ProjektsTiekIstenotsSaskanaArPrivataSektoraPartneribasStrukturu"
                    )
                ),
                r.get("AtlasesVeids"),
                to_int(r.get("PecuzraudzibasPeriodsGados")),
                r.get("ProjektaklasifikacijaNACE"),
                r.get("IesniedzejaNosaukums"),
                r.get("IesniedzejaRegNo"),
                r.get("IesniedzejaJuridiskaAdrese"),
                r.get("FinansejumaSanemejaEpasts"),
                r.get("FinansejumaSanemejaTimeklaVietne"),
                r.get("ProjektaIesniedzejaTips"),
                to_bool(r.get("IrValstsBudzetaFinansetaInstitucija")),
                r.get("ProjektaStatuss"),
                r.get("LigumaNoslegsanasDatums"),
                r.get("ProjektaIeviesanasSakumaDatums"),
                r.get("ProjektaIeviesanasBeiguDatums"),
                r.get("KopsavilkumsKasPublicejamsEiropasSavienibasfondutimeklavietne"),
                r.get("ProjektaMerkis"),
                r.get("ProjektaMerkaGrupa"),
                r.get("Fonds"),
                to_numeric(r.get("ProjektaKopejasIzmaksas")),
                to_numeric(r.get("KopejaisAttiecinamaisFinansejums")),
                to_numeric(r.get("ProjektamPieskirtaisESFonduLidzfinansejums")),
                to_numeric(r.get("NacionalaisPubliskaisFinansejums")),
                to_numeric(r.get("NacionalaisPrivataisFinansejums")),
                to_numeric(r.get("ESLidzfinansejumaLikme")),
                None,  # jni
                None,  # jni_finansejums
                r.get("PedejasDatuAtjauninasanasDatums"),
            ),
        )
    total += len(rows)
    print(f"  2021-2027 projekti: {len(rows)}")

    # --- AF ---
    rows = read_csv(CSV_DIR / "af" / "projekti.csv")
    for r in rows:
        cur.execute(
            """
            INSERT OR IGNORE INTO projekti VALUES (
                ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
            )
        """,
            (
                r["ProjektaNumurs"],
                "AF",
                r.get("InvesticijasReformasNumurs"),
                r.get("InvesticijasReformasNosaukums"),
                r.get("PasakumaNumurs"),
                r.get("PasakumaNosaukums"),
                r.get("NozaresMinistrija"),
                r.get("ProjektaNosaukums"),
                to_bool(r.get("ProjektsIrStrategiskiSvarigs")),
                to_bool(r.get("PvnIrAttiecinamasIzmaksas")),
                to_bool(
                    r.get(
                        "ProjektsTiekIstenotsSaskanaArPrivataSektoraPartneribasStrukturu"
                    )
                ),
                r.get("AtlasesVeids"),
                to_int(r.get("PecuzraudzibasPeriodsGados")),
                r.get("ProjektaklasifikacijaNACE"),
                r.get("IesniedzejaNosaukums"),
                r.get("IesniedzejaRegNo"),
                r.get("IesniedzejaJuridiskaAdrese"),
                r.get("FinansejumaSanemejaEpasts"),
                r.get("FinansejumaSanemejaTimeklaVietne"),
                r.get("ProjektaIesniedzejaTips"),
                to_bool(r.get("IrValstsBudzetaFinansetaInstitucija")),
                r.get("ProjektaStatuss"),
                r.get("LigumaNoslegsanasDatums"),
                r.get("SakumaDatums"),
                r.get("BeiguDatums"),
                None,  # kopsavilkums — AF nav
                r.get("ProjektaMerkis"),
                None,  # merka_grupa — AF nav
                r.get("EsFonds"),
                to_numeric(r.get("KopejaisFinansejums")),
                to_numeric(r.get("KopejaisAttiecinamaisFinansejums")),
                to_numeric(r.get("EsFonduLidzfinansejums")),
                to_numeric(r.get("NacionalaisPubliskaisFinansejums")),
                to_numeric(r.get("NacionalaisPrivataisFinansejums")),
                None,  # lidzfinansejuma_likme — AF nav
                None,  # jni
                None,  # jni_finansejums
                r.get("PedejasDatuAtjauninasanasDatums"),
            ),
        )
    total += len(rows)
    print(f"  AF projekti: {len(rows)}")

    # --- 2014-2020 ---
    rows = read_csv(CSV_DIR / "2014_2020" / "projekti.csv")
    for r in rows:
        cur.execute(
            """
            INSERT OR IGNORE INTO projekti VALUES (
                ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
            )
        """,
            (
                r["ProjektaNumurs"],
                "2014-2020",
                r.get("SamNumurs"),
                r.get("SamNosaukums"),
                r.get("PasakumaNumurs"),
                r.get("PasakumaNosaukums"),
                r.get("AtbildigaIestade"),
                r.get("ProjektaNosaukums"),
                to_bool(r.get("ProjektsIrLielais")),
                to_bool(r.get("PvnIrAttiecinamasIzmaksas")),
                to_bool(
                    r.get(
                        "ProjektsTiekIstenotsSaskanaArPrivataSektoraPartneribasStrukturu"
                    )
                ),
                r.get("AtlasesVeids"),
                to_int(r.get("PecuzraudzibasPeriodsGados")),
                r.get("ProjektaKlasifikacijaNACE"),
                r.get("IesniedzejaNosaukums"),
                r.get("IesniedzejaRegNo"),
                r.get("IesniedzejaJuridiskaAdrese"),
                r.get("FinansejumaSanemejaEpasts"),
                r.get("FinansejumaSanemejaTimeklaVietne"),
                r.get("ProjektaIesniedzejaTips"),
                to_bool(r.get("IrValstsBudzetaFinansetaInstitucija")),
                r.get("ProjektaStatuss"),
                r.get("LigumaNoslegsanasDatums"),
                r.get("SakumaDatums"),
                r.get("BeiguDatums"),
                r.get("Kopsavilkums"),
                None,  # merkis — 2014-2020 nav atsevišķi
                r.get("MerkaGrupa"),
                r.get("EsFonds"),
                to_numeric(r.get("KopejaisFinansejums")),
                to_numeric(r.get("KopejaisAttiecinamaisFinansejums")),
                to_numeric(r.get("EsFonduLidzfinansejums")),
                to_numeric(r.get("NacionalaisPubliskaisFinansejums")),
                to_numeric(r.get("NacionalaisPrivataisFinansejums")),
                to_numeric(r.get("PrioritaraVirzienaLidzfinansejumaLikme")),
                r.get("Jni"),
                to_numeric(r.get("JniFinansejums")),
                r.get("PedejasDatuAtjauninasanasDatums"),
            ),
        )
    total += len(rows)
    print(f"  2014-2020 projekti: {len(rows)}")
    print(f"  KOPĀ projekti: {total}")


# ─────────────────────────────────────────────
# ETL: Simple tables (same structure across periods)
# ─────────────────────────────────────────────


def load_partneri(cur):
    total = 0
    for period_dir in ["2021_2027", "af", "2014_2020"]:
        path = CSV_DIR / period_dir / "partneri.csv"
        rows = read_csv(path)
        for r in rows:
            cur.execute(
                "INSERT INTO sadarbibas_partneri (projekta_numurs, nosaukums, reg_nr, adrese) VALUES (?,?,?,?)",
                (
                    r["ProjektaNumurs"],
                    r.get("Nosaukums"),
                    r.get("RegNr"),
                    r.get("Adrese"),
                ),
            )
        total += len(rows)
        print(f"  {period_dir} partneri: {len(rows)}")
    print(f"  KOPĀ partneri: {total}")


def load_vietas(cur):
    total = 0
    for period_dir in ["2021_2027", "af", "2014_2020"]:
        path = CSV_DIR / period_dir / "vietas.csv"
        rows = read_csv(path)
        for r in rows:
            cur.execute(
                "INSERT INTO istenosanas_vietas (projekta_numurs, adrese, kadastra_numurs, regions) VALUES (?,?,?,?)",
                (
                    r["ProjektaNumurs"],
                    r.get("Adrese"),
                    r.get("KadastraNumurs"),
                    r.get("Regions"),
                ),
            )
        total += len(rows)
        print(f"  {period_dir} vietas: {len(rows)}")
    print(f"  KOPĀ vietas: {total}")


def load_maksajumi(cur):
    total = 0
    for period_dir in ["2021_2027", "af", "2014_2020"]:
        path = CSV_DIR / period_dir / "maksajumi.csv"
        rows = read_csv(path)
        for r in rows:
            cur.execute(
                "INSERT INTO maksajumi (projekta_numurs, datums, summa) VALUES (?,?,?)",
                (r["ProjektaNumurs"], r.get("Datums"), to_numeric(r.get("Summa"))),
            )
        total += len(rows)
        print(f"  {period_dir} maksajumi: {len(rows)}")
    print(f"  KOPĀ maksajumi: {total}")


def load_grozijumi(cur):
    total = 0
    for period_dir in ["2021_2027", "af", "2014_2020"]:
        path = CSV_DIR / period_dir / "grozijumi.csv"
        rows = read_csv(path)
        for r in rows:
            cur.execute(
                "INSERT INTO ligumu_grozijumi (projekta_numurs, numurs, speka_stasanas_datums, statuss) VALUES (?,?,?,?)",
                (
                    r["ProjektaNumurs"],
                    r.get("Numurs"),
                    r.get("SpekaStasanasDatums"),
                    r.get("Statuss"),
                ),
            )
        total += len(rows)
        print(f"  {period_dir} grozijumi: {len(rows)}")
    print(f"  KOPĀ grozijumi: {total}")


def load_iepirkumu_plans(cur):
    total = 0
    for period_dir in ["2021_2027", "af", "2014_2020"]:
        path = CSV_DIR / period_dir / "iepirkumu_plans.csv"
        rows = read_csv(path)
        for r in rows:
            cur.execute(
                "INSERT INTO iepirkumu_plans (projekta_numurs, liguma_prieksmets, tiesiskais_regulejums, planota_procedura, izsludinasanas_termins) VALUES (?,?,?,?,?)",
                (
                    r["ProjektaNumurs"],
                    r.get("IepirkumaLigumaPrieksmets"),
                    r.get("TiesiskaisRegulejums"),
                    r.get("PlanotaIepirkumaProcedura"),
                    r.get("IepirkumaProcedurasIzsludinasanasTermins"),
                ),
            )
        total += len(rows)
        print(f"  {period_dir} iepirkumu_plans: {len(rows)}")
    print(f"  KOPĀ iepirkumu_plans: {total}")


# ─────────────────────────────────────────────
# ETL: Intervences kategorijas (AF has different columns)
# ─────────────────────────────────────────────


def load_intervences(cur):
    total = 0
    # 2021-2027: ProjektaNumurs, Nosaukums, Kods, Procenti
    for period_dir in ["2021_2027", "2014_2020"]:
        path = CSV_DIR / period_dir / "intervences.csv"
        rows = read_csv(path)
        for r in rows:
            cur.execute(
                "INSERT INTO intervences_kategorijas (projekta_numurs, kods, nosaukums, procenti, kategorija) VALUES (?,?,?,?,?)",
                (
                    r["ProjektaNumurs"],
                    r.get("Kods"),
                    r.get("Nosaukums"),
                    to_numeric(r.get("Procenti")),
                    None,
                ),
            )
        total += len(rows)
        print(f"  {period_dir} intervences: {len(rows)}")

    # AF: ProjektaNumurs, Kods, Nosaukums, Kategorija (no Procenti)
    path = CSV_DIR / "af" / "intervences.csv"
    rows = read_csv(path)
    for r in rows:
        cur.execute(
            "INSERT INTO intervences_kategorijas (projekta_numurs, kods, nosaukums, procenti, kategorija) VALUES (?,?,?,?,?)",
            (
                r["ProjektaNumurs"],
                r.get("Kods"),
                r.get("Nosaukums"),
                None,
                r.get("Kategorija"),
            ),
        )
    total += len(rows)
    print(f"  af intervences: {len(rows)}")
    print(f"  KOPĀ intervences: {total}")


# ─────────────────────────────────────────────
# ETL: Iepirkumu līgumi (column name differs)
# ─────────────────────────────────────────────


def load_iepirkumi(cur):
    total = 0
    # 2021-2027: SummaBezPvn
    path = CSV_DIR / "2021_2027" / "iepirkumi.csv"
    rows = read_csv(path)
    for r in rows:
        cur.execute(
            "INSERT INTO iepirkumu_ligumi (projekta_numurs, proceduras_veids, proceduras_nr, izsludinasanas_datums, lemuma_datums, summa_bez_pvn, izpilditaja_nosaukums, izpilditaja_reg_nr) VALUES (?,?,?,?,?,?,?,?)",
            (
                r["ProjektaNumurs"],
                r.get("IepirkumaProcedurasVeids"),
                r.get("IepirkumaProcedurasIdentifikacijasNr"),
                r.get("IepirkumaIzsludinasanasVaiUzaicinajumaIzsutisanasDatums"),
                r.get("LemumaPublicesanasDatums"),
                to_numeric(r.get("SummaBezPvn")),
                r.get("IzpilditajaNosaukums"),
                r.get("IzpilditajaRegNo"),
            ),
        )
    total += len(rows)
    print(f"  2021_2027 iepirkumi: {len(rows)}")

    # AF and 2014-2020: UzProjektuAttiecinamaSummaBezPvn
    for period_dir in ["af", "2014_2020"]:
        path = CSV_DIR / period_dir / "iepirkumi.csv"
        rows = read_csv(path)
        for r in rows:
            cur.execute(
                "INSERT INTO iepirkumu_ligumi (projekta_numurs, proceduras_veids, proceduras_nr, izsludinasanas_datums, lemuma_datums, summa_bez_pvn, izpilditaja_nosaukums, izpilditaja_reg_nr) VALUES (?,?,?,?,?,?,?,?)",
                (
                    r["ProjektaNumurs"],
                    r.get("IepirkumaProcedurasVeids"),
                    r.get("IepirkumaProcedurasIdentifikacijasNr"),
                    r.get("IepirkumaIzsludinasanasVaiUzaicinajumaIzsutisanasDatums"),
                    r.get("LemumaPublicesanasDatums"),
                    to_numeric(r.get("UzProjektuAttiecinamaSummaBezPvn")),
                    r.get("IzpilditajaNosaukums"),
                    r.get("IzpilditajaRegNo"),
                ),
            )
        total += len(rows)
        print(f"  {period_dir} iepirkumi: {len(rows)}")
    print(f"  KOPĀ iepirkumi: {total}")


# ─────────────────────────────────────────────
# ETL: Rādītāji (different structure per period)
# ─────────────────────────────────────────────


def load_raditaji(cur):
    total = 0

    # 2021-2027: ProjektaNumurs, Nosaukums, RaditajaVeids, PlanotaVertiba,
    #            SasniegtaVertibaSievietem, SasniegtaVertibaViriesiem, SasniegtaVertiba, Mervieniba
    path = CSV_DIR / "2021_2027" / "raditaji.csv"
    rows = read_csv(path)
    for r in rows:
        cur.execute(
            "INSERT INTO raditaji (projekta_numurs, nosaukums, raditaja_veids, planota_vertiba, sasniegta_vertiba, sasniegta_sievietem, sasniegta_viriesiem, mervieniba, kategorija, planotais_termins) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (
                r["ProjektaNumurs"],
                r.get("Nosaukums"),
                r.get("RaditajaVeids"),
                to_numeric(r.get("PlanotaVertiba")),
                to_numeric(r.get("SasniegtaVertiba")),
                to_numeric(r.get("SasniegtaVertibaSievietem")),
                to_numeric(r.get("SasniegtaVertibaViriesiem")),
                r.get("Mervieniba"),
                None,
                None,
            ),
        )
    total += len(rows)
    print(f"  2021_2027 raditaji: {len(rows)}")

    # AF: ProjektaNumurs, Nosaukums, PlanotaVertiba, SasniegtaVertiba, Mervieniba,
    #     Kategorija, PlanotaisSasniegsanasTermins, RaditajaVeids
    path = CSV_DIR / "af" / "raditaji.csv"
    rows = read_csv(path)
    for r in rows:
        cur.execute(
            "INSERT INTO raditaji (projekta_numurs, nosaukums, raditaja_veids, planota_vertiba, sasniegta_vertiba, sasniegta_sievietem, sasniegta_viriesiem, mervieniba, kategorija, planotais_termins) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (
                r["ProjektaNumurs"],
                r.get("Nosaukums"),
                r.get("RaditajaVeids"),
                to_numeric(r.get("PlanotaVertiba")),
                to_numeric(r.get("SasniegtaVertiba")),
                None,
                None,
                r.get("Mervieniba"),
                r.get("Kategorija"),
                r.get("PlanotaisSasniegsanasTermins"),
            ),
        )
    total += len(rows)
    print(f"  af raditaji: {len(rows)}")

    # 2014-2020: ProjektaNumurs, Nosaukums, PlanotaVertiba, Mervieniba
    path = CSV_DIR / "2014_2020" / "raditaji.csv"
    rows = read_csv(path)
    for r in rows:
        cur.execute(
            "INSERT INTO raditaji (projekta_numurs, nosaukums, raditaja_veids, planota_vertiba, sasniegta_vertiba, sasniegta_sievietem, sasniegta_viriesiem, mervieniba, kategorija, planotais_termins) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (
                r["ProjektaNumurs"],
                r.get("Nosaukums"),
                "iznākuma",
                to_numeric(r.get("PlanotaVertiba")),
                None,
                None,
                None,
                r.get("Mervieniba"),
                None,
                None,
            ),
        )
    total += len(rows)
    print(f"  2014_2020 raditaji: {len(rows)}")
    print(f"  KOPĀ raditaji: {total}")


# ─────────────────────────────────────────────
# ETL: HP rādītāji (transpose AF)
# ─────────────────────────────────────────────

HP_COLUMN_MAP = {
    "DzimumuLidztiesibaUnVienlidzigasIespejas": "Dzimumu līdztiesība un vienlīdzīgas iespējas",
    "NenodaritButiskuKaitejumu": "Nenodarīt būtisku kaitējumu (DNSH)",
}


def load_hp_raditaji(cur):
    total = 0

    # 2021-2027: row-based, quantitative
    path = CSV_DIR / "2021_2027" / "hp_raditaji.csv"
    rows = read_csv(path)
    for r in rows:
        cur.execute(
            "INSERT INTO hp_raditaji (projekta_numurs, nosaukums, raditaja_veids, planota_vertiba, sasniegta_vertiba, sasniegta_sievietem, sasniegta_viriesiem, mervieniba, vertiba_teksts) VALUES (?,?,?,?,?,?,?,?,?)",
            (
                r["ProjektaNumurs"],
                r.get("Nosaukums"),
                r.get("RaditajaVeids"),
                to_numeric(r.get("PlanotaVertiba")),
                to_numeric(r.get("SasniegtaVertibaKopa")),
                to_numeric(r.get("SasniegtaVertibaSievietem")),
                to_numeric(r.get("SasniegtaVertibaViriesiem")),
                r.get("Mervieniba"),
                None,
            ),
        )
    total += len(rows)
    print(f"  2021_2027 hp_raditaji: {len(rows)}")

    # AF: column-based → transpose to rows
    path = CSV_DIR / "af" / "hp_raditaji.csv"
    rows = read_csv(path)
    af_count = 0
    for r in rows:
        pn = r["ProjektaNumurs"]
        for col_name, hp_nosaukums in HP_COLUMN_MAP.items():
            teksts = r.get(col_name)
            if teksts and teksts.strip() and teksts.strip() != "N/A":
                cur.execute(
                    "INSERT INTO hp_raditaji (projekta_numurs, nosaukums, raditaja_veids, planota_vertiba, sasniegta_vertiba, sasniegta_sievietem, sasniegta_viriesiem, mervieniba, vertiba_teksts) VALUES (?,?,?,?,?,?,?,?,?)",
                    (
                        pn,
                        hp_nosaukums,
                        None,
                        None,
                        None,
                        None,
                        None,
                        None,
                        teksts.strip(),
                    ),
                )
                af_count += 1
    total += af_count
    print(f"  af hp_raditaji (transposed): {af_count} (from {len(rows)} source rows)")

    # 2014-2020: no HP data
    print(f"  2014_2020 hp_raditaji: 0 (nav pieejami)")
    print(f"  KOPĀ hp_raditaji: {total}")


# ─────────────────────────────────────────────
# ETL: 2014-2020 specific tables
# ─────────────────────────────────────────────


def load_publicitates(cur):
    path = CSV_DIR / "2014_2020" / "publicitates.csv"
    rows = read_csv(path)
    for r in rows:
        cur.execute(
            "INSERT INTO publicitates_pasakumi (projekta_numurs, apraksts, istenosanas_periods, skaits) VALUES (?,?,?,?)",
            (
                r["ProjektaNumurs"],
                r.get("VeiktoPasakumuApraksts"),
                r.get("VeiktoPasakumuIstenosanasPeriods"),
                to_int(r.get("VeiktoPasakumuSkaits")),
            ),
        )
    print(f"  2014_2020 publicitates: {len(rows)}")


def load_darbibas(cur):
    path = CSV_DIR / "2014_2020" / "darbibas.csv"
    rows = read_csv(path)
    for r in rows:
        cur.execute(
            "INSERT INTO darbibas_un_rezultati (projekta_numurs, planotas_darbibas, planotie_rezultati, rezultatu_skaits, rezultatu_mervieniba, veiktie_pasakumi) VALUES (?,?,?,?,?,?)",
            (
                r["ProjektaNumurs"],
                r.get("PlanotasProjektaDarbibas"),
                r.get("PlanotieProjektaRezultati"),
                to_numeric(r.get("PlanotieProjektaRezultatiSkaits")),
                r.get("PlanotieProjektaRezultatiMervieniba"),
                r.get("VeiktiePasakumiParskataPerioda"),
            ),
        )
    print(f"  2014_2020 darbibas: {len(rows)}")



# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────


OPEN_DATA_TABLES = [
    "projekti",
    "sadarbibas_partneri",
    "istenosanas_vietas",
    "intervences_kategorijas",
    "raditaji",
    "hp_raditaji",
    "maksajumi",
    "iepirkumu_ligumi",
    "iepirkumu_plans",
    "ligumu_grozijumi",
    "publicitates_pasakumi",
    "darbibas_un_rezultati",
]


def main():
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=OFF")
    cur = conn.cursor()

    # Dzest TIKAI atvertie datu tabulas (ai_enrichments paliek neskarta)
    print("Dzesam atvertie datu tabulas...")
    for table in OPEN_DATA_TABLES:
        cur.execute(f"DROP TABLE IF EXISTS {table}")
    conn.commit()
    print(f"  Dzestas {len(OPEN_DATA_TABLES)} tabulas (ai_enrichments saglabata)")

    conn.execute("PRAGMA foreign_keys=ON")

    print("Creating schema...")
    cur.executescript(SCHEMA_SQL)

    print("\nLoading projekti...")
    load_projekti(cur)
    conn.commit()

    print("\nLoading sadarbibas_partneri...")
    load_partneri(cur)
    conn.commit()

    print("\nLoading istenosanas_vietas...")
    load_vietas(cur)
    conn.commit()

    print("\nLoading intervences_kategorijas...")
    load_intervences(cur)
    conn.commit()

    print("\nLoading raditaji...")
    load_raditaji(cur)
    conn.commit()

    print("\nLoading hp_raditaji...")
    load_hp_raditaji(cur)
    conn.commit()

    print("\nLoading maksajumi...")
    load_maksajumi(cur)
    conn.commit()

    print("\nLoading iepirkumu_ligumi...")
    load_iepirkumi(cur)
    conn.commit()

    print("\nLoading iepirkumu_plans...")
    load_iepirkumu_plans(cur)
    conn.commit()

    print("\nLoading ligumu_grozijumi...")
    load_grozijumi(cur)
    conn.commit()

    print("\nLoading publicitates_pasakumi...")
    load_publicitates(cur)
    conn.commit()

    print("\nLoading darbibas_un_rezultati...")
    load_darbibas(cur)
    conn.commit()

    # AI enrichments: orphan cleanup
    print("\nAI enrichments orphan cleanup...")
    orphaned = cur.execute("""
        SELECT COUNT(*) FROM ai_enrichments
        WHERE projekta_numurs NOT IN (SELECT projekta_numurs FROM projekti)
    """).fetchone()[0]
    if orphaned > 0:
        cur.execute("""
            DELETE FROM ai_enrichments
            WHERE projekta_numurs NOT IN (SELECT projekta_numurs FROM projekti)
        """)
        conn.commit()
        print(f"  Dzesti {orphaned} novecojusi AI ieraksti")
    else:
        print(f"  Nav orphan ierakstu")
    ai_count = cur.execute("SELECT COUNT(*) FROM ai_enrichments").fetchone()[0]
    print(f"  ai_enrichments: {ai_count} ieraksti saglabati")

    # Summary
    print("\n" + "=" * 60)
    print("DATABASE SUMMARY")
    print("=" * 60)
    tables = cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    ).fetchall()
    for (tname,) in tables:
        count = cur.execute(f"SELECT COUNT(*) FROM [{tname}]").fetchone()[0]
        print(f"  {tname}: {count} rows")

    db_size = DB_PATH.stat().st_size
    print(f"\nDatabase size: {db_size / 1024 / 1024:.1f} MB")
    print(f"Database path: {DB_PATH}")

    conn.close()
    print("\nDone!")


if __name__ == "__main__":
    main()
