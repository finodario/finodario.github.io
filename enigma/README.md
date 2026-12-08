# Enigma I · Simulatore didattico

Tre rotori I–II–III in ordine fisso (da sinistra a destra), riflettore B,
posizioni iniziali e anelli regolabili. Il pannello a spinotti non è simulato.
L'avanzamento precede la cifratura e include il doppio passo del rotore centrale.

- **Browser:** aprire `index.html` in un browser. Tutto il calcolo avviene in locale.
- **Python 3:** `python enigma.py AAAAA` restituisce `BDZGO`.
- **Decifrare:** `python enigma.py BDZGO` restituisce `AAAAA`. Per altre impostazioni usare
  `--start ETN --rings BCD` e riusare i medesimi parametri per decifrare.
- **Test:** `python -m unittest -v` e `node test_enigma.mjs`, dalla cartella del progetto.

Nella demo le lettere ASCII sono portate in maiuscolo; gli altri caratteri restano
invariati e non muovono i rotori. È una comodità della demo, non una proprietà
della macchina originale. Non usare Enigma per proteggere dati reali.

Riferimenti tecnici: [cablaggi](https://www.cryptomuseum.com/crypto/enigma/wiring.htm)
e [funzionamento](https://www.cryptomuseum.com/crypto/enigma/working.htm) (Crypto Museum).
Con posizioni ADU e anelli AAA, il doppio passo si osserva nella sequenza ADV,
AEW, BFX, BFY.
