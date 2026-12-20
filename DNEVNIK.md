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

## 2026-12-20 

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