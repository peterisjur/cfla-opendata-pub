# CFLA Atvērto Datu Modelis

> Izsmeļošs ES fondu projektu atvērto datu apraksts no Centrālās finanšu un līgumu aģentūras (CFLA).
> Datu avots: Kohēzijas politikas fondu vadības informācijas sistēma (KPVIS).
> Atjaunināts: 2026-02-21 | Licence: CC0-1.0 | Atjaunināšanas biežums: reizi diennaktī

---

## Satura rādītājs

1. [Pārskats](#1-pārskats)
2. [Datu kopu struktūra](#2-datu-kopu-struktūra)
3. [Entītiju relāciju modelis](#3-entītiju-relāciju-modelis)
4. [Detalizētas shēmas pa resursiem](#4-detalizētas-shēmas-pa-resursiem)
5. [Atšķirības starp periodiem](#5-atšķirības-starp-periodiem)
6. [Zināšanu bāzes papildinformācija](#6-zināšanu-bāzes-papildinformācija)
7. [Lietošanas scenāriji](#7-lietošanas-scenāriji)
8. [Tehniskie norādījumi](#8-tehniskie-norādījumi)
9. [CKAN API pieejas punkti](#9-ckan-api-pieejas-punkti)
10. [Datu lejupielādes URL saraksts](#10-datu-lejupielādes-url-saraksts)
11. [Datu normalizācijas ieteikumi](#11-datu-normalizācijas-ieteikumi)
12. [SQLite datubāze (cfla.db)](#12-sqlite-datubāze-cfladb)
13. [Uzņēmumu profilu ģenerēšana](#13-uzņēmumu-profilu-ģenerēšana)
14. [Google Sheets eksports](#14-google-sheets-eksports)

---

## 1. Pārskats

### 1.1 Kas ir CFLA atvērtie dati?

CFLA publicē Latvijas atvērto datu portālā (data.gov.lv) datus par ES fondu līdzfinansētajiem projektiem no KPVIS sistēmas. Dati aptver **trīs plānošanas periodus**:

| Periods | Fondi | Datu kopa |
|---------|-------|-----------|
| **2021-2027** | ERAF, KF, ESF+, TPF | `eiropas-savienibas-fondu-21-27-perioda-lidzfinansetie-projekti` |
| **Atveseļošanas fonds (AF)** | RRF | `eiropas-savienibas-atveselosanas-fonda-lidzfinansetie-projekti` |
| **2014-2020** | ESF, ERAF, KF | `es-lidzfinansetie-projekti` |

### 1.2 Fondu saīsinājumi

| Saīsinājums | Pilns nosaukums (LV) | Pilns nosaukums (EN) |
|-------------|----------------------|----------------------|
| ERAF | Eiropas Reģionālās attīstības fonds | European Regional Development Fund (ERDF) |
| KF | Kohēzijas fonds | Cohesion Fund (CF) |
| ESF / ESF+ | Eiropas Sociālais fonds (Plus) | European Social Fund (Plus) |
| TPF | Taisnīgas pārkārtošanās fonds | Just Transition Fund (JTF) |
| RRF / AF | Atveseļošanas un noturības mehānisms | Recovery and Resilience Facility (RRF) |
| JNI | Jaunatnes nodarbinātības iniciatīva | Youth Employment Initiative (YEI) |

### 1.3 KPVIS hierarhija (kas nav tieši publiski, bet nosaka datu struktūru)

```
Politikas programma (PP)
  └── Politikas mērķis (PM)
        └── Specifiskais atbalsta mērķis (SAM)
              └── Pasākums (SAMP)
                    └── Kārta (atlases kārta)
                          └── Projekts
```

Atvērtajos datos redzami **SAM** un **Pasākums** līmeņi kā projekta konteksts.

---

## 2. Datu kopu struktūra

Katra datu kopa satur **10-11 CSV resursu failus**, kas savstarpēji saistīti ar primāro atslēgu `ProjektaNumurs`.

### 2.1 Resursu pārskats

| # | Resurss | 2021-2027 | AF | 2014-2020 | Saite |
|---|---------|:---------:|:--:|:---------:|-------|
| 1 | Projektu saraksts | 35 kol. | 32 kol. | 36 kol. | Galvenā tabula |
| 2 | Sadarbības partneri | 4 kol. | 4 kol. | 4 kol. | → ProjektaNumurs |
| 3 | Īstenošanas vietas | 4 kol. | 4 kol. | 4 kol. | → ProjektaNumurs |
| 4 | Intervences kategorijas | 4 kol. | 4 kol. | 4 kol. | → ProjektaNumurs |
| 5 | Projektu rādītāji | 8 kol. | 8 kol. | — | → ProjektaNumurs |
| 6 | HP rādītāji | 8 kol. | 3 kol. | — | → ProjektaNumurs |
| 7 | Veiktie maksājumi | 3 kol. | 3 kol. | 3 kol. | → ProjektaNumurs |
| 8 | Iepirkumu līgumi | 8 kol. | 8 kol. | 8 kol. | → ProjektaNumurs |
| 9 | Iepirkumu plāns | 5 kol. | 5 kol. | 5 kol. | → ProjektaNumurs |
| 10 | Līgumu grozījumi | 4 kol. | 4 kol. | 4 kol. | → ProjektaNumurs |
| 11 | Publicitātes pasākumi | — | — | 4 kol. | → ProjektaNumurs |
| 12 | Iznākuma rādītāji | — | — | 4 kol. | → ProjektaNumurs |
| 13 | Darbības un rezultāti | — | — | 6 kol. | → ProjektaNumurs |

---

## 3. Entītiju relāciju modelis

```
┌─────────────────────────────────────────────────────────────┐
│                    PROJEKTU SARAKSTS                         │
│  (Galvenā tabula — 1 rinda = 1 projekts)                    │
│                                                             │
│  PK: ProjektaNumurs                                         │
│  FK konteksts: SamNumurs → SAM klasifikators                │
│  FK konteksts: PasakumaNumurs → Pasākumu klasifikators      │
│  Iesniedzējs: IesniedzejaNosaukums, IesniedzejaRegNo        │
│  Finanses: KopejaisFinansejums, EsFonduLidzfinansejums ...  │
│  Statuss: ProjektaStatuss                                   │
│  Datumi: LigumaNoslegsanasDatums, SakumaDatums, BeiguDatums │
│  Saturs: ProjektaMerkis, KopsavilkumsKas...                 │
└──────────────────────┬──────────────────────────────────────┘
                       │ ProjektaNumurs (1:N)
          ┌────────────┼────────────────────────┐
          │            │                        │
          ▼            ▼                        ▼
┌──────────────┐ ┌──────────────┐  ┌────────────────────┐
│  SADARBĪBAS  │ │ ĪSTENOŠANAS  │  │   INTERVENCES      │
│  PARTNERI    │ │ VIETAS       │  │   KATEGORIJAS      │
│              │ │              │  │                    │
│ Nosaukums    │ │ Adrese       │  │ Nosaukums          │
│ RegNr        │ │ KadastraNum. │  │ Kods               │
│ Adrese       │ │ Regions      │  │ Procenti/Kategorija│
└──────────────┘ └──────────────┘  └────────────────────┘
          │
          │  ProjektaNumurs (1:N)
          │
┌─────────┴────────┐  ┌──────────────────┐  ┌────────────────┐
│  IEPIRKUMU       │  │  IEPIRKUMU       │  │  VEIKTIE       │
│  LĪGUMI          │  │  PLĀNS           │  │  MAKSĀJUMI     │
│                  │  │                  │  │                │
│ ProcedurasVeids  │  │ LigumaPrieksmets │  │ Datums         │
│ IdentifikacijasNr│  │ TiesiskaisReg.   │  │ Summa          │
│ Datumi           │  │ PlanotaProced.   │  │                │
│ SummaBezPvn      │  │ IzsludinTermins  │  │                │
│ IzpilditajaNo.   │  │                  │  │                │
│ IzpilditajaRegNo │  │                  │  │                │
└──────────────────┘  └──────────────────┘  └────────────────┘

┌──────────────────┐  ┌──────────────────┐  ┌────────────────┐
│  PROJEKTU        │  │  HP RĀDĪTĀJI     │  │  LĪGUMU        │
│  RĀDĪTĀJI        │  │                  │  │  GROZĪJUMI     │
│                  │  │ 2021-2027:       │  │                │
│ Nosaukums        │  │  Nosaukums       │  │ Numurs         │
│ RaditajaVeids    │  │  RaditajaVeids   │  │ SpekaStDatums  │
│ PlanotaVertiba   │  │  PlanotaVertiba  │  │ Statuss        │
│ SasniegtaVertiba │  │  Sasniegta*      │  │                │
│ Sasniegta*Siev.  │  │ AF:              │  │                │
│ Sasniegta*Vir.   │  │  DzimumuLidzt.   │  │                │
│ Mervieniba       │  │  NenodaritKait.  │  │                │
└──────────────────┘  └──────────────────┘  └────────────────┘

            Tikai 2014-2020 periodam:
┌──────────────────┐  ┌──────────────────┐  ┌────────────────┐
│ PUBLICITĀTES     │  │  IZNĀKUMA        │  │  DARBĪBAS UN   │
│ PASĀKUMI         │  │  RĀDĪTĀJI        │  │  REZULTĀTI     │
│                  │  │                  │  │                │
│ VeiktoPasApraksts│  │ Nosaukums        │  │ PlanotasDarbib.│
│ IstenosanasPer.  │  │ PlanotaVertiba   │  │ PlanoRezultati │
│ VeiktoPasSkaits  │  │ Mervieniba       │  │ RezsSkits/Merv.│
└──────────────────┘  └──────────────────┘  │ VeiktieParskP. │
                                            └────────────────┘
```

### 3.1 Relāciju kopsavilkums

| Saistība | Tips | Apraksts |
|----------|------|----------|
| Projekts → Sadarbības partneri | 1:N | Vienam projektam var būt vairāki partneri |
| Projekts → Īstenošanas vietas | 1:N | Projekts var tikt īstenots vairākās vietās |
| Projekts → Intervences kategorijas | 1:N | Projektam piemērotas vairākas kategorijas (summa = 100%) |
| Projekts → Rādītāji | 1:N | Vairāki iznākuma/rezultāta rādītāji |
| Projekts → HP rādītāji | 1:N | Horizontālo principu rādītāji |
| Projekts → Maksājumi | 1:N | Vairāki maksājumi laika gaitā |
| Projekts → Iepirkumu līgumi | 1:N | Projektā var būt vairāki iepirkumi |
| Projekts → Iepirkumu plāns | 1:N | Plānoto iepirkumu saraksts |
| Projekts → Līgumu grozījumi | 1:N | Līguma grozījumu vēsture |

### 3.2 Netiešās relācijas (caur kopīgiem laukiem)

| Saistība | Saistošais lauks | Scenārijs |
|----------|-------------------|-----------|
| Uzņēmums → Projekti (kā iesniedzējs) | `IesniedzejaRegNo` | Atrast visus uzņēmuma projektus |
| Uzņēmums → Projekti (kā partneris) | `RegNr` sadarbības partneros | Atrast partnerību projektus |
| Uzņēmums → Iepirkumi (kā izpildītājs) | `IzpilditajaRegNo` | Atrast iepirkumus, kuros uzvarējis |
| SAM → Projekti | `SamNumurs` | Visi projekti zem konkrēta SAM |
| Pasākums → Projekti | `PasakumaNumurs` | Visi projekti zem pasākuma |
| Fonds → Projekti | `Fonds` / `EsFonds` | Visi projekti no konkrēta fonda |
| Reģions → Projekti | `Regions` īst. vietās | Projekti konkrētā reģionā |

---

## 4. Detalizētas shēmas pa resursiem

### 4.1 Projektu saraksts

Galvenā tabula ar vienu rindu katram projektam.

#### 2021-2027 periods (35 kolonnas)

| # | Kolonna | Tips | Apraksts (LV) | Apraksts (EN) |
|---|---------|------|---------------|---------------|
| 1 | `SamNumurs` | text | Specifiskā atbalsta mērķa numurs | Specific support objective number |
| 2 | `SamNosaukums` | text | SAM nosaukums | SAM name |
| 3 | `PasakumaNumurs` | text | Pasākuma numurs | Measure number |
| 4 | `PasakumaNosaukums` | text | Pasākuma nosaukums | Measure name |
| 5 | `AtbildigaIestade` | text | Atbildīgā iestāde (ministrija) | Responsible authority (ministry) |
| 6 | `ProjektaNosaukums` | text | Projekta nosaukums | Project name |
| 7 | `ProjektaNumurs` | text | **Projekta numurs (PK)** | **Project number (PK)** |
| 8 | `ProjektsIrStrategiskiSvarigs` | bool | Vai projekts ir stratēģiski svarīgs | Is strategically important project |
| 9 | `PvnIrAttiecinamasIzmaksas` | bool | Vai PVN ir attiecināmās izmaksas | Is VAT eligible cost |
| 10 | `ProjektsTiekIstenotsSaskanaArPrivataSektoraPartneribasStrukturu` | bool | PPP projekts | Public-Private Partnership project |
| 11 | `AtlasesVeids` | text | Atlases veids (IPIA/APIA) | Selection type (limited/open) |
| 12 | `PecuzraudzibasPeriodsGados` | numeric | Pēcuzraudzības periods gados | Post-monitoring period in years |
| 13 | `ProjektaklasifikacijaNACE` | text | NACE klasifikācijas kods | NACE classification code |
| 14 | `IesniedzejaNosaukums` | text | Projekta iesniedzēja nosaukums | Applicant name |
| 15 | `IesniedzejaRegNo` | text | Iesniedzēja reģistrācijas numurs | Applicant registration number |
| 16 | `IesniedzejaJuridiskaAdrese` | text | Iesniedzēja juridiskā adrese | Applicant legal address |
| 17 | `FinansejumaSanemejaEpasts` | text | Finansējuma saņēmēja e-pasts | Funding recipient email |
| 18 | `FinansejumaSanemejaTimeklaVietne` | text | Finansējuma saņēmēja tīmekļa vietne | Funding recipient website |
| 19 | `ProjektaIesniedzejaTips` | text | Iesniedzēja tips (valsts/pašvaldība/privāts) | Applicant type |
| 20 | `IrValstsBudzetaFinansetaInstitucija` | bool | Vai ir valsts budžeta finansēta institūcija | Is state budget funded institution |
| 21 | `ProjektaStatuss` | text | Projekta statuss | Project status |
| 22 | `LigumaNoslegsanasDatums` | date | Līguma noslēgšanas datums | Contract conclusion date |
| 23 | `ProjektaIeviesanasSakumaDatums` | date | Projekta ieviešanas sākuma datums | Implementation start date |
| 24 | `ProjektaIeviesanasBeiguDatums` | date | Projekta ieviešanas beigu datums | Implementation end date |
| 25 | `KopsavilkumsKasPublicejamsEiropasSavienibasfondutimeklavietne` | text | Kopsavilkums (publicējams ES fondu vietnē) | Summary for EU funds website |
| 26 | `ProjektaMerkis` | text | Projekta mērķis | Project objective |
| 27 | `ProjektaMerkaGrupa` | text | Projekta mērķa grupa | Project target group |
| 28 | `Fonds` | text | ES fonds (ERAF/KF/ESF+/TPF) | EU Fund |
| 29 | `ProjektaKopejasIzmaksas` | numeric | Projekta kopējās izmaksas (EUR) | Total project costs (EUR) |
| 30 | `KopejaisAttiecinamaisFinansejums` | numeric | Kopējais attiecināmais finansējums (EUR) | Total eligible financing (EUR) |
| 31 | `ProjektamPieskirtaisESFonduLidzfinansejums` | numeric | ES fondu līdzfinansējums (EUR) | EU co-financing allocated (EUR) |
| 32 | `NacionalaisPubliskaisFinansejums` | numeric | Nacionālais publiskais finansējums (EUR) | National public funding (EUR) |
| 33 | `NacionalaisPrivataisFinansejums` | numeric | Nacionālais privātais finansējums (EUR) | National private funding (EUR) |
| 34 | `ESLidzfinansejumaLikme` | numeric | ES līdzfinansējuma likme (%) | EU co-financing rate (%) |
| 35 | `PedejasDatuAtjauninasanasDatums` | date | Pēdējās datu atjaunināšanas datums | Last data update date |

#### Atveseļošanas fonds (32 kolonnas) — atšķirības no 2021-2027

| Kolonna | Piezīme |
|---------|---------|
| `InvesticijasReformasNumurs` | Investīcijas/reformas numurs (nevis SAM) |
| `InvesticijasReformasNosaukums` | Investīcijas/reformas nosaukums |
| `NozaresMinistrija` | Nozares ministrija (nevis AtbildigaIestade) |
| `SakumaDatums` / `BeiguDatums` | Saīsināti datumu lauku nosaukumi |
| `EsFonds` | Fonda nosaukums (nevis `Fonds`) |
| `KopejaisFinansejums` | Kopējais finansējums (nevis KopejasIzmaksas) |
| `EsFonduLidzfinansejums` | ES fondu līdzfinansējums |
| Nav `ESLidzfinansejumaLikme` | Līdzfinansējuma likme nav iekļauta |
| Nav `ProjektaMerkaGrupa` | Mērķa grupa nav iekļauta |
| Nav `KopsavilkumsKas...` | Kopsavilkums nav iekļauts |

#### 2014-2020 periods (36 kolonnas) — atšķirības no 2021-2027

| Kolonna | Piezīme |
|---------|---------|
| `ProjektsIrLielais` | "Lielais projekts" (nevis StrategiskiSvarigs) |
| `SakumaDatums` / `BeiguDatums` | Saīsināti datumu lauku nosaukumi |
| `Kopsavilkums` | Saīsināts nosaukums |
| `MerkaGrupa` | Saīsināts nosaukums |
| `EsFonds` | Fonda nosaukums |
| `Jni` | Jaunatnes nodarbinātības iniciatīva (JNI/YEI) |
| `JniFinansejums` | JNI finansējums (EUR) |
| `PrioritaraVirzienaLidzfinansejumaLikme` | Prioritārā virziena līdzfinansējuma likme |

---

### 4.2 Sadarbības partneri

Projekta sadarbības partneru organizācijas. Saistīti ar projektu caur `ProjektaNumurs`.

| # | Kolonna | Tips | Apraksts |
|---|---------|------|----------|
| 1 | `ProjektaNumurs` | text | Projekta numurs (FK) |
| 2 | `Nosaukums` | text | Partnera organizācijas nosaukums |
| 3 | `RegNr` | text | Partnera reģistrācijas numurs |
| 4 | `Adrese` | text | Partnera juridiskā adrese |

**Struktūra vienāda visos trīs periodos.**

> **KPVIS papildinformācija:** Iekšējā sistēmā pie sadarbības partneriem tiek uzturēta arī partnera loma, kontaktpersona, budžets un partnera statuss.

---

### 4.3 Īstenošanas vietas

Projekta fiziskās īstenošanas vietas. Vienam projektam var būt vairākas vietas.

| # | Kolonna | Tips | Apraksts |
|---|---------|------|----------|
| 1 | `ProjektaNumurs` | text | Projekta numurs (FK) |
| 2 | `Adrese` | text | Īstenošanas vietas adrese |
| 3 | `KadastraNumurs` | text | Kadastra numurs (ja attiecas) |
| 4 | `Regions` | text | Reģions (plānošanas reģions) |

**Struktūra vienāda visos trīs periodos.**

> **KPVIS papildinformācija:** Iekšējā sistēmā uztur arī GPS koordinātes, NUTS kodu un darbības nosaukumu, ar kuru vieta saistīta.

---

### 4.4 Intervences kategorijas

ES intervences jomu klasifikators, kas raksturo projekta tematisko ievirzi.

#### 2021-2027 un 2014-2020

| # | Kolonna | Tips | Apraksts |
|---|---------|------|----------|
| 1 | `ProjektaNumurs` | text | Projekta numurs (FK) |
| 2 | `Nosaukums` | text | Intervences kategorijas nosaukums |
| 3 | `Kods` | text | Intervences kategorijas kods |
| 4 | `Procenti` | numeric | Procentuālais sadalījums (visi kopā = 100%) |

#### AF (Atveseļošanas fonds) — nedaudz atšķirīga struktūra

| # | Kolonna | Tips | Apraksts |
|---|---------|------|----------|
| 1 | `ProjektaNumurs` | text | Projekta numurs (FK) |
| 2 | `Kods` | text | Intervences kategorijas kods |
| 3 | `Nosaukums` | text | Intervences kategorijas nosaukums |
| 4 | `Kategorija` | text | Kategorijas tips (dimensijas nosaukums) |

> **KPVIS papildinformācija:** Iekšējā sistēmā intervences kategorijas ietver: intervences lauku, finansējuma veidu, teritorijas mehānismu, ESF sekundārās tēmas, saimniecisko darbību, dzimumu līdztiesību, NUTS reģionu un makroreģionālo stratēģiju.

---

### 4.5 Projektu rādītāji (2021-2027 un AF)

Projekta iznākuma un rezultāta rādītāju vērtības.

#### 2021-2027

| # | Kolonna | Tips | Apraksts |
|---|---------|------|----------|
| 1 | `ProjektaNumurs` | text | Projekta numurs (FK) |
| 2 | `Nosaukums` | text | Rādītāja nosaukums |
| 3 | `RaditajaVeids` | text | Rādītāja veids (iznākuma/rezultāta) |
| 4 | `PlanotaVertiba` | numeric | Plānotā (mērķa) vērtība |
| 5 | `SasniegtaVertibaSievietem` | numeric | Sasniegtā vērtība — sievietes |
| 6 | `SasniegtaVertibaViriesiem` | numeric | Sasniegtā vērtība — vīrieši |
| 7 | `SasniegtaVertiba` | numeric | Sasniegtā vērtība kopā |
| 8 | `Mervieniba` | text | Mērvienība |

#### AF (Atveseļošanas fonds)

| # | Kolonna | Tips | Apraksts |
|---|---------|------|----------|
| 1 | `ProjektaNumurs` | text | Projekta numurs (FK) |
| 2 | `Nosaukums` | text | Rādītāja nosaukums |
| 3 | `PlanotaVertiba` | numeric | Plānotā vērtība |
| 4 | `SasniegtaVertiba` | numeric | Sasniegtā vērtība |
| 5 | `Mervieniba` | text | Mērvienība |
| 6 | `Kategorija` | text | Kategorija |
| 7 | `PlanotaisSasniegsanasTermins` | date | Plānotais sasniegšanas termiņš |
| 8 | `RaditajaVeids` | text | Rādītāja veids |

**Piezīme:** AF periodā nav dzimumu dalījuma rādītājos; ir papildus `Kategorija` un `PlanotaisSasniegsanasTermins`.

#### 2014-2020 — cita struktūra

2014-2020 periodā rādītāji dalīti **divos atsevišķos resursos**:

**Iznākuma rādītāji:**

| # | Kolonna | Tips | Apraksts |
|---|---------|------|----------|
| 1 | `ProjektaNumurs` | text | Projekta numurs (FK) |
| 2 | `Nosaukums` | text | Rādītāja nosaukums |
| 3 | `PlanotaVertiba` | numeric | Plānotā vērtība |
| 4 | `Mervieniba` | text | Mērvienība |

**Darbības un rezultāti:**

| # | Kolonna | Tips | Apraksts |
|---|---------|------|----------|
| 1 | `ProjektaNumurs` | text | Projekta numurs (FK) |
| 2 | `PlanotasProjektaDarbibas` | text | Plānotās projekta darbības |
| 3 | `PlanotieProjektaRezultati` | text | Plānotie projekta rezultāti |
| 4 | `PlanotieProjektaRezultatiSkaits` | numeric | Plānoto rezultātu skaits |
| 5 | `PlanotieProjektaRezultatiMervieniba` | text | Rezultātu mērvienība |
| 6 | `VeiktiePasakumiParskataPerioda` | text | Veiktie pasākumi pārskata periodā |

---

### 4.6 HP rādītāji (Horizontālo principu rādītāji)

Horizontālie principi ir caurviju tēmas, kas jāievēro visos projektos.

#### 2021-2027

| # | Kolonna | Tips | Apraksts |
|---|---------|------|----------|
| 1 | `ProjektaNumurs` | text | Projekta numurs (FK) |
| 2 | `Nosaukums` | text | HP rādītāja nosaukums |
| 3 | `RaditajaVeids` | text | Rādītāja veids |
| 4 | `PlanotaVertiba` | numeric | Plānotā vērtība |
| 5 | `SasniegtaVertibaSievietem` | numeric | Sasniegtā vērtība — sievietes |
| 6 | `SasniegtaVertibaViriesiem` | numeric | Sasniegtā vērtība — vīrieši |
| 7 | `SasniegtaVertibaKopa` | numeric | Sasniegtā vērtība kopā |
| 8 | `Mervieniba` | text | Mērvienība |

**HP kategorijas (no KPVIS):**
- Vienlīdzīgas iespējas
- Dzimumu līdztiesība
- Ilgtspējīga attīstība / klimata pārmaiņas
- Personu ar invaliditāti tiesības

#### AF (Atveseļošanas fonds)

| # | Kolonna | Tips | Apraksts |
|---|---------|------|----------|
| 1 | `ProjektaNumurs` | text | Projekta numurs (FK) |
| 2 | `DzimumuLidztiesibaUnVienlidzigasIespejas` | text | Dzimumu līdztiesība un vienlīdzīgas iespējas |
| 3 | `NenodaritButiskuKaitejumu` | text | Princips "Nenodarīt būtisku kaitējumu" (DNSH) |

**Piezīme:** AF periodā HP struktūra būtiski atšķiras — 2 fiksēti horizontālie principi kā atsevišķas kolonnas (nevis rindu līmenī).

#### 2014-2020

Šajā periodā **nav atsevišķa HP rādītāju resursa** atvērtajos datos.

---

### 4.7 Veiktie maksājumi

Veikto maksājumu reģistrs (datums + summa).

| # | Kolonna | Tips | Apraksts |
|---|---------|------|----------|
| 1 | `ProjektaNumurs` | text | Projekta numurs (FK) |
| 2 | `Datums` | date | Maksājuma datums |
| 3 | `Summa` | numeric | Maksājuma summa (EUR) |

**Struktūra vienāda visos trīs periodos.**

> **KPVIS papildinformācija:** Iekšējā sistēmā maksājumu pieprasījums (MP) satur daudz detalizētāku informāciju: MP veids (starpposma/noslēguma), atskaites periods, budžeta kopsavilkums ar izdevumu pozīcijām, attiecināmās/neattiecināmās izmaksas, pieprasītā avansa atmaksa, rādītāju izpildes atskaite, dalībnieku saraksti (ESF), un MP apstiprināšanas statuss.

---

### 4.8 Iepirkumu līgumi

Projekta ietvaros noslēgtie iepirkumu līgumi.

#### 2021-2027

| # | Kolonna | Tips | Apraksts |
|---|---------|------|----------|
| 1 | `ProjektaNumurs` | text | Projekta numurs (FK) |
| 2 | `IepirkumaProcedurasVeids` | text | Iepirkuma procedūras veids |
| 3 | `IepirkumaProcedurasIdentifikacijasNr` | text | Iepirkuma procedūras identifikācijas numurs |
| 4 | `IepirkumaIzsludinasanasVaiUzaicinajumaIzsutisanasDatums` | date | Izsludināšanas/uzaicinājuma datums |
| 5 | `LemumaPublicesanasDatums` | date | Lēmuma publicēšanas datums |
| 6 | `SummaBezPvn` | numeric | Līguma summa bez PVN (EUR) |
| 7 | `IzpilditajaNosaukums` | text | Izpildītāja (piegādātāja) nosaukums |
| 8 | `IzpilditajaRegNo` | text | Izpildītāja reģistrācijas numurs |

#### AF un 2014-2020

| Kolonna | Piezīme |
|---------|---------|
| `UzProjektuAttiecinamaSummaBezPvn` | Summas lauks nosaukts atšķirīgi (uz projektu attiecināmā summa) |

Pārējie lauki identiski.

> **KPVIS papildinformācija:** Iekšējā sistēmā iepirkumu sadaļa satur arī: CPV kodus, iepirkuma priekšmeta aprakstu, piedāvājumu skaitu, iepirkuma statusu, pārsūdzības informāciju, un saistību ar maksājumu pieprasījumiem.

---

### 4.9 Iepirkumu plāns

Projekta ietvaros plānotie iepirkumi.

| # | Kolonna | Tips | Apraksts |
|---|---------|------|----------|
| 1 | `ProjektaNumurs` | text | Projekta numurs (FK) |
| 2 | `IepirkumaLigumaPrieksmets` | text | Iepirkuma līguma priekšmets |
| 3 | `TiesiskaisRegulejums` | text | Tiesiskais regulējums (PIL/SPSIL/u.c.) |
| 4 | `PlanotaIepirkumaProcedura` | text | Plānotā iepirkuma procedūra |
| 5 | `IepirkumaProcedurasIzsludinasanasTermins` | date/text | Iepirkuma procedūras izsludināšanas termiņš |

**Struktūra vienāda visos trīs periodos.**

---

### 4.10 Līgumu grozījumi

Projekta līguma grozījumu vēsture.

| # | Kolonna | Tips | Apraksts |
|---|---------|------|----------|
| 1 | `ProjektaNumurs` | text | Projekta numurs (FK) |
| 2 | `Numurs` | text | Grozījumu numurs |
| 3 | `SpekaStasanasDatums` | date | Spēkā stāšanās datums |
| 4 | `Statuss` | text | Grozījumu statuss |

**Struktūra vienāda visos trīs periodos.**

> **KPVIS papildinformācija:** Iekšējā sistēmā LG (līguma grozījumi) satur: grozījumu pamatojumu, grozījumu veidu, izmaiņas finansējumā, darbībās, rādītājos, īstenošanas termiņā un partneru sarakstā, kā arī pilnu apstiprināšanas statusu vēsturi.

---

### 4.11 Publicitātes pasākumi (tikai 2014-2020)

| # | Kolonna | Tips | Apraksts |
|---|---------|------|----------|
| 1 | `ProjektaNumurs` | text | Projekta numurs (FK) |
| 2 | `VeiktoPasakumuApraksts` | text | Veikto pasākumu apraksts |
| 3 | `VeiktoPasakumuIstenosanasPeriods` | text | Veikto pasākumu īstenošanas periods |
| 4 | `VeiktoPasakumuSkaits` | numeric | Veikto pasākumu skaits |

---

## 5. Atšķirības starp periodiem

### 5.1 Struktūras salīdzinājums

| Aspekts | 2021-2027 | AF | 2014-2020 |
|---------|-----------|-----|-----------|
| Hierarhija augstākais līmenis | SAM | Investīcija/Reforma | SAM |
| Atbildīgā iestāde | `AtbildigaIestade` | `NozaresMinistrija` | `AtbildigaIestade` |
| Projekta svarīgums | StrategiskiSvarigs | StrategiskiSvarigs | IrLielais (lielais projekts) |
| Fonda lauks | `Fonds` | `EsFonds` | `EsFonds` |
| JNI finansējums | Nav | Nav | `Jni`, `JniFinansejums` |
| Līdzfinansējuma likme | `ESLidzfinansejumaLikme` | Nav | `PrioritaraVirzienaLidzfinansejumaLikme` |
| Mērķis/Kopsavilkums | Abi lauki | Tikai mērķis | Abi lauki |
| Mērķa grupa | Ir | Nav | Ir |
| Rādītāji | Apvienoti (iznākuma+rezultāta) | Apvienoti + kategorija + termiņš | Atsevišķi resursi |
| Rādītāju dzimumu dalījums | Ir | Nav | Nav |
| HP rādītāji | Rindu līmenī, 8 kol. | 2 fiksētas kolonnas | Nav |
| Publicitāte | Nav | Nav | Ir |
| Darbības un rezultāti | Nav (iekļauts rādītājos) | Nav | Ir |
| Iepirkumu summas lauks | `SummaBezPvn` | `UzProjektuAttiecinamaSummaBezPvn` | `UzProjektuAttiecinamaSummaBezPvn` |

### 5.2 ProjektaStatuss iespējamās vērtības

No KPVIS sistēmas zināms, ka projekta statuss var būt:
- Līgums (aktīvs projekts)
- Pabeigts
- Pēcuzraudzībā
- Pārtraukts
- Pārtraukts pēcuzraudzības periodā
- Noraidīts
- Atsaukts

---

## 6. Zināšanu bāzes papildinformācija

### 6.1 Kas ir KPVIS sistēmā, bet NAV atvērtajos datos

Šī informācija palīdz izprast kontekstu, lai gan nav tieši pieejama kā atvērtie dati:

| KPVIS sadaļa | Apraksts | Publiski? |
|--------------|----------|-----------|
| Projekta iesniegums (PI) | Pilna PI veidlapa ar detalizētiem laukiem | Daļēji (mērķis, kopsavilkums) |
| Finansēšanas plāns | Budžets pa gadiem un avotiem | Daļēji (kopsummas) |
| Budžeta kopsavilkums | Detalizētas izdevumu pozīcijas | Nē |
| MP detaļas | Maksājuma pieprasījuma pilna forma | Daļēji (datums + summa) |
| Dalībnieki (ESF) | ESF dalībnieku personas dati | Nē (anonimizēti KPVIS) |
| Neatbilstības | Konstatētās neatbilstības un atgūšana | Nē |
| Pārbaudes / Auditi | Pārbaužu un auditu ieraksti | Nē |
| Riska izvērtējums | Projekta risku novērtējums | Nē |
| Iepirkuma CPV kodi | Iepirkuma priekšmeta klasifikācija | Nē |
| Kontaktpersonu dati | Projekta kontaktpersonu informācija | Nē |
| Darbību audits | Lietotāju darbību vēsture | Nē |
| FS dokumenti | Finansējuma saņēmēja augšupielādētie dokumenti | Nē |
| Valsts atbalsts | De minimis un cits valsts atbalsts | Nē |
| Finanšu instrumenti (FI) | FI nolīgumi un pārbaudes | Nē |

### 6.2 ESF dalībnieku datu struktūra (KPVIS iekšējā, nav atvērtajos datos)

Lai gan šie dati nav publiski, to struktūra palīdz saprast ESF projektu kontekstu:

- 0.1-0.9: Dalībnieka identifikācija (vārds, personas kods, vecums, dzimums, adrese, darbavieta)
- 1.1-1.7: Dalības informācija (darbība, pasākums, datumi, kvalifikācija)
- 2: Statuss darba tirgū
- 3.1-3.6: Citas grupas (invaliditāte, trešo valstu valstspiederīgie, minoritātes, bezpajumtnieki, lauku apvidi)
- 4: Izglītības līmenis (ISCED 0-8)
- 5.1-5.4: Dati 4 nedēļas pēc dalības (darba meklēšana, izglītība, kvalifikācija, nodarbinātība)

### 6.3 Atlases veidi

| Vērtība | Apraksts |
|---------|----------|
| IPIA | Ierobežota projektu iesniegumu atlase |
| APIA | Atklāta projektu iesniegumu atlase |

---

## 7. Lietošanas scenāriji

### 7.1 Kurš uzņēmums ir piedalījies kādos projektos?

**Uzņēmums kā projekta iesniedzējs:**
```
projektu_saraksts WHERE IesniedzejaRegNo = '{reg_nr}'
```

**Uzņēmums kā sadarbības partneris:**
```
sadarbibas_partneri WHERE RegNr = '{reg_nr}'
→ JOIN projektu_saraksts ON ProjektaNumurs
```

**Uzņēmums kā iepirkuma izpildītājs (uzvarētājs):**
```
iepirkumu_ligumi WHERE IzpilditajaRegNo = '{reg_nr}'
→ JOIN projektu_saraksts ON ProjektaNumurs
```

### 7.2 Atrast visus projektus pēc horizontālā principa

**Pēc normalizācijas (vienots vaicājums abiem periodiem):**
```sql
SELECT p.projekta_numurs, p.projekta_nosaukums, p.periods, h.nosaukums AS hp_princips,
       h.sasniegta_kopa, h.mervieniba, h.vertiba_teksts
FROM hp_raditaji h
JOIN projekti p ON h.projekta_numurs = p.projekta_numurs
WHERE h.nosaukums ILIKE '%{meklējamais}%'
ORDER BY p.periods, p.projekta_numurs;
```
> Piezīme: AF datos `sasniegta_kopa` būs NULL, bet `vertiba_teksts` saturēs aprakstu.
> 2021-2027 datos `vertiba_teksts` būs NULL, bet `sasniegta_kopa` saturēs skaitlisku vērtību.
> 2014-2020 periodā HP rādītāji nav pieejami.

### 7.3 Projekta pilna informācija

```
1. projektu_saraksts WHERE ProjektaNumurs = '{nr}'
   → Mērķis, statuss, finanses, iesniedzējs
2. sadarbibas_partneri WHERE ProjektaNumurs = '{nr}'
   → Partneru saraksts
3. istenosanas_vietas WHERE ProjektaNumurs = '{nr}'
   → Kur projekts tiek īstenots
4. intervences_kategorijas WHERE ProjektaNumurs = '{nr}'
   → Tematiskā klasifikācija
5. raditaji WHERE ProjektaNumurs = '{nr}'
   → Rādītāju mērķi un sasniegumi
6. hp_raditaji WHERE ProjektaNumurs = '{nr}'
   → Horizontālo principu izpilde
7. veiktie_maksajumi WHERE ProjektaNumurs = '{nr}'
   → Maksājumu vēsture
8. iepirkumu_ligumi WHERE ProjektaNumurs = '{nr}'
   → Noslēgtie iepirkumu līgumi
9. iepirkumu_plans WHERE ProjektaNumurs = '{nr}'
   → Plānotie iepirkumi
10. ligumu_grozijumi WHERE ProjektaNumurs = '{nr}'
    → Līguma grozījumu vēsture
```

### 7.4 Reģionālā analīze

```
istenosanas_vietas WHERE Regions = '{regions}'
→ JOIN projektu_saraksts ON ProjektaNumurs
→ Summa: ProjektaKopejasIzmaksas, EsFonduLidzfinansejums
```

### 7.5 SAM/Pasākuma analīze

```
projektu_saraksts WHERE SamNumurs = '{sam_nr}'
   AND/OR PasakumaNumurs = '{pasakuma_nr}'
→ Projektu skaits, kopējais finansējums
→ JOIN raditaji → Rādītāju izpilde
```

### 7.6 Iepirkumu analīze

```
-- Visi iepirkumi konkrētā projektā
iepirkumu_ligumi WHERE ProjektaNumurs = '{nr}'

-- Konkrēta uzņēmuma visi iepirkumi visos projektos
iepirkumu_ligumi WHERE IzpilditajaRegNo = '{reg_nr}'
→ JOIN projektu_saraksts → Kuri projekti, kādi SAM
```

---

## 8. Tehniskie norādījumi

### 8.1 CSV failu raksturojums

| Parametrs | Vērtība |
|-----------|---------|
| Kodējums | UTF-8 ar BOM (Byte Order Mark) |
| Atdalītājs | Komats (,) |
| Teksta kvalifikators | Pēdiņas (") |
| Decimālais atdalītājs | Jāpārbauda (var būt komats vai punkts) |
| Datuma formāts | ISO (YYYY-MM-DD) vai DD.MM.YYYY |
| Rindu beigas | Jāpārbauda (CRLF vai LF) |
| BOM problēma | Pirmās kolonnas nosaukumā var būt BOM prefikss `﻿` |

### 8.2 Datu apstrādes ieteikumi

1. **BOM noņemšana:** Pirms apstrādes noņemt UTF-8 BOM no pirmās kolonnas nosaukuma
2. **Pēdiņu apstrāde:** Kolonnu nosaukumi var būt ietverti pēdiņās
3. **NULL vērtības:** Tukši lauki = NULL
4. **Datumu parsēšana:** Jāpārbauda konkrēto failu datumu formāts
5. **Finansiālās vērtības:** Jāpārbauda decimālais atdalītājs (. vai ,)
6. **Kodējums:** Latviešu diakritiskās zīmes (ā, č, ē, ģ, ī, ķ, ļ, ņ, š, ū, ž) ir UTF-8

### 8.3 ProjektaNumurs formāts

Projekta numura formāts: `X.X.X.X/XX/X/XXX` vai līdzīgs, kur cipari atbilst SAM/pasākuma/kārtas hierarhijai.

Piemērs: `1.1.1.1/23/A/001` nozīmē:
- Politikas mērķis 1
- SAM 1.1
- Pasākums 1.1.1
- Apakšpasākums 1.1.1.1
- Gads: 2023
- Atlases veids: A (atklāta)
- Projekta kārtas numurs: 001

---

## 9. CKAN API pieejas punkti

### 9.1 Datu kopu metadati

```
GET https://data.gov.lv/dati/api/3/action/package_show?id={dataset_id}
```

| Periods | Dataset ID |
|---------|------------|
| 2021-2027 | `eiropas-savienibas-fondu-21-27-perioda-lidzfinansetie-projekti` |
| AF | `eiropas-savienibas-atveselosanas-fonda-lidzfinansetie-projekti` |
| 2014-2020 | `es-lidzfinansetie-projekti` |

### 9.2 Organizācijas informācija

```
GET https://data.gov.lv/dati/api/3/action/organization_show?id=centrala-finansu-un-ligumu-agentura
```

### 9.3 Resursu lejupielāde

Resursu URL iegūstami no `package_show` atbildes `resources[].url` laukā.

---

## 10. Datu lejupielādes URL saraksts

### 10.1 ES fondu 2021-2027

| Resurss | Izmērs | URL |
|---------|--------|-----|
| Projektu saraksts | 13.9 MB | `https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/80aca232-54ad-4a9e-b1e3-c06623c1020b/download/es_fondu_projektu_saraksts.csv` |
| Sadarbības partneri | 98 KB | `https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/5d9b36b2-6ff4-44b7-8bb3-d99d8043a271/download/es_fondu_projektu_sadarbibas_partneri.csv` |
| Īstenošanas vietas | 283 KB | `https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/27733f45-ef48-41bf-9a9c-cc818ed9f32f/download/es_fondu_projektu_istenosanas_vietas.csv` |
| Intervences kategorijas | 242 KB | `https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/053c8c8f-461c-481f-99a6-c95b5ad18d57/download/es_fondu_projektu_intervences_kategorijas.csv` |
| Projektu rādītāji | 373 KB | `https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/70baa2e5-9f40-481e-a035-1fea0fe8fbec/download/es_fondu_projektu_raditaji.csv` |
| HP rādītāji | 280 KB | `https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/cd916da9-0506-49ca-8f57-9b5fdbf45e3d/download/es_fondu_projektu_hp_raditaji.csv` |
| Veiktie maksājumi | 57 KB | `https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/b4a9c3e9-4202-417f-b825-a2824e9f471b/download/es_fondu_projektu_veiktie_maksajumi.csv` |
| Iepirkumu līgumi | 492 KB | `https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/ce976d97-e701-42a0-8cb5-b2569c640186/download/es_fondu_projektu_iepirkumu_ligumi.csv` |
| Iepirkumu plāns | 351 KB | `https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/4f492e16-1d9f-43eb-aa83-16d0d9aadf33/download/es_fondu_projektu_iepirkumu_plans.csv` |
| Līgumu grozījumi | 101 KB | `https://data.gov.lv/dati/dataset/bfa55ed7-f58c-48c4-bf8e-cb7ff4f12b05/resource/9b1119fa-8127-496f-80a5-c37c05637619/download/es_fondu_projektu_ligumu_grozijumi.csv` |

### 10.2 Atveseļošanas fonds (AF)

| Resurss | Izmērs | URL |
|---------|--------|-----|
| Projektu saraksts | 2.9 MB | `https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/bfcae357-328c-423f-9835-215e7fd3db4e/download/es_fondu_projektu_saraksts.csv` |
| Sadarbības partneri | 101 KB | `https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/ad29f6bb-4183-4dd3-9b81-eb62c8959c92/download/es_fondu_projektu_sadarbibas_partneri.csv` |
| Īstenošanas vietas | 112 KB | `https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/fec77132-7058-4e28-b4fc-0772454b8041/download/es_fondu_projektu_istenosanas_vietas.csv` |
| Intervences kategorijas | 109 KB | `https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/12011b9b-9404-49d0-8e86-79a825968929/download/es_fondu_projektu_intervences_kategorijas.csv` |
| Projektu rādītāji | 543 KB | `https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/bc1797fa-f5d9-4da6-8d51-4ef258b050d3/download/es_fondu_projektu_raditaji.csv` |
| HP rādītāji | 83 KB | `https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/f379284d-55b3-466b-b2a4-1825aa489522/download/es_fondu_projektu_hp_raditaji.csv.csv` |
| Veiktie maksājumi | 114 KB | `https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/69b685a4-9b44-4664-b1ba-0ffed7addfbd/download/es_fondu_projektu_veiktie_maksajumi.csv` |
| Iepirkumu līgumi | 169 KB | `https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/9fd9a783-325f-46e0-b699-26eea3f85fe4/download/es_fondu_projektu_iepirkumu_ligumi.csv` |
| Iepirkumu plāns | 207 KB | `https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/2e9a37ca-f9da-441e-952d-99602fffc759/download/es_fondu_projektu_iepirkumu_plans.csv` |
| Līgumu grozījumi | 69 KB | `https://data.gov.lv/dati/dataset/588f2204-ad9a-4576-bdf0-23cf5ca0bed0/resource/47276bfd-21bb-4ba7-85cc-7ab4c278e3ca/download/es_fondu_projektu_ligumu_grozijumi.csv` |

### 10.3 ES fondu 2014-2020

| Resurss | Izmērs | URL |
|---------|--------|-----|
| Projektu saraksts | 13.1 MB | `https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/9c2d6bf2-41a4-4a58-a5ba-3a4ad6d7e79f/download/es_fondu_projektu_saraksts.csv` |
| Sadarbības partneri | 862 KB | `https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/12f8a44f-e1a9-4f7e-8a32-7f472ac28de8/download/es_fondu_projektu_sadarbibas_partneri.csv` |
| Īstenošanas vietas | 601 KB | `https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/35da9d99-7750-4be8-85d9-4aaa920d4583/download/es_fondu_projektu_istenosanas_vietas.csv` |
| Intervences kategorijas | 1.9 MB | `https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/86cff961-1ec7-47e5-aad8-b5a9da5b8bf5/download/es_fondu_projektu_intervences_kategorijas.csv` |
| Publicitātes pasākumi | 4.6 MB | `https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/00005914-0971-4b11-b99a-4694be2f7177/download/es_fondu_projektu_publicitates_pasakumi.csv` |
| Iznākuma rādītāji | 128 KB | `https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/4a008b7d-de8b-4d87-890f-9c0189842591/download/es_fondu_projektu_iznakuma_raditaji.csv` |
| Darbības un rezultāti | 2.3 MB | `https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/91757732-95a8-477a-ab76-11bdb0431e29/download/es_fondu_projektu_darbibas_un_rezultati.csv` |
| Veiktie maksājumi | 171 KB | `https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/8ce38e54-41ee-4532-972d-ddb5df190323/download/es_fondu_projektu_veiktie_maksajumi.csv` |
| Iepirkumu līgumi | 8.6 MB | `https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/3eb18493-11bf-495c-b609-40fea4a27244/download/es_fondu_projektu_iepirkumu_ligumi.csv` |
| Iepirkumu plāns | 2.6 MB | `https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/3595e3d1-81a8-4c24-9afe-303ab0d47653/download/es_fondu_projektu_iepirkumu_plans.csv` |
| Līgumu grozījumi | 574 KB | `https://data.gov.lv/dati/dataset/4ce3df9e-b3c4-4373-af8c-afb1dc6a9a61/resource/fd3cf8b1-608b-4b7c-866a-4641710b83df/download/es_fondu_projektu_ligumu_grozijumi.csv` |

---

## 11. Datu normalizācijas ieteikumi

### 11.1 Galvenais lēmums: viena tabula vai atsevišķas tabulas pa periodiem?

**Ieteikums: Viena vienota tabula ar `periods` kolonnu.**

Pamatojums:

| Kritērijs | Atsevišķas tabulas | Viena tabula + `periods` |
|-----------|-------------------|--------------------------|
| Vaicājums "kurš uzņēmums visos projektos?" | JOIN 3 tabulas | Viens SELECT |
| Vaicājums "visi projekti reģionā?" | UNION ALL 3 tabulas | WHERE ar filtrēšanu |
| Kolonnu atšķirības | Katrai tabulai savas | NULL perioda-specifiskos laukos |
| Datu integritāte | PK unikāls katrā tabulā | PK unikāls globāli (projekta numurā jau ir perioda konteksts) |
| Piemērotība analīzei | Sarežģītāk, jo katru reizi UNION | Vienkārši, filtrē ar WHERE |
| Uzturēšana | 3x ETL loģika | 1x ETL loģika ar mappingu |

Projekta numuri ir globāli unikāli (tos piešķir KPVIS sistēma), tāpēc nav risku, ka numuri pārklāsies starp periodiem. Perioda-specifiskos laukus (piem. `Jni` — tikai 2014-2020) var droši atstāt kā NULL citu periodu ierakstiem.

Šis pats princips attiecas uz **visām** saistītajām tabulām (partneri, vietas, rādītāji u.c.) — ja galvenā tabula ir apvienota, arī pakārtotās tabulas apvieno vienā.

---

### 11.2 Kolonnu nosaukumu vienādošanas tabula (mapping)

Tabulā dotas visas atšķirības un ieteiktais normalizētais nosaukums.

#### Projektu saraksts — kolonnas, kas prasa vienādošanu

| Normalizētais nosaukums | 2021-2027 (avots) | AF (avots) | 2014-2020 (avots) | Piezīmes |
|-------------------------|-------------------|------------|-------------------|----------|
| `periods` | — | — | — | **Jauna kolonna.** Vērtības: `2021-2027`, `AF`, `2014-2020` |
| `programmas_numurs` | `SamNumurs` | `InvesticijasReformasNumurs` | `SamNumurs` | Augstākā hierarhijas līmeņa numurs. AF gadījumā — investīcijas/reformas numurs |
| `programmas_nosaukums` | `SamNosaukums` | `InvesticijasReformasNosaukums` | `SamNosaukums` | Augstākā hierarhijas līmeņa nosaukums |
| `pasakuma_numurs` | `PasakumaNumurs` | `PasakumaNumurs` | `PasakumaNumurs` | Vienāds visos periodos |
| `pasakuma_nosaukums` | `PasakumaNosaukums` | `PasakumaNosaukums` | `PasakumaNosaukums` | Vienāds visos periodos |
| `atbildiga_iestade` | `AtbildigaIestade` | `NozaresMinistrija` | `AtbildigaIestade` | AF lieto citu nosaukumu — normalizēt |
| `projekta_nosaukums` | `ProjektaNosaukums` | `ProjektaNosaukums` | `ProjektaNosaukums` | Vienāds |
| `projekta_numurs` | `ProjektaNumurs` | `ProjektaNumurs` | `ProjektaNumurs` | **PK.** Vienāds |
| `ir_strategisks` | `ProjektsIrStrategiskiSvarigs` | `ProjektsIrStrategiskiSvarigs` | `ProjektsIrLielais` | 2014-2020: "lielais projekts" ≈ "stratēģiski svarīgs" (semantiski līdzīgi, abi norāda uz īpašu projekta statusu) |
| `pvn_ir_attiecinamas` | `PvnIrAttiecinamasIzmaksas` | `PvnIrAttiecinamasIzmaksas` | `PvnIrAttiecinamasIzmaksas` | Vienāds |
| `ir_ppp` | `ProjektsTiekIstenotsSaskanaAr...` | `ProjektsTiekIstenotsSaskanaAr...` | `ProjektsTiekIstenotsSaskanaAr...` | Vienāds, tikai saīsināt |
| `atlases_veids` | `AtlasesVeids` | `AtlasesVeids` | `AtlasesVeids` | Vienāds |
| `pecuzraudzibas_periods` | `PecuzraudzibasPeriodsGados` | `PecuzraudzibasPeriodsGados` | `PecuzraudzibasPeriodsGados` | Vienāds |
| `nace_kods` | `ProjektaklasifikacijaNACE` | `ProjektaklasifikacijaNACE` | `ProjektaKlasifikacijaNACE` | Uzmanību: `klasifikacija` vs `Klasifikacija` (case atšķirība) |
| `iesniedzeja_nosaukums` | `IesniedzejaNosaukums` | `IesniedzejaNosaukums` | `IesniedzejaNosaukums` | Vienāds |
| `iesniedzeja_reg_nr` | `IesniedzejaRegNo` | `IesniedzejaRegNo` | `IesniedzejaRegNo` | Vienāds |
| `iesniedzeja_adrese` | `IesniedzejaJuridiskaAdrese` | `IesniedzejaJuridiskaAdrese` | `IesniedzejaJuridiskaAdrese` | Vienāds |
| `fs_epasts` | `FinansejumaSanemejaEpasts` | `FinansejumaSanemejaEpasts` | `FinansejumaSanemejaEpasts` | Vienāds |
| `fs_vietne` | `FinansejumaSanemejaTimeklaVietne` | `FinansejumaSanemejaTimeklaVietne` | `FinansejumaSanemejaTimeklaVietne` | Vienāds |
| `iesniedzeja_tips` | `ProjektaIesniedzejaTips` | `ProjektaIesniedzejaTips` | `ProjektaIesniedzejaTips` | Vienāds |
| `ir_vbfi` | `IrValstsBudzetaFinansetaInstitucija` | `IrValstsBudzetaFinansetaInstitucija` | `IrValstsBudzetaFinansetaInstitucija` | Vienāds |
| `statuss` | `ProjektaStatuss` | `ProjektaStatuss` | `ProjektaStatuss` | Vienāds |
| `liguma_datums` | `LigumaNoslegsanasDatums` | `LigumaNoslegsanasDatums` | `LigumaNoslegsanasDatums` | Vienāds |
| `sakuma_datums` | `ProjektaIeviesanasSakumaDatums` | `SakumaDatums` | `SakumaDatums` | **Nesaskan.** 2021-2027 ir garāks nosaukums |
| `beigu_datums` | `ProjektaIeviesanasBeiguDatums` | `BeiguDatums` | `BeiguDatums` | **Nesaskan.** 2021-2027 ir garāks nosaukums |
| `kopsavilkums` | `KopsavilkumsKasPublicejams...` | — (nav) | `Kopsavilkums` | **Nesaskan.** 2021-2027 ir ļoti garš nosaukums; AF nav vispār |
| `merkis` | `ProjektaMerkis` | `ProjektaMerkis` | — (nav atsevišķi, daļēji iekļauts kopsavilkumā) | AF un 2021-2027 ir atsevišķs lauks; 2014-2020 — jāpārbauda |
| `merka_grupa` | `ProjektaMerkaGrupa` | — (nav) | `MerkaGrupa` | **Nesaskan.** AF nav; 2014-2020 saīsināts nosaukums |
| `fonds` | `Fonds` | `EsFonds` | `EsFonds` | **Nesaskan.** 2021-2027: `Fonds`, pārējie: `EsFonds` |
| `kopejais_finansejums` | `ProjektaKopejasIzmaksas` | `KopejaisFinansejums` | `KopejaisFinansejums` | **Nesaskan.** 2021-2027: "Kopējās izmaksas", pārējie: "Kopējais finansējums" |
| `kopejais_attiecinamais` | `KopejaisAttiecinamaisFinansejums` | `KopejaisAttiecinamaisFinansejums` | `KopejaisAttiecinamaisFinansejums` | Vienāds |
| `es_lidzfinansejums` | `ProjektamPieskirtaisESFonduLidzfinansejums` | `EsFonduLidzfinansejums` | `EsFonduLidzfinansejums` | **Nesaskan.** 2021-2027 ir ļoti garš nosaukums |
| `nacionalais_publiskais` | `NacionalaisPubliskaisFinansejums` | `NacionalaisPubliskaisFinansejums` | `NacionalaisPubliskaisFinansejums` | Vienāds |
| `nacionalais_privatais` | `NacionalaisPrivataisFinansejums` | `NacionalaisPrivataisFinansejums` | `NacionalaisPrivataisFinansejums` | Vienāds |
| `lidzfinansejuma_likme` | `ESLidzfinansejumaLikme` | — (nav) | `PrioritaraVirzienaLidzfinansejumaLikme` | **Nesaskan.** Dažādi nosaukumi, AF nav vispār |
| `jni` | — (nav) | — (nav) | `Jni` | Tikai 2014-2020 |
| `jni_finansejums` | — (nav) | — (nav) | `JniFinansejums` | Tikai 2014-2020 |
| `datu_atjauninasanas_datums` | `PedejasDatuAtjauninasanasDatums` | `PedejasDatuAtjauninasanasDatums` | `PedejasDatuAtjauninasanasDatums` | Vienāds |

#### Iepirkumu līgumi — vienīgā nozīmīgā atšķirība

| Normalizētais nosaukums | 2021-2027 (avots) | AF (avots) | 2014-2020 (avots) |
|-------------------------|-------------------|------------|-------------------|
| `summa_bez_pvn` | `SummaBezPvn` | `UzProjektuAttiecinamaSummaBezPvn` | `UzProjektuAttiecinamaSummaBezPvn` |

Pārējās kolonnas visās 3 datu kopās ir identiskas.

#### Intervences kategorijas — neliela atšķirība AF

| Normalizētais nosaukums | 2021-2027 | AF | 2014-2020 |
|-------------------------|-----------|-----|-----------|
| `procenti_vai_kategorija` | `Procenti` | `Kategorija` | `Procenti` |

AF periodā 4. kolonna ir `Kategorija` (dimensijas nosaukums), nevis `Procenti`. Normalizējot, var pievienot abas kolonnas (`procenti` + `kategorija`) un aizpildīt atbilstoši.

#### Rādītāji — būtiskas strukturālas atšķirības

| Normalizētais nosaukums | 2021-2027 | AF | 2014-2020 |
|-------------------------|-----------|-----|-----------|
| `sasniegta_vertiba_sievietem` | `SasniegtaVertibaSievietem` | — (nav) | — (nav) |
| `sasniegta_vertiba_viriesiem` | `SasniegtaVertibaViriesiem` | — (nav) | — (nav) |
| `kategorija` | — (nav) | `Kategorija` | — (nav) |
| `planotais_termins` | — (nav) | `PlanotaisSasniegsanasTermins` | — (nav) |
| `sasniegta_vertiba` | `SasniegtaVertiba` | `SasniegtaVertiba` | — (nav, tikai plānotā vērtība) |

2014-2020 iznākuma rādītājos nav `SasniegtaVertiba` — ir tikai plānotā vērtība. Darbības un rezultāti ir atsevišķā tabulā ar brīvā teksta struktūru.

---

### 11.3 Normalizēta datubāzes shēma (ieteikums)

```sql
-- ============================================================
-- Galvenā tabula: visi projekti no visiem periodiem
-- ============================================================
CREATE TABLE projekti (
    projekta_numurs       TEXT PRIMARY KEY,
    periods               TEXT NOT NULL,  -- '2021-2027' | 'AF' | '2014-2020'

    -- Hierarhija / programma
    programmas_numurs     TEXT,           -- SAM vai Investīcijas/Reformas Nr.
    programmas_nosaukums  TEXT,
    pasakuma_numurs       TEXT,
    pasakuma_nosaukums    TEXT,
    atbildiga_iestade     TEXT,           -- ministrija

    -- Projekta identifikācija
    projekta_nosaukums    TEXT,
    ir_strategisks        BOOLEAN,
    pvn_ir_attiecinamas   BOOLEAN,
    ir_ppp                BOOLEAN,
    atlases_veids         TEXT,           -- IPIA / APIA
    pecuzraudzibas_periods INTEGER,
    nace_kods             TEXT,

    -- Iesniedzējs / Finansējuma saņēmējs
    iesniedzeja_nosaukums TEXT,
    iesniedzeja_reg_nr    TEXT,
    iesniedzeja_adrese    TEXT,
    fs_epasts             TEXT,
    fs_vietne             TEXT,
    iesniedzeja_tips      TEXT,
    ir_vbfi               BOOLEAN,

    -- Statuss un datumi
    statuss               TEXT,
    liguma_datums         DATE,
    sakuma_datums         DATE,
    beigu_datums          DATE,

    -- Apraksts
    kopsavilkums          TEXT,
    merkis                TEXT,
    merka_grupa           TEXT,

    -- Finanses
    fonds                 TEXT,           -- ERAF / KF / ESF+ / TPF / RRF
    kopejais_finansejums  NUMERIC(15,2),
    kopejais_attiecinamais NUMERIC(15,2),
    es_lidzfinansejums    NUMERIC(15,2),
    nacionalais_publiskais NUMERIC(15,2),
    nacionalais_privatais NUMERIC(15,2),
    lidzfinansejuma_likme NUMERIC(5,2),

    -- Perioda-specifiski lauki
    jni                   TEXT,           -- tikai 2014-2020
    jni_finansejums       NUMERIC(15,2),  -- tikai 2014-2020

    -- Metadati
    datu_atjauninasanas_datums DATE
);

-- projekta_numurs ir PRIMARY KEY → automātiski indeksēts.
-- Papildu indeksi filtrēšanai un eksportam:
CREATE INDEX idx_projekti_periods  ON projekti(periods);
CREATE INDEX idx_projekti_reg_nr   ON projekti(iesniedzeja_reg_nr);  -- eksportam (skat. 12.2 sadaļu)
CREATE INDEX idx_projekti_fonds    ON projekti(fonds);
CREATE INDEX idx_projekti_sam      ON projekti(programmas_numurs);
CREATE INDEX idx_projekti_statuss  ON projekti(statuss);

-- ============================================================
-- Sadarbības partneri (struktūra vienāda visos periodos)
-- ============================================================
CREATE TABLE sadarbibas_partneri (
    id                    SERIAL PRIMARY KEY,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    nosaukums             TEXT,
    reg_nr                TEXT,
    adrese                TEXT
);

CREATE INDEX idx_partneri_projekts ON sadarbibas_partneri(projekta_numurs);
CREATE INDEX idx_partneri_reg_nr ON sadarbibas_partneri(reg_nr);  -- eksportam

-- ============================================================
-- Īstenošanas vietas (struktūra vienāda visos periodos)
-- ============================================================
CREATE TABLE istenosanas_vietas (
    id                    SERIAL PRIMARY KEY,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    adrese                TEXT,
    kadastra_numurs       TEXT,
    regions               TEXT
);

CREATE INDEX idx_vietas_projekts ON istenosanas_vietas(projekta_numurs);
CREATE INDEX idx_vietas_regions  ON istenosanas_vietas(regions);

-- ============================================================
-- Intervences kategorijas (normalizēta — abas 4. kolonnas)
-- ============================================================
CREATE TABLE intervences_kategorijas (
    id                    SERIAL PRIMARY KEY,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    kods                  TEXT,
    nosaukums             TEXT,
    procenti              NUMERIC(5,2),  -- 2021-2027 un 2014-2020
    kategorija            TEXT           -- AF (dimensijas nosaukums)
);

CREATE INDEX idx_interv_projekts ON intervences_kategorijas(projekta_numurs);

-- ============================================================
-- Rādītāji (apvienota tabula — visu periodu rādītāji)
-- ============================================================
CREATE TABLE raditaji (
    id                    SERIAL PRIMARY KEY,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    nosaukums             TEXT,
    raditaja_veids        TEXT,           -- iznākuma / rezultāta
    planota_vertiba       NUMERIC,
    sasniegta_vertiba     NUMERIC,        -- NULL ja nav datu (2014-2020)
    sasniegta_sievietem   NUMERIC,        -- tikai 2021-2027
    sasniegta_viriesiem   NUMERIC,        -- tikai 2021-2027
    mervieniba            TEXT,
    kategorija            TEXT,           -- tikai AF
    planotais_termins     DATE            -- tikai AF
);

CREATE INDEX idx_raditaji_projekts ON raditaji(projekta_numurs);

-- ============================================================
-- HP rādītāji (normalizēta — rindu formāts visos periodos)
-- ============================================================
-- NB: AF datus pārveidot no kolonnu formāta (2 kolonnas) uz rindu formātu
-- AF: 62 projekti × 2 HP principi → līdz 124 rindām (kvalitatīvs teksts kolonnā vertiba_teksts)
-- 2021-2027: 1183 rindas ar kvantitatīviem rādītājiem (20 dažādi nosaukumi)
-- 2014-2020: HP rādītāji nav pieejami
CREATE TABLE hp_raditaji (
    id                    SERIAL PRIMARY KEY,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    nosaukums             TEXT NOT NULL,  -- HP principa/rādītāja nosaukums
    raditaja_veids        TEXT,           -- tikai 2021-2027
    planota_vertiba       NUMERIC,        -- tikai 2021-2027
    sasniegta_vertiba     NUMERIC,        -- tikai 2021-2027
    sasniegta_sievietem   NUMERIC,        -- tikai 2021-2027
    sasniegta_viriesiem   NUMERIC,        -- tikai 2021-2027
    mervieniba            TEXT,           -- tikai 2021-2027
    vertiba_teksts        TEXT            -- AF: dzimumu līdztiesības un DNSH teksta vērtības
);

CREATE INDEX idx_hp_projekts ON hp_raditaji(projekta_numurs);

-- ============================================================
-- Veiktie maksājumi (struktūra vienāda visos periodos)
-- ============================================================
CREATE TABLE maksajumi (
    id                    SERIAL PRIMARY KEY,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    datums                DATE,
    summa                 NUMERIC(15,2)
);

CREATE INDEX idx_maksajumi_projekts ON maksajumi(projekta_numurs);

-- ============================================================
-- Iepirkumu līgumi (normalizēta summas kolonna)
-- ============================================================
CREATE TABLE iepirkumu_ligumi (
    id                    SERIAL PRIMARY KEY,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    proceduras_veids      TEXT,
    proceduras_nr         TEXT,
    izsludinasanas_datums DATE,
    lemuma_datums         DATE,
    summa_bez_pvn         NUMERIC(15,2),
    izpilditaja_nosaukums TEXT,
    izpilditaja_reg_nr    TEXT
);

CREATE INDEX idx_iepirkumi_projekts ON iepirkumu_ligumi(projekta_numurs);
CREATE INDEX idx_iepirkumi_izpilditajs ON iepirkumu_ligumi(izpilditaja_reg_nr);  -- eksportam

-- ============================================================
-- Iepirkumu plāns (struktūra vienāda visos periodos)
-- ============================================================
CREATE TABLE iepirkumu_plans (
    id                    SERIAL PRIMARY KEY,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    liguma_prieksmets     TEXT,
    tiesiskais_regulejums TEXT,
    planota_procedura     TEXT,
    izsludinasanas_termins TEXT
);

CREATE INDEX idx_iep_plans_projekts ON iepirkumu_plans(projekta_numurs);

-- ============================================================
-- Līgumu grozījumi (struktūra vienāda visos periodos)
-- ============================================================
CREATE TABLE ligumu_grozijumi (
    id                    SERIAL PRIMARY KEY,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    numurs                TEXT,
    speka_stasanas_datums DATE,
    statuss               TEXT
);

CREATE INDEX idx_grozijumi_projekts ON ligumu_grozijumi(projekta_numurs);

-- ============================================================
-- Publicitātes pasākumi (tikai 2014-2020)
-- ============================================================
CREATE TABLE publicitates_pasakumi (
    id                    SERIAL PRIMARY KEY,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    apraksts              TEXT,
    istenosanas_periods   TEXT,
    skaits                INTEGER
);

CREATE INDEX idx_public_projekts ON publicitates_pasakumi(projekta_numurs);

-- ============================================================
-- Darbības un rezultāti (tikai 2014-2020)
-- ============================================================
CREATE TABLE darbibas_un_rezultati (
    id                    SERIAL PRIMARY KEY,
    projekta_numurs       TEXT NOT NULL REFERENCES projekti(projekta_numurs),
    planotas_darbibas     TEXT,
    planotie_rezultati    TEXT,
    rezultatu_skaits      NUMERIC,
    rezultatu_mervieniba  TEXT,
    veiktie_pasakumi      TEXT
);

CREATE INDEX idx_darbibas_projekts ON darbibas_un_rezultati(projekta_numurs);

-- ============================================================
-- AI bagātinātais saturs (nav atvērto datu daļa)
-- ============================================================
-- Apzināti BEZ foreign key uz projekti, lai tabula izdzīvotu pie
-- build_db.py rebuild (kad atvērto datu tabulas tiek dzēstas un
-- pārveidotas). Orphan cleanup pēc rebuild notiek build_db.py beigās.
CREATE TABLE ai_enrichments (
    projekta_numurs TEXT PRIMARY KEY,
    apraksts        TEXT,           -- 2-3 teikumu AI apraksts (Claude)
    merkis_md       TEXT,           -- Markdown formatējums no projekti.merkis
    kopsavilkums_md TEXT,           -- Markdown formatējums no projekti.kopsavilkums
    merka_grupa_md  TEXT,           -- Markdown formatējums no projekti.merka_grupa
    updated_at      TEXT            -- ISO 8601 pēdējās ģenerēšanas laiks
);
```

---

### 11.4 ETL transformāciju kopsavilkums

Kolonnu pārsaukšanas noteikumi importa laikā:

```
# === PROJEKTU SARAKSTS ===

# Vienādi visos periodos (tikai pārsaukt uz snake_case):
ProjektaNumurs           → projekta_numurs
PasakumaNumurs           → pasakuma_numurs
PasakumaNosaukums        → pasakuma_nosaukums
ProjektaNosaukums        → projekta_nosaukums
PvnIrAttiecinamasIzmaksas → pvn_ir_attiecinamas
AtlasesVeids             → atlases_veids
PecuzraudzibasPeriodsGados → pecuzraudzibas_periods
IesniedzejaNosaukums     → iesniedzeja_nosaukums
IesniedzejaRegNo         → iesniedzeja_reg_nr
IesniedzejaJuridiskaAdrese → iesniedzeja_adrese
FinansejumaSanemejaEpasts → fs_epasts
FinansejumaSanemejaTimeklaVietne → fs_vietne
ProjektaIesniedzejaTips  → iesniedzeja_tips
IrValstsBudzetaFinansetaInstitucija → ir_vbfi
ProjektaStatuss          → statuss
LigumaNoslegsanasDatums  → liguma_datums
KopejaisAttiecinamaisFinansejums → kopejais_attiecinamais
NacionalaisPubliskaisFinansejums → nacionalais_publiskais
NacionalaisPrivataisFinansejums → nacionalais_privatais
PedejasDatuAtjauninasanasDatums → datu_atjauninasanas_datums

# Nesaskanīgi — jāmappē atkarībā no perioda:
SamNumurs (2021-2027, 2014-2020) }
InvesticijasReformasNumurs (AF)  } → programmas_numurs

SamNosaukums (2021-2027, 2014-2020) }
InvesticijasReformasNosaukums (AF)  } → programmas_nosaukums

AtbildigaIestade (2021-2027, 2014-2020) }
NozaresMinistrija (AF)                 } → atbildiga_iestade

ProjektsIrStrategiskiSvarigs (2021-2027, AF) }
ProjektsIrLielais (2014-2020)                } → ir_strategisks

ProjektaIeviesanasSakumaDatums (2021-2027) }
SakumaDatums (AF, 2014-2020)               } → sakuma_datums

ProjektaIeviesanasBeiguDatums (2021-2027) }
BeiguDatums (AF, 2014-2020)               } → beigu_datums

KopsavilkumsKas... (2021-2027) }
Kopsavilkums (2014-2020)       } → kopsavilkums
(AF — NULL)

ProjektaMerkis (2021-2027, AF) → merkis
(2014-2020 — var būt NULL vai parsēt no kopsavilkuma)

ProjektaMerkaGrupa (2021-2027) }
MerkaGrupa (2014-2020)         } → merka_grupa
(AF — NULL)

Fonds (2021-2027)   }
EsFonds (AF, 2014-2020) } → fonds

ProjektaKopejasIzmaksas (2021-2027) }
KopejaisFinansejums (AF, 2014-2020) } → kopejais_finansejums

ProjektamPieskirtaisESFonduLidzfinansejums (2021-2027) }
EsFonduLidzfinansejums (AF, 2014-2020)                 } → es_lidzfinansejums

ESLidzfinansejumaLikme (2021-2027)              }
PrioritaraVirzienaLidzfinansejumaLikme (2014-2020) } → lidzfinansejuma_likme
(AF — NULL)

ProjektaklasifikacijaNACE (2021-2027, AF) }
ProjektaKlasifikacijaNACE (2014-2020)     } → nace_kods
# Uzmanību: case atšķirība "klasifikacija" vs "Klasifikacija"

ProjektsTiekIstenotsSaskanaAr... → ir_ppp
# Garš nosaukums visos periodos — vienkārši saīsināt

# === IEPIRKUMU LĪGUMI ===
SummaBezPvn (2021-2027)                    }
UzProjektuAttiecinamaSummaBezPvn (AF, 2014-2020) } → summa_bez_pvn
```

---

### 11.5 Papildu normalizācijas ieteikumi

#### BOM noņemšana
Visos CSV failos (izņemot dažus projektu sarakstus) pirmās kolonnas nosaukumā ir UTF-8 BOM prefikss (`﻿`) un pēdiņas. ETL procesā tas jānotīra:
```python
col = col.strip('\ufeff').strip('"')
```

#### Organizāciju normalizācija (ja vēlams papildus)
Ja mērķis ir veidot organizāciju reģistru, var izveidot atsevišķu tabulu:
```sql
CREATE TABLE organizacijas (
    reg_nr    TEXT PRIMARY KEY,
    nosaukums TEXT,
    adrese    TEXT
);
```
Un aizpildīt to no 3 avotiem: `iesniedzeja_reg_nr` + `nosaukums` no projektu saraksta, `reg_nr` no sadarbības partneriem, un `izpilditaja_reg_nr` + `nosaukums` no iepirkumu līgumiem. Tas ļaus vaicāt "Visos kādos kontekstos organizācija X ir iesaistīta ES fondu projektos?"

#### AF HP rādītāju transpozīcija — detalizēta analīze

> **Svarīgi:** Faktisko datu analīze atklāja, ka sākotnējais pieņēmums (vienkāršas "Jā/Nē" vērtības)
> bija nepareizs. AF HP kolonnas satur **garus naratīvus tekstus** (vidēji 416 un 772 rakstzīmes),
> kas apraksta, kā projekts ievērojis attiecīgo principu. Tas fundamentāli maina transpozīcijas pieeju.

##### Faktiskie dati (analīze veikta 2026-02-21)

**AF HP rādītāji (`hp_af.csv`):**
- 62 projekti, katram 1 rinda ar 3 kolonnām
- `DzimumuLidztiesibaUnVienlidzigasIespejas` — teksta garums: 3–3577 rakstzīmes (vid. 416)
- `NenodaritButiskuKaitejumu` — teksta garums: 3–4306 rakstzīmes (vid. 772)
- 2 projekti ar "N/A" vērtību abās kolonnās
- 27 projekti ar īsāku (<100 rakstzīmju) dzimumu līdztiesības aprakstu
- AF HP aptver tikai 62 no 432 AF projektiem (14.4%)

**2021-2027 HP rādītāji (`hp_2127.csv`):**
- 1183 rindas, 587 unikāli projekti (vidēji ~2 rindas uz projektu)
- 20 dažādi rādītāju nosaukumi (`Nosaukums`), visi kvantificējami
- 1 `RaditajaVeids` vērtība: "Vienlīdzība, iekļaušana, nediskriminācija un pamattiesību ievērošana"
- Skaitliskas vērtības: `PlanotaVertiba` (0–19500), `SasniegtaVertibaKopa` (0–284)
- Dzimumu sadalījums pieejams tikai 22 no 1183 rindām
- 2021-2027 HP aptver 587 no 1116 projektiem (52.6%)

**2014-2020:** HP rādītāju resurss **neeksistē** — nav atsevišķa HP faila

##### Fundamentālā atšķirība starp periodiem

| Aspekts | AF | 2021-2027 |
|---------|-----|-----------|
| **Datu tips** | Kvalitatīvs (naratīvs teksts) | Kvantitatīvs (skaitļi) |
| **HP kategorijas** | 2: Dzimumu līdztiesība, DNSH | 1: Vienlīdzība/iekļaušana/nediskriminācija |
| **Rādītāji** | Nav (tikai apraksts) | 20 specifiski, mērāmi rādītāji |
| **Vērtības** | Brīvs teksts (3–4306 rakstzīmes) | Skaitliskas (ar mērvienību) |
| **Struktūra** | 1 rinda × 2 kolonnas per projektu | N rindas × 8 kolonnas per projektu |
| **Pārklājums** | 14.4% AF projektu | 52.6% 2021-2027 projektu |

##### Transpozīcijas pieeja

Tā kā AF un 2021-2027 HP dati ir **kvalitatīvi vs kvantitatīvi**, pilna strukturāla unifikācija
nav iespējama. Ieteicamā pieeja — **rindu formāta transpozīcija ar teksta lauku**:

```
AF avota rinda:
  ProjektaNumurs = "3.1.2.3.i.0/1/22/I/LM/001"
  DzimumuLidztiesibaUnVienlidzigasIespejas = "Lai nodrošinātu horizontālā principa..."
  NenodaritButiskuKaitejumu = "Lai nodrošinātu horizontālā principa..."

↓ transpozīcija (1 avota rinda → 2 mērķa rindas)

Rinda 1:
  projekta_numurs = "3.1.2.3.i.0/1/22/I/LM/001"
  nosaukums = "Dzimumu līdztiesība un vienlīdzīgas iespējas"
  raditaja_veids = NULL
  planota_vertiba = NULL
  sasniegta_kopa = NULL
  sasniegta_sievietem = NULL
  sasniegta_viriesiem = NULL
  mervieniba = NULL
  vertiba_teksts = "Lai nodrošinātu horizontālā principa..."

Rinda 2:
  projekta_numurs = "3.1.2.3.i.0/1/22/I/LM/001"
  nosaukums = "Nenodarīt būtisku kaitējumu (DNSH)"
  raditaja_veids = NULL
  planota_vertiba = NULL
  sasniegta_kopa = NULL
  sasniegta_sievietem = NULL
  sasniegta_viriesiem = NULL
  mervieniba = NULL
  vertiba_teksts = "Lai nodrošinātu horizontālā principa..."
```

##### ETL kods (Python)

```python
import csv

HP_COLUMN_MAP = {
    'DzimumuLidztiesibaUnVienlidzigasIespejas': 'Dzimumu līdztiesība un vienlīdzīgas iespējas',
    'NenodaritButiskuKaitejumu': 'Nenodarīt būtisku kaitējumu (DNSH)',
}

def transpose_af_hp(input_path: str) -> list[dict]:
    """Pārvērš AF HP kolonnu formātu uz rindu formātu."""
    rows = []
    with open(input_path, 'r', encoding='utf-8-sig') as f:
        for rec in csv.DictReader(f):
            pn = rec['ProjektaNumurs'].strip('"')
            for col_name, hp_nosaukums in HP_COLUMN_MAP.items():
                teksts = rec.get(col_name, '').strip()
                if teksts and teksts != 'N/A':
                    rows.append({
                        'projekta_numurs': pn,
                        'nosaukums': hp_nosaukums,
                        'raditaja_veids': None,
                        'planota_vertiba': None,
                        'sasniegta_sievietem': None,
                        'sasniegta_viriesiem': None,
                        'sasniegta_kopa': None,
                        'mervieniba': None,
                        'vertiba_teksts': teksts,
                    })
    return rows  # 62 projekti → līdz 124 rindām (mīnus N/A)
```

##### Vienotie vaicājumi pēc transpozīcijas

```sql
-- Atrast visus projektus, kam ir HP dati (abos periodos)
SELECT DISTINCT p.projekta_numurs, p.projekta_nosaukums, p.periods
FROM hp_raditaji h
JOIN projekti p ON h.projekta_numurs = p.projekta_numurs;

-- Atrast AF projektus, kas ievērojuši DNSH principu
SELECT p.projekta_numurs, p.projekta_nosaukums, h.vertiba_teksts
FROM hp_raditaji h
JOIN projekti p ON h.projekta_numurs = p.projekta_numurs
WHERE p.periods = 'AF'
  AND h.nosaukums LIKE '%kaitējumu%';

-- Atrast 2021-2027 projektus ar konkrētu HP rādītāju
SELECT p.projekta_numurs, h.nosaukums, h.planota_vertiba, h.sasniegta_kopa, h.mervieniba
FROM hp_raditaji h
JOIN projekti p ON h.projekta_numurs = p.projekta_numurs
WHERE p.periods = '2021-2027'
  AND h.nosaukums LIKE '%invaliditāt%';

-- Universāls HP meklētājs (darbojas abos periodos)
SELECT p.projekta_numurs, p.periods, h.nosaukums,
       COALESCE(CAST(h.sasniegta_kopa AS TEXT), h.vertiba_teksts) AS vertiba
FROM hp_raditaji h
JOIN projekti p ON h.projekta_numurs = p.projekta_numurs
WHERE h.nosaukums ILIKE '%{meklējamais}%';
```

#### 2014-2020 rādītāju apvienošana
2014-2020 periodā ir 2 atsevišķi resursi (iznākuma rādītāji + darbības un rezultāti). Importā:
- **Iznākuma rādītāji** → `raditaji` tabula ar `raditaja_veids = 'iznākuma'`
- **Darbības un rezultāti** → `darbibas_un_rezultati` tabula (patur atsevišķi, jo struktūra ir fundamentāli citādāka — brīvais teksts, nevis skaitliskas vērtības)

---

### 11.6 Kopsavilkuma tabula: kas jāvienādo, kas nav

| Resurss | Vai jāvienādo kolonnas? | Sarežģītība |
|---------|:-----------------------:|:-----------:|
| Projektu saraksts | **Jā — 16 kolonnas** | Augsta |
| Sadarbības partneri | Nē (identisks) | — |
| Īstenošanas vietas | Nē (identisks) | — |
| Intervences kategorijas | Jā — 1 kolonna (`Procenti`↔`Kategorija`) | Zema |
| Rādītāji | Jā — strukturāli atšķirīgs pa periodiem | Augsta |
| HP rādītāji | **Jā** — AF kvalitatīvs teksts vs 2021-2027 kvantitatīvi; 2014-2020 nav HP | Augsta |
| Maksājumi | Nē (identisks) | — |
| Iepirkumu līgumi | Jā — 1 kolonna (`SummaBezPvn`↔`UzProjektuAttiecinama...`) | Zema |
| Iepirkumu plāns | Nē (identisks) | — |
| Līgumu grozījumi | Nē (identisks) | — |
| Publicitāte | N/A (tikai 2014-2020) | — |
| Darbības un rezultāti | N/A (tikai 2014-2020) | — |

---

## 12. SQLite datubāze (cfla.db)

Visi CSV resursu faili ir apvienoti vienā normalizētā SQLite datubāzē `cfla.db`
(~126 MB). Papildus atvērto datu tabulām datubāze satur arī `ai_enrichments`
tabulu ar AI ģenerētu bagātinātu saturu — tā ir apzināti atdalīta no atvērto
datu slāņa, lai izdzīvotu pie `build_db.py` rebuild.

### 12.1 Tabulu pārskats

Rindu skaits atjaunināts 2026-04-06. Faktiskais skaits var mainīties pēc
katra `build_db.py` izsaukuma, kad ielādē svaigus CSV failus no data.gov.lv.

**Atvērto datu tabulas (12) — tiek pārbūvētas no CSV katrā rebuild:**

| Tabula | Rindas | Kolonnas | Apraksts |
|--------|-------:|---------:|----------|
| `projekti` | 5187 | 38 | Galvenā projektu tabula (visi 3 periodi apvienoti) |
| `sadarbibas_partneri` | 9034 | 5 | Sadarbības partneri |
| `istenosanas_vietas` | 15356 | 5 | Projektu īstenošanas vietas |
| `intervences_kategorijas` | 17014 | 6 | Tematiskās intervences kategorijas |
| `raditaji` | 8531 | 11 | Projektu rādītāji |
| `hp_raditaji` | 1648 | 10 | Horizontālo principu rādītāji |
| `maksajumi` | 9864 | 4 | Veiktie maksājumi |
| `iepirkumu_ligumi` | 64901 | 9 | Iepirkumu līgumi |
| `iepirkumu_plans` | 16555 | 6 | Iepirkumu plāns |
| `ligumu_grozijumi` | 16888 | 5 | Līgumu grozījumi |
| `publicitates_pasakumi` | 7683 | 5 | Publicitātes pasākumi (tikai 2014-2020) |
| `darbibas_un_rezultati` | 4172 | 7 | Darbības un rezultāti (tikai 2014-2020) |

**AI bagātinātā satura tabula (1) — NETIEK dzēsta pie rebuild:**

| Tabula | Rindas | Kolonnas | Apraksts |
|--------|-------:|---------:|----------|
| `ai_enrichments` | 5186 | 6 | AI ģenerēti apraksti un Markdown formatējumi |

### 12.2 Indeksi

Indeksi DB tiek veidoti pēc divām vajadzībām:

**1. PRIMARY KEY (automātiskie):**
`projekti.projekta_numurs` un `ai_enrichments.projekta_numurs` ir
PRIMARY KEY — SQLite automātiski izveido `sqlite_autoindex_*` indeksu
ātrai meklēšanai pēc projekta numura.

**2. FK indeksi uz bērnu tabulām** — vajadzīgi JOIN-iem no `projekti`
uz saistītajām tabulām:

| Indekss | Tabula | Kolonna |
|---------|--------|---------|
| `idx_partneri_projekts` | `sadarbibas_partneri` | `projekta_numurs` |
| `idx_vietas_projekts` | `istenosanas_vietas` | `projekta_numurs` |
| `idx_interv_projekts` | `intervences_kategorijas` | `projekta_numurs` |
| `idx_raditaji_projekts` | `raditaji` | `projekta_numurs` |
| `idx_hp_projekts` | `hp_raditaji` | `projekta_numurs` |
| `idx_maksajumi_projekts` | `maksajumi` | `projekta_numurs` |
| `idx_iepirkumi_projekts` | `iepirkumu_ligumi` | `projekta_numurs` |
| `idx_iep_plans_projekts` | `iepirkumu_plans` | `projekta_numurs` |
| `idx_grozijumi_projekts` | `ligumu_grozijumi` | `projekta_numurs` |
| `idx_public_projekts` | `publicitates_pasakumi` | `projekta_numurs` |
| `idx_darbibas_projekts` | `darbibas_un_rezultati` | `projekta_numurs` |

**3. Eksporta indeksi** — vajadzīgi `3_export/export_json.py` darbībai,
kas katrai organizācijai filtrē projektus, partnerus un iepirkumus pēc
reģistrācijas numura. Bez tiem eksports ir ~600x lēnāks (full table
scan katram no ~20 000 organizāciju):

| Indekss | Tabula | Kolonna |
|---------|--------|---------|
| `idx_projekti_iesniedzejs` | `projekti` | `iesniedzeja_reg_nr` |
| `idx_partneri_reg_nr` | `sadarbibas_partneri` | `reg_nr` |
| `idx_iepirkumi_izpilditajs` | `iepirkumu_ligumi` | `izpilditaja_reg_nr` |

### 12.3 Projektu tabulas lauku aizpildījums

| Lauks | Aizpildīts | Piezīmes |
|-------|-----------|----------|
| `projekta_numurs` | 100% | Primārā atslēga |
| `projekta_nosaukums` | 100% | |
| `programmas_nosaukums` | 100% | |
| `pasakuma_nosaukums` | 100% | |
| `atbildiga_iestade` | 100% | |
| `iesniedzeja_nosaukums` | 100% | Realizētājs |
| `fonds` | 100% | ERAF, ESF+, KF, AF |
| `periods` | 100% | 2014-2020, AF vai 2021-2027 |
| `statuss` | 100% | |
| `kopejais_finansejums` | 100% | |
| `es_lidzfinansejums` | 100% | |
| `kopsavilkums` | ~89% | Oriģinālais projekta kopsavilkums |
| `lidzfinansejuma_likme` | ~89% | |
| `merkis` | ~39% | Detalizēts mērķa apraksts |
| `merka_grupa` | ~74% | |
| `beigu_datums` | ~80% | Nav visiem (aktīvie projekti) |
| `nacionalais_privatais` | ~47% | |
| `jni` / `jni_finansejums` | <1% | Gandrīz tukši lauki |

### 12.4 AI bagātinātā satura tabula (ai_enrichments)

Tabula `ai_enrichments` satur AI (Claude) ģenerētu saturu —
vienkāršotus projektu aprakstus un Markdown formatējumus oriģinālajiem
brīvā teksta laukiem.

**Struktūra:**

| Kolonna | Tips | Apraksts |
|---------|------|----------|
| `projekta_numurs` | TEXT PRIMARY KEY | Sasaiste ar `projekti.projekta_numurs` (bez FK ierobežojuma) |
| `apraksts` | TEXT | 2-3 teikumu apraksts vienkāršā valodā |
| `merkis_md` | TEXT | Markdown formatējums no `projekti.merkis` |
| `kopsavilkums_md` | TEXT | Markdown formatējums no `projekti.kopsavilkums` |
| `merka_grupa_md` | TEXT | Markdown formatējums no `projekti.merka_grupa` |
| `updated_at` | TEXT | ISO 8601 pēdējās ģenerēšanas laiks |

**Kāpēc nav FK ierobežojuma?**

`build_db.py` pie katra rebuild dzēš un pārveido atvērto datu tabulas
(ieskaitot `projekti`). Ja `ai_enrichments` būtu FK uz `projekti`, tad
vai nu (a) rebuild sabojātos, vai (b) AI dati tiktu zaudēti. Tā vietā
FK apzināti nav, un pēc rebuild `build_db.py` veic orphan cleanup:

```sql
DELETE FROM ai_enrichments
WHERE projekta_numurs NOT IN (SELECT projekta_numurs FROM projekti);
```

**Izmantošana:**

```sql
SELECT p.projekta_nosaukums, ai.apraksts, ai.merkis_md, ai.kopsavilkums_md
FROM projekti p
LEFT JOIN ai_enrichments ai ON ai.projekta_numurs = p.projekta_numurs;
```

**Ģenerēšanas process:**

1. `3_ai_descriptions/prepare_all_projects.py` — izvelk visus projektus no DB un sadala pa batch failiem
2. Katrs batch fails tiek padots Claude modelim ar promptu, kas liek uzrakstīt 2-3 teikumu aprakstu vienkāršā valodā (bez naudas summām)
3. `3_ai_descriptions/import_descriptions.py` — importē rezultātus `ai_enrichments.apraksts` kolonnā un atjaunina `updated_at`
4. `4_md_formatting/` līdzīgs pipeline formatē `merkis`, `kopsavilkums` un `merka_grupa` uz Markdown, rakstot rezultātus `ai_enrichments.*_md` kolonnās

**Aprakstu raksturojums:**
- Vidējais `apraksts` garums: ~400 rakstzīmes (2-3 teikumi)
- Valoda: latviešu, vienkārša un saprotama
- Nesatur naudas summas (tās jau pieejamas strukturēti)
- Fokuss uz: ko projekts dara, kāpēc vajadzīgs, kam palīdz, kas mainījās
- Ja pieejami rādītāji, tie iekļauti aprakstā konkrētības labad

**Novecojušu datu noteikšana:**

```sql
-- Projekti, kuros avota dati ir atjaunināti pēc AI ģenerēšanas
SELECT p.projekta_numurs, p.projekta_nosaukums,
       ai.updated_at, p.datu_atjauninasanas_datums
FROM projekti p
JOIN ai_enrichments ai ON p.projekta_numurs = ai.projekta_numurs
WHERE ai.updated_at < p.datu_atjauninasanas_datums;
```

## 13. Uzņēmumu profilu ģenerēšana

Sistēma ģenerē HTML profilu lapas uzņēmumiem, kas piedalās ES fondu projektos.

### 13.1 Pipeline

```
cfla.db → build_profile.py → JSON profils → generate_profile_html.py → HTML fails
```

1. **`build_profile.py`** — izvelk no DB visu informāciju par konkrētu uzņēmumu (pēc `reg_nr`):
   - Projekti kā realizētājs (`iesniedzeja_reg_nr`)
   - Projekti kā sadarbības partneris (`sadarbibas_partneri.reg_nr`)
   - Iepirkumu līgumi kā uzvarētājs (`izpilditaja_reg_nr`)
   - Katram projektam: finanses, partneru skaits, iepirkumu skaits
   - Saglabā JSON failā `profiles/{slug}.json`

2. **`generate_profile_html.py`** — pārveido JSON profilu HTML lapā:
   - `render_header()` — uzņēmuma nosaukums, reģ.nr.
   - `render_dashboard()` — kopsavilkuma cipari
   - `render_realizetajs()` — projekti kā realizētājs (pilnas kartītes ar akordioniem)
   - `render_partneris()` — projekti kā sadarbības partneris (kompaktas kartītes)
   - `render_iepirkumi()` — iepirkumu tabula ar izvēršamām rindām
   - `render_geografija()` — ģeogrāfiskais sadalījums
   - Saglabā HTML failā `profiles/{slug}.html`

### 13.2 Projekta kartīšu veidi

**Pilnā kartīte** (`render_realizetajs`) — detalizēta, ar:
- Mērķis, finansējuma režģis, progresa josla, rādītāji, maksājumi

**Kompaktā kartīte** (`render_compact_card`) — mazāka, ar:
- Projekta numurs + badges (statuss, fonds, periods)
- Projekta nosaukums (pilnā platumā)
- Realizētājs un atbildīgā iestāde
- Finansējums: kopējais, ES līdzfinansējums (%), privātais
- Partneru skaits un iepirkumu skaits

### 13.3 Ģenerētie profili

Pašlaik ģenerēti 6 uzņēmumu profili (`profiles/` mapē):
- Tilde (40003027238)
- Turn Digital (40203026165)
- KPMG Baltics (40003235171)
- PricewaterhouseCoopers (40003142793)
- Ernst & Young Baltic (40003593454)
- Deloitte Latvia (40003247787)

## 14. Google Sheets eksports

Skripts `upload_to_gsheet.py` augšupielādē projektu bāzes datus un AI aprakstus Google Spreadsheet.

**Lietošana:**

```bash
python upload_to_gsheet.py <spreadsheet_url_or_id>
```

**Kolonnas:**

| # | Kolonna | Avots |
|---|---------|-------|
| 1 | Projekta numurs | `projekti.projekta_numurs` |
| 2 | Projekta nosaukums | `projekti.projekta_nosaukums` |
| 3 | Fonds | `projekti.fonds` |
| 4 | Periods | `projekti.periods` |
| 5 | Statuss | `projekti.statuss` |
| 6 | Realizētājs | `projekti.iesniedzeja_nosaukums` |
| 7 | Atbildīgā iestāde | `projekti.atbildiga_iestade` |
| 8 | Pasākums | `projekti.pasakuma_nosaukums` |
| 9 | Kopējais finansējums | `projekti.kopejais_finansejums` |
| 10 | ES līdzfinansējums | `projekti.es_lidzfinansejums` |
| 11 | AI apraksts | `ai_enrichments.apraksts` |

**Autentifikācija:** Service account (`auth/saie-486821-f5dcc3884fef.json`), spreadsheet jākoplieto ar `saeima@saie-486821.iam.gserviceaccount.com`.

---

## Pielikumi

### A. Avoti

| Avots | Apraksts |
|-------|----------|
| [data.gov.lv/dati/organization/centrala-finansu-un-ligumu-agentura](https://data.gov.lv/dati/organization/centrala-finansu-un-ligumu-agentura) | CFLA organizācijas lapa LADP |
| [lrg.cfla.gov.lv](https://lrg.cfla.gov.lv) | KPVIS iekšējā lietotāju rokasgrāmata |
| [elrg.cfla.gov.lv](https://elrg.cfla.gov.lv) | KPVIS ārējā lietotāju rokasgrāmata |
| [projekti.cfla.gov.lv](https://projekti.cfla.gov.lv) | KPVIS e-vide (projektu portāls) |
| vis@cfla.gov.lv | CFLA informācijas sistēmu kontakts |

### B. Terminu vārdnīca

| Termins | Saīsinājums | Apraksts |
|---------|-------------|----------|
| Kohēzijas politikas fondu vadības informācijas sistēma | KPVIS | Centrālā datu sistēma |
| Specifiskais atbalsta mērķis | SAM | ES fondu programmas mērķis |
| Projekta iesniegums | PI | Projekta pieteikuma veidlapa |
| Līguma grozījumi | LG | Izmaiņas projekta līgumā |
| Maksājuma pieprasījums | MP | Pieprasījums izmaksu segšanai |
| Iepirkuma plāns | IP | Plānoto iepirkumu saraksts |
| Horizontālais princips | HP | Caurviju tēma (dzimumi, vide, u.c.) |
| Finansējuma saņēmējs | FS | Projekta realizētājs |
| Ierobežota projektu iesniegumu atlase | IPIA | Atlases veids (uzaicinājuma) |
| Atklāta projektu iesniegumu atlase | APIA | Atlases veids (konkursa) |
| Datu analīzes rīks | DAR | KPVIS atskaišu modulis |
| Politikas programma | PP | Augstākais hierarhijas līmenis |
| Publiskā-privātā partnerība | PPP | Sadarbības struktūra |
| Do No Significant Harm | DNSH | AF princips "Nenodarīt būtisku kaitējumu" |

### C. Kopējais datu apjoms

| Metrika | Vērtība |
|---------|---------|
| Datu kopas | 3 |
| Resursu faili | 31 |
| Kopējais izmērs | ~51 MB |
| Atjaunināšana | Katru dienu |
| Licence | CC0-1.0 (publiskais īpašums) |
| Formāts | CSV (UTF-8 ar BOM) |
| Valoda | Latviešu |
