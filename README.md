# CFLA Atvērto Datu Analīze ar Mākslīgo Intelektu (Antigravity)

Šis projekts nodrošina Centrālās finanšu un līgumu aģentūras (CFLA) atvērto datu datubāzi un tās datu modeļa aprakstu, lai veiktu ātru un ērtu datu analīzi par ES fondu projektiem Latvijā, izmantojot mākslīgo intelektu.

Visu projektu (ieskaitot datubāzi un modeļa aprakstu) var lejupielādēt no GitHub repozitorijas: **[https://github.com/peterisjur/cfla-opendata-pub](https://github.com/peterisjur/cfla-opendata-pub)**

## Video pamācība

[![Skatīties YouTube video pamācību](https://img.youtube.com/vi/H1vgFaGigAM/maxresdefault.jpg)](https://youtu.be/H1vgFaGigAM)

*(Klikšķiniet uz attēla, lai skatītos video pamācību YouTube)*

## Kā uzinstalēt un lietot Antigravity

Lai uzdotu jautājumus par datiem un iegūtu datos balstītus secinājumus, varat izmantot Google rīku **Antigravity**. Tas ir pilnīgi bez maksas un izmantojams, ja jums ir Google konts.

### 1. solis: Antigravity lejupielāde un uzstādīšana
1. Dodieties uz [https://antigravity.google/download](https://antigravity.google/download).
2. Lejupielādējiet versiju, kas piemērota jūsu operētājsistēmai (piemēram, Windows).
3. Uzinstalējiet programmu savā datorā.
4. Atveriet to un ielogojieties ar savu Google kontu.

### 2. solis: Projekta failu sagatavošana
1. Lejupielādējiet šo projektu kā ZIP failu no augstāk minētās GitHub saites.
2. Atveriet lejupielādēto ZIP failu un izvelciet (extract) tā saturu kādā mapē savā datorā (piemēram, *Downloads*).
3. Šajā mapē atradīsiet visus nepieciešamos failus, no kuriem galvenie ir divi:
   - `cfla.db` (CFLA datubāze ar ES projektu datiem)
   - `CFLA_ATVERTIE_DATI_MODELIS.md` (datubāzes struktūras skaidrojums mākslīgajam intelektam)

### 3. solis: Datu analīze ar Antigravity
1. Atveriet Antigravity programmu.
2. Nospiediet "Select folder" un izvēlieties to mapi, kurā iepriekš izvilkāt projekta failus.
3. Lai mākslīgais intelekts varētu strādāt ar datiem, savā jautājumā (promptā) nokopējiet un ievietojiet (copy-paste):
   - Ceļu uz datubāzes failu (`cfla.db`)
   - Ceļu uz paskaidrojošo failu (`CFLA_ATVERTIE_DATI_MODELIS.md`)
4. **Uzdodiet savu jautājumu!** Dati satur informāciju par ES projektiem no 2014. gada, aptverot dažādus periodus. Varat jautāt, piemēram:
   - *Cik daudz projektu bija Atveseļošanas fonda (AF) periodā?*
   - *Kuri uzņēmumi ir lielākie iepirkumu uzvarētāji?*
   - *Kuri ir vislielākie ieguvēji IT vai būvniecības nozarē?*
   - *Kādās ministrijās ir visvairāk konkrēta uzņēmuma projektu?*
   - *Pastāsti vairāk par konkrētu uzņēmumu – kādos projektos tas piedalās, kādās iestādēs un kādā veidā?*

### Kā tas darbojas?
Kad uzdodat jautājumu, Antigravity fonā uzraksta Python kodu. Ja datorā nav uzinstalēts Python, programma pati ar to tiks galā vai palūgs atļauju to uzinstalēt. Pēc tam rīks patstāvīgi veic datu analīzi un saskaitīšanu no datubāzes, sniedzot jums gatavu atbildi teksta formātā.

Tā kā rīks tieši lasa datubāzi un izmanto failā doto modeļa aprakstu, halucināciju iespējamība ir ļoti zema. Tomēr, lai pārliecinātos, varat palūgt asistentam:
- Detalizēti paskaidrot, kā viņš aprēķināja rezultātu.
- Parādīt formulu vai kodu, kas izmantots aprēķinam.

Izmēģiniet, lai iegūtu lielāku jēgu un skaidrību par Eiropas finansējuma sadalījumu un rezultātiem!
