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