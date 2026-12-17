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