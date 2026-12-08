# Enigma Desktop

Enigma I in **Python e Tkinter**. Programma portatile, in italiano, per Windows e senza dipendenze esterne. Tutta l’elaborazione avviene in locale.

> **Uso didattico.** Enigma non è una cifratura sicura per i dati di oggi. Non usare quest’app per documenti riservati, password o dati personali.

## Avvio

1. Scarica [Enigma Desktop (ZIP)](https://dariofinocchiaro.it/enigma-desktop/enigma-desktop.zip) ed estrai la cartella.
2. Verifica di avere Python 3 con Tkinter. Fai doppio clic su `enigma_desktop.pyw` oppure apri il Terminale nella cartella ed esegui `py -3 enigma_desktop.pyw`.
3. Premi **Prova AAAAA**: l’output atteso è `BDZGO`, con posizioni e anelli iniziali `AAA`.

## Preset dei rotori

1. Imposta **Posizioni** iniziali e **Anelli**; poi premi **Salva preset…** e scegli un nome.
2. Anche dopo aver chiuso l’app, scegli il preset dall’elenco e premi **Carica preset**.
3. Per aggiornare un preset, salvalo con lo stesso nome e conferma la sostituzione.

Su Windows i preset sono conservati in `%LOCALAPPDATA%\EnigmaDesktop\presets.json`. Contengono solo nomi e impostazioni dei rotori, non testi o file. Si usano sia nella scheda Testo sia nella scheda File.

## Testo e file

- **Testo:** i rotori si muovono per le lettere A–Z; si conserva il maiuscolo o minuscolo, mentre i caratteri non A–Z non cambiano. Per decifrare, incolla l’output nel campo iniziale e usa le stesse impostazioni.
- **File:** scegli un campione fino a 1 MiB e salvalo come `.enigma`. Per recuperarlo, seleziona **Decifra un file** con le stesse posizioni e gli stessi anelli. L’app non sovrascrive i file esistenti.
- La modalità file usa un formato dimostrativo proprio: ogni byte è rappresentato da due lettere prima di passare per i rotori. Non è compatibile con il campo testo del simulatore web. L’hash del formato serve per rilevare errori, non per garantire sicurezza.

Rotori I–II–III da sinistra a destra, riflettore B, doppio avanzamento e nessun pannello a spine. Per eseguire le prove, compreso il pulsante Tkinter: `py -3 enigma_desktop.pyw --test`.

## Screenshot Windows (versione iniziale)

![Scheda Testo: AAAAA diventa BDZGO](screenshots/testo.png)

![Scheda File: pulsanti Cifra un file e Decifra un file](screenshots/file.png)

[Pagina del progetto](https://dariofinocchiaro.it/enigma-desktop/) · [Simulatore web animato](https://dariofinocchiaro.it/enigma/)
