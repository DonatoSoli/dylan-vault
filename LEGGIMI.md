# Dylan Vault

App personale per la collezione di Dylan Dog. Non ufficiale.

- `index.html`: l'app, con il catalogo dentro.
- `novita.json`: uscite lette dal sito Sergio Bonelli Editore. Lo aggiorna GitHub ogni 4 ore (`.github/workflows/uscite.yml`).
- `avvisi.json`: uscite già segnalate, per non ripetere gli avvisi.
- `gsap.min.js`: libreria delle animazioni (GSAP, licenza standard gratuita).
- `strumenti/aggiorna.py`: legge le uscite e prepara gli avvisi.
- `strumenti/crea_catalogo.py`: rigenera `catalogo.json` da Wikipedia e ComicsBox.
- `strumenti/costruisci.py`: rimette il catalogo dentro `index.html`.

## Metterla online

1. Su GitHub crea un repository vuoto e pubblico chiamato `dylan-vault`.
2. Da questa cartella: `git push -u origin main`.
3. Settings → Pages → Deploy from a branch → `main` / root.
4. Actions → «Uscite Dylan Dog» → Run workflow, per provare subito l'aggiornamento.

## Avvisi

GitHub apre una issue, che arriva per email, quando viene annunciata un'uscita e di nuovo 3 giorni prima che esca. I giorni si cambiano con `PRIMA` in `strumenti/aggiorna.py`.

## Backup

Menu (tre puntini) → «Invia CSV fuori dal telefono». Per tornare indietro: «Ripristina da CSV o JSON».

Il catalogo deriva da Wikipedia in italiano, licenza CC BY-SA 4.0.
