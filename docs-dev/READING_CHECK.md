# Reading check: first fortnight of Today's reading (4 Dec 2026)

What Today's reading shows in its first ~14 days (about 21,000 words): **Air Law notes 01–16 plus the two Skyway Code
Air Law topics (29, 30)**, 193 sections, ~1,000 bullets. Everything after that is **not fact-checked yet**.

## How it was checked
1. **Automated, on every build (`tests/t_rseq.py`, in CI):** every section is in the reading order once, in course
   order; the reader shows every heading, one-line summary and bullet **exactly** as in the topic files (1,662
   bullets compared as plain text); every diagram sits under exactly one section. So the reader adds nothing and
   drops nothing: any error below is in the source notes, not the new code.
2. **Independent fact check:** five `aviation-reviewer` agents (read-only), one per group of topics, each bullet
   against UK sources (UK ANO 2016, retained SERA / Rules of the Air 2015, Part-FCL/MED/NCO, UK AIP, CAP 774, ICAO
   Annexes; CAP 413 and the Skyway Code where relevant).

## Read this first: how far to trust it
- **No source page could be opened.** The session's network blocks legislation.gov.uk, eur-lex,
  regulatorylibrary.caa.co.uk, caa.co.uk, icao.int and skybrary (DNS refused). The agents used web-search snippets
  of those pages instead. So **every WRONG and CONFIRMED below is provisional**: a strong lead, not a final ruling.
- About 85% of bullets are UNSURE simply because no page could be read, not because they look doubtful.
- **Nothing in the notes has been changed.** Each item waits for Harry. Once he confirms one, fix the topic file and
  add an `errata.json` entry so it can't come back (the `ppl-content-review` route), and re-check the cards and
  questions that rest on it.
- To make this definitive: allow those hosts in the cloud environment's network settings, or put the PDFs
  (SERA consolidated, ANO 2016, CAP 413, CAP 774, UK AIP ENR 1.x) in Drive, then re-run the check.

## Totals
| Topics | Bullets | Provisionally wrong | Possibly wrong (check first) |
|---|---|---|---|
| 01–03 (Operations of Aircraft, Aviation Law, Rules of the Air) | ~180 | 1 | 10 |
| 04 Aerodromes | 166 | 5 | 12 |
| 05–07 (Altimeter Setting, Airspace, ATS) | ~220 | 4 | 12 |
| 08–11 (VFR, IFR, Registration, Licences) | ~200 | 4 | 7 |
| 12–16, Skyway Code 29–30 | ~370 | 7 | 12 |
| **Total** | **~1,140** | **21** | **~53** |

The table uses Harry's note numbers. In the findings below, numbers are **file prefixes** in `src/content/01-air-law/` (note number minus 1, e.g. `03-aerodromes.json` = note 04); sids and bullet indexes (0-based) find each item.

## Findings by group
## 00 Operations of Aircraft, 01 Aviation Law, 02 Rules of the Air (group A): 1 wrong, 31 confirmed (search snippets), rest unsure. No page fetched (all hosts DNS-blocked).
WRONG:
- 02 sjoz0gr b1 (Rule 15 light failure): rule 15 applies to failure "during flight at night"; by day you may continue after an anti-collision light failure if repaired at the earliest practicable opportunity. Fix: add "at night" and the day anti-collision clause. Rules of the Air 2015 Sch1 r15.
Possibly wrong (UNSURE, settle first):
- 02 sk8y7up b5 "Land after is not a landing clearance (never at night)": CAP 413 presents "land after" as a conditional landing permission; "never at night" unconfirmed. CAP 413 ch4.
- 02 sjoz0gr b4 anti-collision light "flashing red": SERA allows red or white.
- 02 sjoz0gr b9 night = 30 min after sunset to 30 min before sunrise (ANO); SERA night for Rules of the Air = end/start of civil twilight. UK difference should be flagged.
- 00 s334yv3 b0, 01 sl0oe3c b0, 01 sotyty8 b0 "ANO enacted by Parliament": it is a statutory instrument (Order in Council, SI 2016/765), laid before Parliament.
- 01 sl0oe3c b0 Air Navigation (General) Regulations current status unchecked.
- 01 sjmqdmh b6 Art 12 "endeavour": Convention says "undertakes to insure the prosecution".
- 01 sk6pl0f b3,b4 Arts 31/32 "issued or rendered valid by".
- 02 sbuf347 whole section (low flying exceptions) matches 2007 Rules Rule 6; current UK exceptions = SERA.3105/5005(f) UK provisions and ORS4 1496 (CAA reviewing in 2026).
- 02 sk8y7up "Rules 9 and 10" = old numbering; now SERA.3210(c)(4)/(5); b2,b6,b7,b8 likewise.
- 02 sjyym5q b1 SERA.3225 "unless otherwise instructed by ATC" not "ground signals"; b2 8 nm/4 nm points come from CAP 413 not SERA.3225.
- Notes: AIP "Air Supplement" should be "AIP Supplement (SUP)"; GEN 1.7 not "GEN 1-7"; hPa is ICAO Annex 5 standard not recommendation; sc4eot6 b4 omits "flash landing lights"; saqgocb b1 interceptor phrase list omits CALL SIGN and DESCEND.

## 03 Aerodromes (group B): 166 bullets: 19 confirmed (search text only), 5 wrong, rest unsure. No page could be fetched (legislation.gov.uk, eur-lex, regulatorylibrary.caa.co.uk DNS-blocked); search results only.
WRONG (provisional, from search-result text):
- slnqlgg b1 Fuel (Art 220): art 220 binds the aviation fuel installation manager (fit, stored, sampled before dispensing), not a pilot "never use unfit fuel" rule. Fix: "the aerodrome's fuel installation manager must not accept or dispense fuel unless fit, stored and sampled as required". ANO 2016 art 220.
- se2pmb4 b6 Flashing white in flight: SERA App 1 s.3 = "land at this aerodrome and proceed to apron" (clearances to land/taxi in due time); "land after steady green" is old 2007 UK wording.
- semotp2 b2 Stop: SERA/Annex 2 App 1 normal stop = arms/wands out at 90 deg then moved slowly above head until crossed; emergency stop = same, abruptly.
- semotp2 b5 Cut engines: arm+wand forward at shoulder level, drawn across the throat (SI 2007/734 Sch1 / SERA App1).
- semotp2 b6 Chocks inserted: arms/wands fully above head, jabbed inwards until touching; removed = outwards.
- Whole marshaller-to-pilot section (semotp2) looks like the pre-2007 UK set; b0,b1,b3,b7-b10 likely out of date too. Check SERA App 1 s.5.
Specific doubts (UNSURE): snbo7ma "every 12 seconds" and beacon colours (no source); sn1olxb b0 "most UK aerodromes" have ATZ (overstated, rule 11); sofmme6 b0 declared distances "agreed by the CAA" (operator declares, CAP 168 ch3); smrp08c b3 head-on SERA.3210 = "stop or where practicable alter course right" (may be incomplete); smrp08c b1 towing vehicle (not in SERA/2015?); smrp08c b5 overtaking "on the left" is 1996 UK rule, SERA says keep well clear; sivcnry "obstacles within 15 km normally lit" doubtful; secp803 green flare meaning not found in SERA; sgdg8j7 b0 runway number = magnetic direction (should say); slnqlgg b3 "45 min late" from 2001 Rules, current source not found; snlntb9 b2 apron definition old wording.

## 04 Altimeter Setting, 05 Airspace, 06 ATS (group C): 4 wrong, ~33 confirmed (snippets), ~186 unsure. No page fetched.
WRONG:
- 04 s51ijp5 b3 "on an advisory route at or below 3,000 ft use RPS": UK has no advisory routes since 2014 (last Class F gone; NATS). Drop clause.
- 06 s4hkc6e b1 LARS "Basic, Traffic or Deconfliction": LARS = Traffic or Deconfliction; a Basic Service is not LARS (ENR 1.6 4.1.6).
- 06 s47kqhf b5 "Want avoiding action? Ask for a Deconfliction Service": Deconfliction is IFR only (CAP 774 / CAA FIS). Add "under IFR".
- 06 s7tfki2 b3: section never says Deconfliction is IFR-only; misleads VFR student.
Possibly wrong (UNSURE):
- 04 s8dds0t b2 "no more than 2,000 ft below the TA" not found in ENR 1.7.
- 04 s6pg5uz b3 ICAO rule (FL when climbing through TA) differs from UK AIP; flag UK difference. b1 "all aircraft above 3,000 ft use FLs outside CAS" contradicts s51ijp5 b5 and ORS4 1578.
- 04 s79fd8x b0 "QNH: mean sea level pressure": strictly QFF is MSL pressure; QNH is the setting reading aerodrome elevation.
- 04 s6fgk60 b2 / sn2sza8 b0 "no aerodrome QNH lower than RPS / never lower": RPS is a forecast; intent not guarantee.
- 05 s84fepw b3 "ATC provided to all flights in CAS": not VFR in Class E (contradicts 06 s5liqya b4).
- 05 s8ye7st b1 "UK CTAs are Class A, C or D": contradicts sk11db0 b4 (Class E CTAs).
- 05 s7aglmz b6 SVFR "no flight plan needed" vs 06 s2wkmb3 b3 (abbreviated flight plan by radio).
- 05 skl0koy b1 "15 km" and flashing white lights unconfirmed (ANO art 222: 150 m, steady red).
- 06 s7tfki2 b1 3 nm/1,000 ft same-controller figures only from flashcards.
- 06 s4hkc6e b0 "about 30 nm" unconfirmed (FL100 confirmed). 06 s2wkmb3 b2,b4,b8 must-file list, 10 nm coast, 60/30 min unconfirmed.
- Procedural Service also IFR-only (CAA change list).

## 07 VFR, 08 IFR, 09 Registration and airworthiness, 10 Pilots' licences (group D): 4 wrong, ~39 confirmed (snippets), rest unsure. No page fetched.
WRONG:
- 08 s4wq757 b4 "Above FL290 the steps change (FL300, 310 ... RVSM up to FL410)": under RVSM the odd/even pattern continues FL290-FL410 (east 290,310..410; west 300,320..400); spacing widens above FL410. SERA App 3.
- 10 s880zmz b1 18 months "from the end of the month of the first pass": counted from end of month of FIRST ATTEMPT (FCL.025(a) as amended by 2019/1747). 24 months credit is right.
- 10 syvei63 b0 LAPL(A) rolling recency (12 h / 24 months...): after CAA Licensing and Training Simplification, UK LAPL(A) holders revalidate under FCL.740.A by 1 Oct 2026; CAA may have stopped issuing new LAPL(A) from Oct 2025 (secondary). SkyWise SW2025/415, SW2026/367.
- 10 syvei63 b2 NPPL SSEA/SLMG: from 1 Oct 2025 renamed SEP/TMG; NPPL itself doesn't expire. 140 kt, 22+10 h, 24-month validity, "administered by LAA" TBC.
Heading citations: 08 s6kntb1 position reports = SERA.8025 (not 5025); 09 sg4rhqe change notification = ANO art 28.
Possibly wrong (UNSURE):
- 07 s28ghdl b8 "pilot alone responsible for separation" in B/C overstated (ATC separates VFR from IFR in C).
- 07 s1oh9zn b0-b4 read like pre-SERA 2007 Rules; check SERA.6001/4001/8020 and ORS4 exemptions.
- 07 s32fagi b3 night VFR "ground visibility 5 km": SERA.5005(c)(3) applies flight visibility; 5 km ground vis is CTR rule SERA.5005(b). b7 UK night difference check ORS4 1477.
- 09 sfksacg non-Part-21 CofA "3 years" may be out of date; "ANO Article 87" glider towing unverified.
- 09 sjqmbr1 logbooks kept 2 years: tech log 2 years after aircraft destroyed (art 227); Part-ML may differ.
- 10 sylewh4 b3 IR(R)/IMC: 1,800 m vs 1,500 m conflict; renamed "IMC" 1 Oct 2025.
- 10 s7y1dy0 b2 cost sharing confirmed; from 1 Oct 2025 pilot pays at least an equal share. s0e9nkx b1 refresher can be up to 3 flights totalling 1 h.

## 11 Operation of Aircraft, 12 Distress/Urgency, 13 SAR, 14 Accident Investigation, 15 ICAO Terminology, Skyway Code 29 and 30 (group E): 7 wrong, ~11 confirmed (snippets), rest unsure. No page fetched.
WRONG:
- 11 s9rsffq b1 "at least one hand fire extinguisher": NCO.IDE.A.160(a) exempts ELA1 aeroplanes (most PPL trainers).
- 11 s9rsffq b4 ELT "six seats or fewer": NCO.IDE.A.170 = maximum PASSENGER seating configuration of six or less (minor).
- 12 swzo0es b1 "Part-NCO VFR final reserve 30 min day / 45 min night": NCO.OP.125 now performance-based (SI 2024/1290); figures are in AMC1 NCO.OP.125(b) (from 30 Oct 2025): 10 min day VFR local same aerodrome, 30 min day VFR, 45 min night VFR. Topic summary and sum line should match.
- 13 sqvm0o6 b1 ground-to-air symbols "at least 2-3 m": Annex 12 = at least 2.5 m (8 ft) (minor).
- 14 sxzhx8r b2 "CAA is legally responsible for implementing safety recommendations": addressee (any relevant body) must reply within 90 days, no obligation to act (AAIB; Reg 996/2010 art 18(5)).
- 30 sgdm585 b2 SVFR take-off/landing "1,500 m ... OR ceiling 600 ft": SERA.5010 needs both (AND).
- 30 sefoxdc b2 "8 km (5 NM)": 8 km = about 4.3 NM.
Heading: 11 sk1clmk "Article 93" is releasing small balloons, not winch launches.
Possibly wrong (UNSURE):
- 11 sl5b0eg b10 squawk 2000 "IFR conspicuity": in UK/Europe 2000 = entering FIR without assigned code. SSR code list moved from ENR 1.6 to an AIP dataset (SW2026/328).
- 11 sjhde8m alcohol 20 mg limit is in Railways and Transport Safety Act 2003 s.93, not ANO art 242. Art 79 radio licence is Ofcom.
- 11 skbc7bj article numbers 87-98 doubtful. 11 s9rsffq b2 spare fuses (NCO.IDE.A.110 may be deleted); b3 lifejacket age.
- 11 sabrmto b0 "wear it uninflated in a single" looks like advice, not rule.
- 12 svvplmw b7 STUDENT prefix used on initial call to each unit when solo, not only emergencies (CAP 413).
- 12 swpoept b3 white pyrotechnic lights = old UK rules; not confirmed in SERA App 1.
- 13 stni1lw/sr5lmd5 Annex 12 para numbers 5.8/5.9 may be old edition.
- 14 sz3gc0n b2 exceptions list (single engine, wheels, panels...).
- 15 helicopter "lift and control" (ICAO: lift); visibility definition pre-2008 wording; ATS unit omits AFIS unit.
- 29 s9iu7yy b3 "either side" only for sailplane overtaking sailplane; b4 SERA doesn't rank airships vs towing aircraft. 29 s84w7i3 b0 SERA "stop or, where practicable, alter course right".

