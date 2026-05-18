# 1_download — Datu lejupielāde

Šī mape satur skriptu, kas lejupielādē ES fondu projektu atvērtos datus no data.gov.lv un sagatavo tos tālākai apstrādei.

## Datu avots

Visi dati nāk no **Centrālās finanšu un līgumu aģentūras (CFLA)** publicētajām datu kopām atvērto datu portālā [data.gov.lv](https://data.gov.lv/dati/lv/organization/centrala-finansu-un-ligumu-agentura). Visas datu kopas tiek atjauninātas **katru dienu**, licence — **CC0 1.0**.

### Datu kopas

| Periods | Datu kopa data.gov.lv | Failu skaits |
|---------|----------------------|--------------|
| 2021-2027 | [ES fondu 21-27 perioda līdzfinansētie projekti](https://data.gov.lv/dati/lv/dataset/eiropas-savienibas-fondu-21-27-perioda-lidzfinansetie-projekti) | 10 |
| 2014-2020 | [ES fondu 14-20 perioda līdzfinansētie projekti](https://data.gov.lv/dati/lv/dataset/es-lidzfinansetie-projekti) | 11 |
| AF | [ES Atveseļošanas fonda līdzfinansētie projekti](https://data.gov.lv/dati/lv/dataset/eiropas-savienibas-atveselosanas-fonda-lidzfinansetie-projekti) | 10 |
| | **Kopā** | **31** |

### CSV failu apraksti

Katra datu kopa data.gov.lv satur šādus resursus (CSV failus):

| Fails | Apraksts |
|-------|----------|
| `projekti.csv` | Projektu saraksts ar mērķiem, nosaukumiem, finansējuma saņēmējiem, īstenošanas periodiem un summām |
| `partneri.csv` | Sadarbības partneru informācija, kas iesaistīti projektu īstenošanā |
| `vietas.csv` | Projektu īstenošanas ģeogrāfiskās vietas |
| `intervences.csv` | Intervences kategorijas — projektu klasifikācija pēc nozares/veida |
| `raditaji.csv` | Projektu rādītāji un veiktspējas mērvienības |
| `hp_raditaji.csv` | Horizontālo principu (HP) rādītāji |
| `maksajumi.csv` | Projektu ietvaros veiktie maksājumi un finanšu izmaksu reģistrs |
| `iepirkumi.csv` | Iepirkumu līgumi, kas saistīti ar projektu darbībām |
| `iepirkumu_plans.csv` | Plānotie iepirkumi |
| `grozijumi.csv` | Līgumu grozījumi un izmaiņas |
| `publicitates.csv` | *(tikai 2014-2020)* Publicitātes pasākumi — sabiedrības informēšanas aktivitātes |
| `darbibas.csv` | *(tikai 2014-2020)* Darbības un rezultāti — operatīvā informācija un sasniegtie rezultāti |

> **Piezīme:** Detalizētus lauku aprakstus (kolonnu nosaukumus, datu tipus, metadatus) var apskatīt katras datu kopas lapā data.gov.lv, atverot atbilstošā resursa "Datu pārskats" sadaļu.

## Faili

### `download_data.py`

Lejupielādē 31 CSV failu no data.gov.lv CKAN API — visus trīs periodus.

```
python 1_download/download_data.py           # lejupielādē tikai trūkstošos
python 1_download/download_data.py --force   # pārraksta visus
python 1_download/download_data.py --check   # pārbauda, kas ir un kas trūkst
```

**Rezultāts:** `csv_data/{2021_2027,2014_2020,af}/*.csv`

## Datu plūsma

```
data.gov.lv ──────────────────────────→ csv_data/{periodi}/*.csv
                download_data.py

                        ↓
              Nākamais solis: 2_build_db/build_db.py
```

## Priekšnosacījumi

- Python 3.10+
- Nav papildu pip pakotņu (tikai stdlib: `urllib`, `csv`, `pathlib`)
- Interneta pieslēgums
