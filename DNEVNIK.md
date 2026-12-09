# Dnevnik rada

## 2026-12-04 - Početak projekta

- Napravila sam lokalni folder RouteOps i inicijalizirala Git repozitorij.
- Dodala sam osnovni opis projekta i otvorila dnevnik rada.
- Ručno sam izračunala raspored i trošak probne rute pa ih uporedila s Python programom. Rezultati se podudaraju: 60 km, 112 KM i povratak u 10:30.
- Provjerila sam da program prijavljuje preopterećenje, kasni povratak u depo i zabranu pristupa kamionu.

- Dovršila sam unos koordinata za depo i 100 poslovnica.
- Pokrenula sam skriptu koja učitava koordinate iz Excela i preko OSRM-a sprema cestovne udaljenosti i vremena vožnje za obje instance.

- Napravila sam malu i veliku Bingo instancu s pretpostavljenim podacima o potražnji, prijemu robe, istovaru, pristupu i floti.
- Za obje Bingo instance definisala sam dva tipa vozila. Kombi ima kapacitet od 1.300 kg i trošak od 40 KM po korištenju plus 1,20 KM/km. Kamion ima kapacitet od 6.500 kg i trošak od 70 KM po korištenju plus 1,70 KM/km. Kapaciteti i troškovi su pretpostavke projekta.
- Kombi koristim za manje isporuke, a kamion za veće količine robe. U modelu minimarketima dodjeljujem kombije, hipermarketima kamione, a supermarketima mogu pristupiti oba tipa vozila.
- U maloj instanci raspoloživo je 5 kombija i 6 kamiona, a početni plan koristi 2 kombija i 3 kamiona. U velikoj je raspoloživo 14 kombija i 22 kamiona, a početni plan koristi 14 kombija i 17 kamiona.

- Pokrenula sam simulirano kaljenje i tabu pretragu na obje Bingo instance s istim početnim planovima, seedom 42 i budžetom od 5.000 ocjena po algoritmu. Oba algoritma su smanjila trošak početnog plana i vratila dopustive rute.

- Uporedila sam simulirano kaljenje i tabu pretragu na obje Bingo instance, s 10 istih seedova i 5.000 ocjena po pokretanju. Sačuvala sam pojedinačne rezultate te najbolji, prosječni i najgori trošak.

- Uporedila sam oba algoritma na šest benchmark instanci s 10 seedova i 5.000 ocjena po pokretanju. Sačuvala sam rezultate svih 120 pokretanja i odstupanja od referentnih rješenja prema pravilima svake grupe.

- Provela sam 120 pokretanja simuliranog kaljenja i tabu pretrage na šest benchmark instanci. Koristila sam iste seedove i isti broj ocjena za oba algoritma te sačuvala rezultate i poređenje s objavljenim referencama.
- Napravila sam demo ekran za Bingo i benchmark instance s prikazom ruta, rasporeda, troška i dopustivosti plana. Za Bingo rute dodala sam prikaz putanje po cestama.
- Dodala sam poređenje oba algoritma na istoj instanci, uz isti seed i isti broj ocjena, s mogućnošću pregleda oba plana na mapi.

- Dodala sam kreiranje instance klikom na mapu i provjerila ga na odabranim Bingo lokacijama. Aplikacija izračunava cestovnu matricu, popunjava izostavljene podatke i prikazuje plan dostave.