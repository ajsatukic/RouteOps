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