# Dnevnik rada

## 2026-12-04 — Početak projekta i provjera prve rute

- Napravila sam lokalni folder RouteOps, inicijalizirala Git repozitorij i dodala osnovni opis projekta.
- Ručno sam izračunala raspored i trošak probne rute pa ih uporedila s Python programom. Rezultati se podudaraju: 60 km, 112 KM i povratak u 10:30.
- Provjerila sam da program prijavljuje preopterećenje, kasni povratak u depo i zabranu pristupa kamionu.

## 2026-12-07 — Bingo podaci, početne rute i probna pokretanja

- Dovršila sam unos koordinata za depo u Rajlovcu i 100 Bingo poslovnica. Isti depo koristim u obje instance. Mala instanca ima 20 marketa, a velika svih 100.
- Za cestovne udaljenosti i vremena vožnje odabrala sam OSRM jer njegova usluga Table računa podatke za parove lokacija. Pokrenula sam skriptu koja učitava koordinate iz Excela i sprema matrice za obje instance. Dionicu od depoa do Hadžića ručno sam uporedila s rutama u Google Mapsu.
- Za obje instance definisala sam pretpostavljene količine robe, vremenske prozore prijema, trajanje istovara i pravila pristupa. U modelu kombiji opslužuju minimarkete, kamioni hipermarkete, a supermarketima mogu pristupiti oba tipa vozila.
- Kombi ima pretpostavljeni kapacitet od 1.300 kg i trošak od 40 KM po korištenju plus 1,20 KM/km. Kamion ima kapacitet od 6.500 kg i trošak od 70 KM po korištenju plus 1,70 KM/km.
- Napravila sam dopustive početne planove. U maloj instanci raspoloživo je 5 kombija i 6 kamiona, a plan koristi 2 kombija i 3 kamiona. U velikoj je raspoloživo 14 kombija i 22 kamiona, a plan koristi 14 kombija i 17 kamiona.
- Za poređenje sam odabrala simulirano kaljenje i tabu pretragu jer oba algoritma mogu koristiti iste promjene ruta i istu provjeru ograničenja, a različito odlučuju koji će prijedlog prihvatiti. Prvo sam ih pokrenula na obje Bingo instance sa seedom 42 i budžetom od 5.000 ocjena po algoritmu. Oba su smanjila trošak početnog plana i vratila dopustive rute.

## 2026-12-08 — Eksperimenti na Bingo i benchmark instancama

### Bingo instance

- Uporedila sam oba algoritma na maloj i velikoj Bingo instanci, s istim početnim planom po instanci, 10 istih seedova i 5.000 ocjena po pokretanju. Sačuvala sam svih 40 pokretanja te najbolji, prosječni i najgori trošak.
- Na maloj instanci simulirano kaljenje pronašlo je najjeftiniji pojedinačni plan, dok je tabu pretraga imala nešto niži prosječni trošak. Na velikoj instanci simulirano kaljenje imalo je niži najbolji, prosječni i najgori trošak.

### Benchmark instance

- Odabrala sam četiri Solomon instance (C101, C201, R101 i RC201) i dvije instance s heterogenom flotom (C101A i C201A, varijanta HD). Odabrala sam ih da obuhvatim grupisane, rasute i mješovite lokacije, različite vremenske prozore te flote s jednim i s više tipova vozila. Solomon fajlove preuzela sam iz SINTEF arhive, a heterogene iz arhive autora Fachini i Armentano.
- Prilagodila sam ocjenjivanje pravilima benchmarka. Kod Solomona prvo poredim broj vozila, a kod jednakog broja vozila ukupnu udaljenost. Kod HD instanci koristim zadane kapacitete i raspoloživi broj vozila po tipu te kao cilj računam zbir fiksnih troškova vozila i ukupne udaljenosti.
- Prvo sam probala isti postupak umetanja kupaca koji sam koristila za Bingo instance. Na dvije HD instance taj postupak nije pronašao dopustive početne planove. Zato sam dodala grupisanje obližnjih kupaca i ponovljeno umetanje s fiksnim seedom. Time sam dobila dopustive početne planove za svih šest instanci.
- Na svakoj instanci oba algoritma krenula su od istog početnog plana. Pokrenula sam ih s istih 10 seedova i po 5.000 ocjena kandidata. Sačuvala sam rezultate svih 120 pokretanja, sažetak i najbolje planove.
- Za Solomon instance sačuvala sam razliku u broju vozila prema SINTEF referenci. Procentualno odstupanje udaljenosti računala sam kad je broj vozila jednak referentnom. Za HD instance računala sam procentualno odstupanje ukupnog troška od rezultata objavljenih za varijantu HD.

## 2026-12-09 — Povezivanje algoritama s FastAPI-jem

- Dokumentovala sam povezivanje simuliranog kaljenja i tabu pretrage s FastAPI-jem. Prvu provjeru napravila sam na maloj Bingo instanci. API vraća rute, raspored dostave, ukupan trošak i status dopustivosti plana.
- API podržava i veliku Bingo instancu te svih šest benchmark instanci. Za benchmarke vraća koordinate `x` i `y` za prikaz ruta u ravni.
- Dokumentovala sam izradu sučelja za prikaz plana dostave. Odabirom vozila prikazuje se njegova ruta na mapi i raspored s vremenom dolaska, terminom prijema i početkom istovara. Bingo rute prate cestovnu mrežu, a benchmark rute prikazuju se u ravni.
- Dodala sam poređenje simuliranog kaljenja i tabu pretrage na istoj instanci, s istim seedom i brojem ocjena. Rezultati su prikazani jedan pored drugog, a rute oba plana mogu se pregledati na mapi.

## 2026-12-12 — Korekcija radnog vremena depoa

- Prilikom analize rasporeda dostave primijetila sam da polazak vozila u 05:00 uzrokuje nepotrebno čekanje na pojedinim lokacijama.
- Nakon provjere nekoliko vremenskih intervala odabrala sam radno vrijeme depoa od 07:00 do 19:10, koje omogućava opsluživanje svih 100 marketa.
- Ponovo sam generisala početne planove i provela svih 40 eksperimenata na Bingo instancama.

## 2026-12-13 — Izrada korisničkog interfejsa i povezivanje s backendom

- Započela sam izradu korisničkog interfejsa aplikacije RouteOps. Za frontend sam odabrala HTML, CSS i JavaScript jer omogućavaju izradu interaktivnog interfejsa bez potrebe za dodatnim frameworkom.
- Za povezivanje korisničkog interfejsa s postojećim Python implementacijama algoritama koristila sam FastAPI, dok za pokretanje lokalnog servera koristim Uvicorn.
- Komunikaciju između frontenda i backenda realizovala sam pomoću JavaScript Fetch API-ja i asinhronih HTTP zahtjeva. Backend obrađuje zahtjev, pokreće odabrani algoritam i vraća rezultate u JSON formatu.
- Omogućila sam izbor instance, algoritma, seeda i broja ocjena kandidata te prikaz ukupnog troška, broja korištenih vozila i dopustivosti rješenja.

## 2026-12-14 — Interaktivna mapa i poređenje algoritama

- Za prikaz geografskih lokacija i ruta koristila sam JavaScript biblioteku Leaflet i kartografsku podlogu OpenStreetMap.
- Prvobitno sam lokacije povezivala pravim linijama prema redoslijedu posjeta. Iako su udaljenosti i vremena vožnje računati pomoću cestovnih matrica, takav prikaz nije dovoljno dobro predstavljao stvarno kretanje vozila.
- Zbog toga sam povezala aplikaciju s OSRM servisom za dobavljanje geometrije cestovnih putanja i omogućila njihov prikaz na interaktivnoj mapi.
- Dodala sam mogućnost poređenja simuliranog kaljenja i tabu pretrage na istoj instanci, uz isti seed i jednak broj ocjena kandidata. Rezultate je moguće pregledati pojedinačno i prikazati njihove rute na mapi.

## 2026-12-15 — Kreiranje korisničkih instanci

- Implementirala sam mogućnost kreiranja nove instance direktnim odabirom lokacija na mapi. Prva odabrana lokacija predstavlja distributivni centar, a naredne lokacije predstavljaju markete.
- Omogućila sam unos radnog vremena distributivnog centra, broja vozila, kapaciteta, fiksnih troškova i troškova po kilometru.
- Za svaki market omogućila sam unos naziva, tipa poslovnice, količine robe, trajanja istovara, vremenskog prozora i ograničenja pristupa vozilima.
- Podatke o novoj instanci šaljem backendu putem HTTP POST zahtjeva u JSON formatu. Backend provjerava podatke, dobavlja cestovne matrice pomoću OSRM servisa, konstruiše početno rješenje i pokreće optimizaciju.
- Implementirala sam automatsko popunjavanje izostavljenih podataka prema pravilima modela i provjerila funkcionalnost na odabranim lokacijama Bingo marketa.

## 2026-12-16 — Vizuelni identitet i organizacija frontenda

- Pristupila sam redizajnu korisničkog interfejsa s ciljem preglednijeg prikaza ulaznih podataka i rezultata optimizacije.
- Razdvojila sam HTML strukturu, CSS stilove i JavaScript funkcionalnosti radi lakšeg održavanja i daljnjeg razvoja aplikacije. CSS stilove dodatno sam organizovala prema pojedinačnim komponentama interfejsa.
- Definisala sam vizuelni identitet aplikacije koristeći paletu Atlas & Vermilion, prilagođene fotografije i lokalno pohranjene SVG ikonice iz biblioteke Heroicons.
- Uredila sam bočnu navigaciju, zaglavlje, postavke optimizacije i statističke kartice za prikaz broja marketa, vozila, ukupne kilometraže i troška.
- Unaprijedila sam prikaz poređenja algoritama tako da korisnik može jednostavno uočiti razliku u troškovima, kilometraži, broju vozila i dopustivosti dobijenih planova.

## 2026-12-17 — Unapređenje rasporeda dostave i vremena polaska

- Dovršila sam vizuelni prikaz aplikacije.
- Prilikom analize rasporeda dostave primijetila sam da pojedina vozila dolaze do marketa znatno prije početka termina prijema robe. Na jednoj ruti čekanje je iznosilo čak 106 minuta.
- Razmotrila sam mogućnost pomjeranja zajedničkog vremena polaska svih vozila. Međutim, analizom velike instance utvrdila sam da bi zajednički polazak u 08:00 narušio dopustivost postojećih planova sa seedom 42.
- Zbog toga sam zadržala radno vrijeme distributivnog centra od 07:00 do 19:10 i omogućila fleksibilno vrijeme polaska svakog vozila. Nakon završetka optimizacije koristim binarnu pretragu za određivanje najkasnijeg dopustivog polaska u punim minutama, bez promjene vremena povratka.
- Ovakav pristup odabrala sam jer vrijeme vožnje u modelu ne zavisi od doba dana. Zadržala sam originalnu funkciju cilja jer prema specifikaciji projekta vrijeme čekanja ne ulazi u ukupni trošak.
- Uz pomoć ChatGPT-a analizirala sam 44 plana dostave sa ukupno 789 ruta. Pomjeranjem vremena polaska na 725 ruta ukupno čekanje kod marketa smanjeno je za 99,31%, uz nepromijenjenu kilometražu, troškove, redoslijed posjeta i vrijeme povratka.
- U narednoj fazi analizirat ću efikasnost generisanja susjednih rješenja, mehanizam tabu memorije i uticaj parametara simuliranog kaljenja na kvalitet i stabilnost rezultata.

## 2026-12-20 — Eksperimentalna analiza i podešavanje parametara algoritama

- Analizirala sam način generisanja susjednih rješenja kod simuliranog kaljenja i tabu pretrage. Primijetila sam da se dio raspoloživog budžeta evaluacija troši na poteze koji ne mijenjaju trenutno rješenje ili unaprijed krše ograničenja pristupa određenim tipovima vozila.
- Implementirala sam eksperimentalnu skriptu `compare_neighborhoods.py` za poređenje tri varijante generisanja susjednih rješenja: originalne varijante, varijante sa filtriranjem poteza i varijante koja uz filtriranje koristi 2-opt operator.
- Provela sam ukupno 120 eksperimentalnih pokretanja na instancama sa 20 i 100 marketa, koristeći oba algoritma, deset različitih seedova i budžet od 5.000 evaluacija po pokretanju. Rezultate sam sačuvala u datoteci `data/neighborhood_comparison.csv`.
- Eksperimentalni rezultati pokazali su da filtriranje na velikoj instanci smanjuje prosječni trošak simuliranog kaljenja za 6,27%, a tabu pretrage za 6,59%. Istovremeno je povećan broj izmijenjenih dopustivih rješenja unutar istog budžeta evaluacija.
- Na manjoj instanci najbolje prosječne rezultate ostvarila je kombinacija filtriranja i 2-opt operatora. Međutim, budući da ista kombinacija na većoj instanci nije ostvarila dodatno poboljšanje u odnosu na samo filtriranje, odlučila sam zadržati 2-opt kao eksperimentalnu varijantu.
- Integrisala sam filtrirano generisanje susjednih rješenja u oba algoritma, uz očuvanje njihove osnovne logike, funkcije cilja i prethodno implementirane optimizacije vremena polaska vozila.
- Implementirala sam skriptu `analyze_budgets.py` za analizu uticaja budžeta evaluacija na kvalitet rješenja, stabilnost i vrijeme izvršavanja algoritama.
- Eksperimente sam provela na obje Bingo instance koristeći budžete od 1.000, 2.500, 5.000, 10.000 i 20.000 evaluacija. Za svaku kombinaciju algoritma, instance i budžeta koristila sam deset različitih seedova, čime je ostvareno ukupno 200 pokretanja.
- Za svaku kombinaciju izračunala sam minimalni, maksimalni i prosječni trošak, standardnu devijaciju troška, prosječno vrijeme izvršavanja i prosječan broj korištenih vozila. Pojedinačne i zbirne rezultate sačuvala sam u datotekama `data/budget_runs.csv` i `data/budget_summary.csv`.
- Na manjoj instanci primijetila sam da oba algoritma pri većim budžetima ostvaruju približno jednake prosječne troškove, dok je na većoj instanci simulirano kaljenje ostvarilo niži prosječni trošak pri svim testiranim budžetima.
- Povećanjem budžeta sa 1.000 na 20.000 evaluacija na velikoj instanci prosječni trošak simuliranog kaljenja smanjen je za približno 25,39%, a tabu pretrage za 22,24%. Istovremeno je smanjen i prosječan broj korištenih vozila.
- Analizom standardne devijacije utvrdila sam da je na velikoj instanci tabu pretraga ostvarila stabilnije rezultate pri manjim budžetima, dok je simulirano kaljenje pokazalo veću stabilnost pri 10.000 i 20.000 evaluacija.
- Vrijeme izvršavanja raslo je približno linearno s povećanjem budžeta evaluacija. Sva generisana završna rješenja prošla su provjeru dopustivosti.
- Analizirala sam uticaj početne temperature na kvalitet rješenja i stabilnost simuliranog kaljenja. Implementirala sam skriptu `analyze_temperature.py` kojom sam testirala početne temperature određene kao 0,25%, 0,5%, 1%, 2%, 5% i 10% troška početnog rješenja.
- Eksperimente sam provela na obje Bingo instance, koristeći deset različitih seedova i budžet od 5.000 evaluacija, što je rezultiralo sa 120 eksperimentalnih pokretanja.
- Najniži prosječni trošak na manjoj instanci ostvarila je temperatura od 0,5%, dok je na većoj instanci najbolji prosječni rezultat ostvarila temperatura od 1%.
- Budući da je temperatura od 1% pri 5.000 evaluacija ostvarila bolje prosječne rezultate od postojeće temperature od 2% na obje instance, dodatno sam ispitala njihovo ponašanje pri budžetima od 10.000 i 20.000 evaluacija.
- Dodatnim eksperimentom obuhvatila sam 80 pokretanja. Rezultati su pokazali da prednost pojedine temperature zavisi od veličine instance i raspoloživog budžeta evaluacija.
- Odlučila sam zadržati postojeću početnu temperaturu od 2% troška početnog rješenja jer alternativna vrijednost nije pokazala dosljednu prednost u svim analiziranim uslovima.
- Implementirala sam skriptu `analyze_tabu_length.py` za analizu uticaja dužine tabu liste na kvalitet rješenja, stabilnost algoritma i učestalost ponovnog posjećivanja prethodnih rješenja.
- Testirala sam dužine tabu liste 3, 5, 10, 15, 20, 30 i 50, uz fiksnu veličinu skupa kandidata od 25 i budžet od 5.000 evaluacija. Eksperimente sam provela na obje Bingo instance koristeći deset različitih seedova, čime je ostvareno ukupno 140 pokretanja.
- Pored troška, standardne devijacije i vremena izvršavanja, pratila sam broj kandidata odbijenih zbog tabu ograničenja i broj ponovnih posjeta prethodno prihvaćenim rješenjima.
- Na manjoj instanci najbolji prosječni trošak od 542,21 KM ostvarila je postojeća dužina tabu liste od 10. Primijetila sam da povećanje dužine liste uglavnom smanjuje broj ponovnih posjeta, ali ne garantuje poboljšanje kvaliteta rješenja.
- Na većoj instanci sve testirane dužine tabu liste ostvarile su identičan prosječni trošak od 15.513,93 KM. Prosječno je odbijeno svega 1,6 kandidata zbog tabu ograničenja, dok ponovne posjete nisu zabilježene.
- Analizom implementacije uočila sam da pamćenje kompletnih rješenja može ograničiti djelotvornost tabu memorije na većim instancama zbog velikog broja mogućih rasporeda marketa i vozila.
- Zadržala sam postojeću dužinu tabu liste od 10, a rezultate eksperimenata sačuvala sam u datotekama `data/tabu_length_runs.csv` i `data/tabu_length_summary.csv`.
- U narednoj fazi planiram eksperimentalno uporediti postojeći način pamćenja kompletnih rješenja sa tabu memorijom zasnovanom na atributima izvršenih poteza.
- Implementirala sam skriptu \`compare_tabu_memory.py\` za eksperimentalno poređenje različitih načina upravljanja tabu memorijom.
- Analizirala sam tri varijante pretrage: postojeću implementaciju koja pamti kompletna rješenja, alternativnu implementaciju koja pamti uklonjene usmjerene veze između lokacija i kontrolnu varijantu bez tabu memorije.
- Kod alternativne implementacije privremeno sam zabranila ponovno uvođenje uklonjenih veza, uz zadržavanje aspiracijskog kriterija koji omogućava prihvatanje tabu kandidata ukoliko poboljšava najbolje pronađeno rješenje.
- Provela sam ukupno 60 eksperimentalnih pokretanja na obje Bingo instance, koristeći deset različitih seedova, budžet od 5.000 evaluacija i skup od 25 kandidata po iteraciji.
- Na manjoj instanci najniži prosječni trošak ostvarila je kontrolna varijanta bez tabu memorije, dok je na većoj instanci najbolji prosječni rezultat ostvarila postojeća implementacija.
- Primijetila sam da alternativna tabu memorija uspješno sprečava ponovno posjećivanje prethodnih rješenja, ali pri dužini memorije od 10 odbija veliki broj kandidata, što može ograničiti mogućnost pronalaska kvalitetnijih rješenja.
- Rezultate sam sačuvala u datotekama \`data/tabu_memory_runs.csv\` i \`data/tabu_memory_summary.csv\`.
- Implementirala sam skriptu `analyze_move_tenure.py` za dodatnu analizu uticaja trajanja tabu zabrane kod memorije zasnovane na atributima poteza.
- Testirala sam trajanja zabrane od 1, 2, 3, 5, 7 i 10 prihvaćenih poteza, uz fiksni budžet od 5.000 evaluacija i skup od 25 kandidata po iteraciji. Eksperimente sam provela na obje Bingo instance koristeći deset različitih seedova, čime je ostvareno ukupno 120 pokretanja.
- Na manjoj instanci najbolji prosječni trošak od 542,15 KM ostvaren je pri trajanju zabrane od 3 poteza, dok je na većoj instanci najbolji rezultat od 15.272,15 KM ostvaren pri trajanju zabrane od 5 poteza.
- U odnosu na postojeću implementaciju tabu pretrage, memorija poteza sa trajanjem zabrane od 5 poteza ostvarila je na većoj instanci prosječnu uštedu od 241,78 KM, odnosno približno 1,56%. Međutim, istovremeno je zabilježena veća standardna devijacija troška i lošiji prosječni rezultat na manjoj instanci.
- Rezultati su pokazali da povećanje trajanja tabu zabrane može dovesti do pretjeranog ograničavanja prostora pretrage i odbijanja potencijalno korisnih kandidata.
- Rezultate sam sačuvala u datotekama `data/move_tenure_runs.csv` i `data/move_tenure_summary.csv`.
- Prije donošenja konačne odluke o načinu upravljanja tabu memorijom planiram provjeriti ponašanje odabranih varijanti pri većim budžetima evaluacija.
- Implementirala sam skriptu `compare_tabu_budgets.py` za završno poređenje postojeće tabu memorije dužine 10 i alternativne memorije zasnovane na uklonjenim vezama sa trajanjem zabrane od 5 prihvaćenih poteza.
- Eksperimente sam provela na obje Bingo instance koristeći budžete od 10.000 i 20.000 evaluacija i deset različitih seedova, čime je ostvareno dodatnih 80 pokretanja.
- Na manjoj instanci postojeća implementacija ostvarila je niži prosječni trošak pri oba budžeta i bolje rezultate u 17 od 20 pojedinačnih poređenja.
- Na većoj instanci alternativna memorija ostvarila je prosječnu uštedu od 110,26 KM pri 10.000 evaluacija i 82,78 KM pri 20.000 evaluacija. Međutim, obje varijante ostvarile su jednak broj pojedinačnih pobjeda pri svakom od analiziranih budžeta.
- Uočila sam da se prednost alternativne memorije na većoj instanci smanjuje povećanjem budžeta evaluacija.
- Na osnovu ukupnih rezultata odlučila sam zadržati postojeću implementaciju tabu memorije zbog njene jednostavnosti, dosljedno boljih prosječnih rezultata na manjoj instanci i izostanka dosljedne prednosti alternativne implementacije na obje instance.
- Rezultate sam sačuvala u datotekama `data/tabu_budget_runs.csv` i `data/tabu_budget_summary.csv`.
- Implementirala sam skriptu `analyze_batch_size.py` za analizu uticaja veličine skupa kandidata na kvalitet rješenja i stabilnost tabu pretrage.
- Testirala sam skupove veličine 5, 10, 20, 25, 50 i 100 kandidata po iteraciji, uz fiksnu dužinu tabu liste od 10 i budžet od 5.000 evaluacija. Eksperimente sam provela na obje Bingo instance koristeći deset različitih seedova, čime je ostvareno ukupno 120 pokretanja.
- Cilj eksperimenta bio je ispitati odnos između broja kandidata koji se razmatraju u pojedinačnoj iteraciji i ukupnog broja iteracija koje algoritam može izvršiti unutar raspoloživog budžeta evaluacija.
- Na manjoj instanci najniži prosječni trošak od 542,06 KM ostvaren je sa 20 kandidata, dok je postojeća vrijednost od 25 kandidata ostvarila prosječni trošak od 542,21 KM.
- Na većoj instanci skup od 25 kandidata ostvario je najniži prosječni trošak od 15.513,93 KM i najmanju standardnu devijaciju od 333,34 KM.
- Uočila sam da premali skup kandidata može ograničiti izbor kvalitetnih susjednih rješenja, dok preveliki skup kandidata smanjuje broj raspoloživih iteracija pri fiksnom budžetu evaluacija.
- Na osnovu eksperimentalnih rezultata odlučila sam zadržati postojeću veličinu skupa od 25 kandidata po iteraciji.
- Rezultate sam sačuvala u datotekama `data/batch_size_runs.csv` i `data/batch_size_summary.csv`.
- Ovim eksperimentom završila sam fazu podešavanja parametara algoritama na Bingo instancama. U narednoj fazi planiram provesti završnu evaluaciju odabranih konfiguracija na nezavisnim benchmark instancama i pripremiti statistički i grafički prikaz rezultata.

## 2026-12-21 — Evaluacija benchmark instanci i unapređenje generisanja susjednih rješenja

- Nakon završetka podešavanja parametara algoritama na vlastitim Bingo instancama, pristupila sam ponovnoj evaluaciji simuliranog kaljenja i tabu pretrage na standardnim benchmark instancama.
- Provjerila sam učitavanje svih šest benchmark instanci, dimenzije matrica udaljenosti i vremena, broj korisnika i karakteristike raspoložive flote.
- Provjerila sam referentne vrijednosti Solomonovih instanci prema podacima dostupnim na SINTEF stranici, dok sam referentne vrijednosti heterogenih instanci uporedila sa rezultatima objavljenim u radu „A Hybrid Evolutionary Algorithm for Heterogeneous Fleet Vehicle Routing Problems with Time Windows“.
- Koristeći skriptu `run_benchmark_experiments.py` ponovila sam eksperimente na instancama C101, C201, R101, RC201, C101.100A i C201.100A. Za svaki algoritam i svaku instancu koristila sam deset različitih seedova i budžet od 5.000 evaluacija, čime je ostvareno ukupno 120 pokretanja.
- Prilikom poređenja rezultata Solomonovih instanci prvenstveno sam posmatrala broj korištenih vozila, a zatim ukupnu pređenu udaljenost. Kod heterogenih benchmark instanci koristila sam ukupni trošak kao kriterij kvaliteta rješenja.
- Analizom rezultata primijetila sam da na instancama R101 i C101.100A nijedan algoritam nije uspio poboljšati početno rješenje. Također sam uočila da na Solomonovim instancama algoritmi nisu uspjeli smanjiti broj vozila u odnosu na početni plan.
- Odlučila sam detaljnije istražiti da li je uzrok ovakvog ponašanja kvalitet početnog rješenja, strogost ograničenja ili način generisanja susjednih rješenja.

### Dijagnostika prostora susjednih rješenja

- Implementirala sam skriptu `diagnose_benchmarks.py` za sistematsku analizu susjednih rješenja dostupnih iz početnog plana primjenom operatora premještanja (Relocate) i zamjene (Swap).
- Na instanci R101 identificirala sam 17.094 različita susjedna rješenja, od kojih su 684 bila dopustiva, a 30 je predstavljalo poboljšanje početnog rješenja.
- Na instanci C101.100A identificirala sam 15.672 različita susjedna rješenja, od kojih je samo 119 bilo dopustivo, dok su četiri predstavljala poboljšanje početnog rješenja.
- Dodatno sam ispitala operator 2-opt* koji omogućava razmjenu završnih dijelova dvije različite rute. Njegovom primjenom pronašla sam dodatno 41 poboljšavajuće rješenje na instanci R101 i dva na instanci C101.100A.
- Rezultati dijagnostike pokazali su da postoje bolja dopustiva rješenja dostupna pojedinačnim potezima, ali ih algoritmi tokom prethodnih eksperimenata nisu pronašli.
- Zaključila sam da slučajno generisanje susjednih rješenja može biti nedovoljno efikasno kod instanci sa strogim vremenskim ograničenjima i malim udjelom dopustivih susjeda.
- Rezultate dijagnostike sačuvala sam u datoteci `data/benchmark_diagnostics.csv`.

### Usmjereno generisanje susjednih rješenja

- Na osnovu rezultata prethodne analize odlučila sam istražiti mogućnost korištenja informacija o prostornoj blizini marketa prilikom generisanja susjednih rješenja.
- Implementirala sam eksperimentalnu skriptu `compare_guided_moves.py` kojom sam omogućila poređenje postojećeg i usmjerenog načina generisanja susjeda.
- Za svaki market odredila sam osam najbližih marketa prema matrici udaljenosti. Sa vjerovatnoćom od 50% koristila sam postojeći način generisanja susjeda, dok sam u preostalim slučajevima pokušavala premjestiti odabrani market neposredno prije ili poslije jednog od njegovih najbližih marketa.
- Ovakvim pristupom nastojala sam povećati vjerovatnoću generisanja kvalitetnih susjednih rješenja uz zadržavanje mogućnosti slučajnog istraživanja prostora pretrage.
- Provela sam ukupno 80 eksperimentalnih pokretanja na obje Bingo instance koristeći oba algoritma, dvije varijante generisanja susjeda, deset različitih seedova i budžet od 5.000 evaluacija.
- Na manjoj instanci usmjereno generisanje susjeda smanjilo je prosječni trošak simuliranog kaljenja za 0,41%, a tabu pretrage za 0,31%.
- Na većoj instanci prosječni trošak simuliranog kaljenja smanjen je sa 14.969,35 KM na 13.546,83 KM, odnosno za 9,50%. Kod tabu pretrage prosječni trošak smanjen je sa 15.513,93 KM na 14.999,44 KM, odnosno za 3,32%.
- Usmjerena varijanta simuliranog kaljenja ostvarila je bolje rezultate u svih deset pokretanja na velikoj instanci, dok je kod tabu pretrage poboljšanje ostvareno u devet od deset pokretanja.
- Rezultate eksperimenata sačuvala sam u datotekama `data/guided_runs.csv` i `data/guided_summary.csv`.

### Evaluacija usmjerenog generisanja susjeda na benchmark instancama

- Implementirala sam skriptu `compare_guided_benchmarks.py` za provjeru uticaja usmjerenog generisanja susjednih rješenja na svih šest benchmark instanci.
- Eksperiment je obuhvatio oba algoritma, dvije varijante generisanja susjeda, šest instanci i deset različitih seedova, uz jednak budžet od 5.000 evaluacija. Ukupno je provedeno 240 pokretanja.
- Od ukupno 120 direktnih poređenja usmjerena varijanta ostvarila je bolji rezultat u 53 slučaja, jednak rezultat u 57 slučajeva i lošiji rezultat u 10 slučajeva.
- Posebno značajno poboljšanje zabilježeno je na heterogenim benchmark instancama, gdje usmjerena varijanta nije ostvarila lošiji rezultat ni u jednom od 40 direktnih poređenja.
- Na instanci C201.100A oba algoritma ostvarila su poboljšanje u svih deset pokretanja, dok je na instanci RC201 simulirano kaljenje ostvarilo poboljšanje u svih deset pokretanja.
- Na instanci R101 usmjerenom varijantom simuliranog kaljenja uspjela sam smanjiti broj korištenih vozila sa 22 na 21.
- Na heterogenoj benchmark instanci C101.100A simulirano kaljenje sa usmjerenim generisanjem susjeda dostiglo je objavljenu referentnu vrijednost od 8.828,94 uz korištenje 10 vozila.
- Navedeni rezultat ostvaren je sa seedovima 6 i 7. Prije uvođenja usmjerenog generisanja susjeda najbolje pronađeno rješenje iznosilo je 9.183,24 uz korištenje 11 vozila. Odstupanje od referentne vrijednosti smanjeno je sa 4,01% na 0,00% pri zaokruživanju na dvije decimale.
- Rezultate sam sačuvala u datotekama `data/guided_benchmark_runs.csv` i `data/guided_benchmark_summary.csv`.
- Zaključila sam da korištenje informacija o prostornoj blizini može značajno unaprijediti kvalitet pretrage, ali da uspješnost ovog pristupa zavisi od karakteristika instance.
- Budući da su rezultati benchmark instanci korišteni i tokom razvoja novih operatora, tu činjenicu potrebno je uzeti u obzir prilikom interpretacije završnih rezultata.
- Prije konačne integracije usmjerenog generisanja susjeda planiram dodatno ispitati uticaj operatora 2-opt* i mogućnost uklanjanja kompletne rute preraspodjelom marketa na preostala vozila.

### Analiza 2-opt* operatora

- Implementirala sam skriptu `compare_two_opt_star.py` za eksperimentalnu provjeru uticaja 2-opt* operatora na kvalitet rješenja simuliranog kaljenja i tabu pretrage.
- Za razliku od ranije analiziranog 2-opt operatora koji mijenja redoslijed posjeta unutar jedne rute, 2-opt* omogućava razmjenu završnih dijelova dvije različite rute.
- Cilj eksperimenta bio je omogućiti složenije promjene postojećeg plana i istražiti mogućnost istovremene preraspodjele većeg broja marketa između vozila.
- Uporedila sam tri varijante generisanja susjeda: postojeću implementaciju, usmjereno generisanje susjeda i kombinaciju usmjerenog generisanja sa 2-opt* operatorom. Vjerovatnoću pokušaja primjene 2-opt* operatora postavila sam na 20%.
- Eksperiment sam provela na dvije vlastite i šest benchmark instanci, koristeći oba algoritma, tri varijante generisanja susjeda, deset različitih seedova i budžet od 5.000 evaluacija, čime je ostvareno ukupno 480 pokretanja.
- U odnosu na prethodnu usmjerenu varijantu, dodavanje 2-opt* operatora ostvarilo je bolji rezultat u 55 slučajeva, jednak rezultat u 51 slučaju i lošiji rezultat u 54 slučaja.
- Na velikoj Bingo instanci primjena 2-opt* operatora smanjila je prosječni trošak tabu pretrage sa 14.999,44 KM na 14.778,69 KM, dok je kod simuliranog kaljenja došlo do povećanja prosječnog troška.
- Posebno poboljšanje zabilježeno je kod simuliranog kaljenja na benchmark instanci RC201, gdje je nova varijanta ostvarila bolji rezultat u devet od deset pokretanja. Međutim, na heterogenoj instanci C101.100A ova konfiguracija nije uspjela ponoviti prethodno dostignutu referentnu vrijednost.
- Na osnovu ukupnih rezultata odlučila sam zadržati 2-opt* kao eksperimentalnu varijantu jer njegova primjena u testiranoj konfiguraciji nije pokazala dosljedno poboljšanje kvaliteta rješenja.
- Rezultate sam sačuvala u datotekama `data/two_opt_star_runs.csv` i `data/two_opt_star_summary.csv`.
- U narednoj fazi planiram ispitati mogućnost uklanjanja kompletne rute preraspodjelom njenih marketa na preostala vozila.

### Optimizacija uklanjanjem kompletne rute

- Nakon analize rezultata prethodnih eksperimenata primijetila sam da postojeći operatori često ne uspijevaju smanjiti broj korištenih vozila, posebno na Solomonovim benchmark instancama.
- Implementirala sam eksperimentalnu skriptu `compare_route_elimination.py` za ispitivanje metode uklanjanja kompletne rute (Route Elimination).
- Metoda prvenstveno razmatra rute sa najmanjim brojem posjeta i pokušava preraspodijeliti njihove markete na preostala vozila. Prilikom svakog umetanja provjeravaju se kapacitet vozila, vremenski prozori, ograničenja pristupa i mogućnost pravovremenog povratka u depo.
- Nova konfiguracija plana prihvata se samo ukoliko su svi marketi uspješno preraspodijeljeni i ostvareno je poboljšanje prema odgovarajućoj funkciji cilja.
- Radi održavanja uporedivog budžeta, za osnovnu pretragu rezervisala sam 4.500 evaluacija, dok je za postupak uklanjanja ruta predviđeno najviše 500 dodatnih provjera. Svaki pokušaj umetanja marketa uračunava se u budžet, uključujući neuspješne pokušaje.
- Eksperimente sam provela na dvije vlastite i šest benchmark instanci, koristeći oba algoritma, dvije varijante pretrage i deset različitih seedova. Ukupno je ostvareno 320 pokretanja.
- Od ukupno 160 direktnih poređenja nova varijanta ostvarila je bolje rješenje u 60 slučajeva, jednako rješenje u 62 slučaja i lošije rješenje u 38 slučajeva. Tokom eksperimenata uspješno je uklonjeno ukupno 60 ruta.
- Na velikoj Bingo instanci uspješno je uklonjeno ukupno 16 ruta kroz 20 pokretanja. Simulirano kaljenje ostvarilo je blago smanjenje prosječnog troška, dok je kod tabu pretrage zabilježeno povećanje prosječnog troška.
- Na Solomonovoj instanci C101 broj korištenih vozila smanjen je sa 12 na 11, pri čemu su oba algoritma ostvarila poboljšanje u svih deset pokretanja.
- Posebno značajno poboljšanje zabilježeno je na heterogenoj instanci C101.100A, gdje je nova varijanta ostvarila bolje ili jednako rješenje u svih 20 direktnih poređenja.
- Uočila sam da rezervisanje dijela budžeta za uklanjanje ruta smanjuje broj evaluacija raspoloživih za osnovnu pretragu, što može negativno uticati na rezultate kod instanci na kojima nije moguće ukloniti dodatno vozilo.
- Rezultate eksperimenata sačuvala sam u datotekama `data/route_elimination_runs.csv` i `data/route_elimination_summary.csv`.
- Prije konačne integracije metode planiram analizirati uticaj različitih raspodjela budžeta između osnovne pretrage i završne optimizacije ruta.
- Dodatnom analizom pojedinačnih rezultata na heterogenoj benchmark instanci C101.100A utvrdila sam da je simulirano kaljenje dostiglo objavljenu referentnu vrijednost od 8.828,94 u svih deset pokretanja, dok je tabu pretraga istu vrijednost dostigla u sedam od deset pokretanja.
- Ukupna učestalost dostizanja referentne vrijednosti povećana je sa 10% kod prethodne usmjerene varijante na 85% nakon uvođenja postupka uklanjanja ruta.
- U svim pokretanjima oba algoritma korišteno je 10 vozila. U preostala tri pokretanja tabu pretrage ostvareno je odstupanje od približno 0,29% u odnosu na referentnu vrijednost.
- Rezultati su pokazali da postupak uklanjanja ruta može značajno doprinijeti kvalitetu i stabilnosti rješenja na ovoj instanci.

### Analiza raspodjele budžeta za uklanjanje ruta

- Implementirala sam skriptu `analyze_elimination_budget.py` za određivanje odgovarajuće raspodjele budžeta između osnovne pretrage i završnog postupka uklanjanja ruta.
- Testirala sam rezervacije od 0, 100, 250, 500, 750 i 1.000 provjera unutar ukupnog budžeta od 5.000 ocjena. Eksperiment je obuhvatio obje vlastite instance, šest benchmark instanci, oba algoritma i deset različitih seedova, čime je ostvareno ukupno 960 pokretanja.
- Rezultati su pokazali da povećanje rezervisanog budžeta omogućava uklanjanje većeg broja ruta, ali istovremeno smanjuje prostor za osnovnu pretragu i može negativno uticati na kvalitet konačnog rješenja.
- Pri rezervaciji od 250 provjera ostvareno je 59 boljih, 68 jednakih i 33 lošija rezultata u odnosu na konfiguraciju bez uklanjanja ruta. Ukupno je uspješno uklonjeno 47 ruta.
- Na velikoj Bingo instanci simulirano kaljenje ostvarilo je najniži prosječni trošak od 13.456,07 KM pri rezervaciji od 250 provjera, dok je tabu pretraga najbolji prosječni rezultat ostvarila bez rezervisanog budžeta.
- Na osnovu ukupnih rezultata odlučila sam kao zajedničku konfiguraciju oba algoritma odabrati rezervaciju od 5% ukupnog budžeta za uklanjanje ruta, dok se preostalih 95% koristi za osnovnu pretragu.
- Odabrana raspodjela predstavlja kompromis između kvaliteta rješenja, mogućnosti smanjenja broja vozila i raspoloživog prostora za osnovnu pretragu.
- Rezultate sam sačuvala u datotekama `data/elimination_budget_runs.csv` i `data/elimination_budget_summary.csv`.

### Konačna integracija algoritamskih poboljšanja

- Nakon završetka eksperimentalnih analiza integrisala sam odabrana poboljšanja u implementacije simuliranog kaljenja i tabu pretrage.
- Implementirala sam zajednički modul `route_optimization.py` koji sadrži funkcionalnosti za određivanje najbližih marketa, usmjereno generisanje susjednih rješenja i završnu optimizaciju uklanjanjem ruta.
- Zadržala sam prethodne implementacije algoritama radi ponovljivosti ranijih eksperimenata i omogućila korištenje optimizovanih verzija kroz zasebne funkcije.
- Za osnovnu pretragu odabrala sam 95% ukupnog budžeta evaluacija, dok se preostalih 5% koristi za pokušaje uklanjanja ruta.
- Implementirala sam skriptu `verify_optimization.py` za provjeru ispravnosti integracije poređenjem rezultata optimizovanih algoritama sa prethodno sačuvanim eksperimentalnim rezultatima.
- Verifikacija je obuhvatila obje Bingo instance, šest benchmark instanci, oba algoritma i deset različitih seedova. Svih 160 provjerenih planova zadovoljilo je ograničenja i reproduciralo očekivane vrijednosti funkcije cilja i broja korištenih vozila.
- Ovim je završena faza eksperimentalnog razvoja i odabira konačnih konfiguracija algoritama.

### Završna evaluacija optimizovanih algoritama

- Nakon završetka integracije algoritamskih poboljšanja implementirala sam skriptu `run_final_evaluation.py` za završnu evaluaciju optimizovanih verzija simuliranog kaljenja i tabu pretrage.
- Za završnu evaluaciju koristila sam nove vrijednosti seedova od 11 do 30, koje prethodno nisu korištene tokom eksperimentalnog podešavanja parametara.
- Eksperiment sam provela na dvije vlastite i šest standardnih benchmark instanci. Za svaku kombinaciju algoritma i instance izvršila sam 20 pokretanja uz jednak budžet od 5.000 ocjena, čime je ostvareno ukupno 320 pokretanja.
- Oba algoritma koristila su prethodno odabrane konfiguracije, uključujući usmjereno generisanje susjeda, filtriranje poteza i završnu optimizaciju uklanjanjem ruta.
- Za svako pokretanje evidentirala sam vrijednost funkcije cilja, broj korištenih vozila, vrijeme izvršavanja i pripadajući seed. Za svaku kombinaciju algoritma i instance izračunala sam najbolji, najgori i prosječni rezultat, standardnu devijaciju i broj pobjeda u direktnim poređenjima.
- Svih 320 generisanih planova uspješno je prošlo provjeru dopustivosti.
- Pojedinačne i zbirne rezultate sačuvala sam u datotekama `data/final_runs.csv` i `data/final_summary.csv`, dok sam najbolje pronađene planove sačuvala u datoteci `data/final_best_plans.json`.
- Analizom rezultata završne evaluacije utvrdila sam da je simulirano kaljenje ostvarilo bolji rezultat u 88 od ukupno 160 direktnih poređenja, dok je tabu pretraga ostvarila bolji rezultat u 15 poređenja. U preostalih 57 poređenja algoritmi su ostvarili jednake rezultate.
- Na manjoj Bingo instanci tabu pretraga ostvarila je nešto niži prosječni trošak i manju standardnu devijaciju, dok je na većoj instanci simulirano kaljenje ostvarilo bolji rezultat u 19 od 20 pokretanja, uz prosječnu uštedu od 1.111,96 KM.
- Na heterogenoj benchmark instanci C101.100A oba algoritma dostigla su objavljenu referentnu vrijednost od 8.828,94. Na instanci C201.100A najbolje rješenje simuliranog kaljenja odstupalo je od referentne vrijednosti za 4,03%, dok je odstupanje tabu pretrage iznosilo 9,99%.
- Na Solomonovim instancama C101, R101 i RC201 oba algoritma koristila su veći broj vozila od referentnih rješenja, što ukazuje na prostor za daljnje unapređenje postupka smanjenja broja ruta.
- Posebno zanimljiv rezultat zabilježila sam na instanci C201, gdje je tabu pretraga ostvarila standardnu devijaciju jednaku nuli, ali je kvalitet pronađenog rješenja bio slabiji u odnosu na simulirano kaljenje. Ovaj rezultat pokazuje da stabilnost algoritma ne podrazumijeva nužno visok kvalitet rješenja.
- Završnom evaluacijom optimizovanih algoritama na vlastitim i benchmark instancama zaključila sam eksperimentalni dio projekta
- Dobijeni rezultati predstavljat će osnovu za statističku analizu, grafičko poređenje algoritama i diskusiju njihovih prednosti i ograničenja u seminarskom radu.

### Grafička analiza eksperimentalnih rezultata

- Implementirala sam skriptu `generate_figures.py` korištenjem Python biblioteke Matplotlib za automatsko generisanje grafikona iz prethodno sačuvanih eksperimentalnih rezultata.
- Pripremila sam deset grafikona koji obuhvataju poređenje kvaliteta rješenja, stabilnost algoritama, vrijeme izvršavanja, uticaj parametara, različite operatore generisanja susjeda i odstupanja od referentnih benchmark rješenja.
- Prilikom izrade grafikona koristila sam ujednačen vizuelni stil usklađen sa korisničkim interfejsom aplikacije RouteOps.
- Posebnu pažnju posvetila sam pravilnom prikazivanju različitih kriterija optimizacije kod Solomonovih i heterogenih benchmark instanci.
- Grafikone sam sačuvala u PNG formatu rezolucije 300 DPI i zajedničkom PDF dokumentu radi korištenja u seminarskom radu.
- Automatskim generisanjem grafikona iz CSV datoteka omogućila sam ponovljivost grafičke analize rezultata.

### Priprema tehničke dokumentacije

- Ažurirala sam datoteku `README.md` sa opisom projekta, uputama za instalaciju potrebnih biblioteka, pokretanje aplikacije i ponavljanje završne evaluacije.
- Pripremila sam datoteku `requirements.txt` radi jednostavnije instalacije zavisnosti projekta.
- U datoteci `DATA.md` dokumentovala sam izvore podataka, način računanja cestovnih udaljenosti i vremena vožnje, pretpostavke modela i format sačuvanih podataka.
- Pripremila sam izjavu o korištenju alata vještačke inteligencije u datoteci `AI_USAGE.md`, uključujući primjere prijedloga koje sam izmijenila ili odbacila na osnovu eksperimentalnih rezultata.

### Reorganizacija frontenda i modularizacija JavaScript koda

- Radi lakšeg održavanja i preglednosti projekta reorganizovala sam strukturu frontend datoteka. CSS stilove, slike, ikonice i JavaScript module razdvojila sam u odgovarajuće direktorije.
- Prethodnu JavaScript datoteku od 1.669 linija podijelila sam na manje funkcionalne cjeline koristeći ES module i naredbe import i export.
- Podatke za početni prikaz lokacija i raspoloživih vozila izdvojila sam u zasebnu JSON datoteku.
- Nakon reorganizacije provjerila sam funkcionalnosti aplikacije i ispravnost učitavanja modula, stilova i vizuelnih resursa.

### Reorganizacija Python koda

- Radi preglednosti i lakšeg održavanja projekta organizovala sam Python datoteke u zasebne pakete prema njihovoj funkcionalnosti.
- Implementacije algoritama, generisanje početnih rješenja i postupke optimizacije smjestila sam u paket `algorithms`.
- Skripte za eksperimentalnu analizu, poređenje algoritama i završnu evaluaciju izdvojila sam u paket `experiments`, dok sam pripremu podataka i matrica organizovala unutar paketa `preparation`.
- Prilagodila sam importe i putanje do podataka novoj strukturi projekta.
- Nakon reorganizacije ponovo sam pokrenula verifikaciju optimizacije. Svih 160 planova prošlo je provjeru, a uspješno sam provjerila i učitavanje FastAPI backenda.