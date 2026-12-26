# Dylan Vault

App personale per la collezione di Dylan Dog. Non ufficiale.

- `index.html`: l'app, con il catalogo dentro.
- `novita.json`: uscite lette dal sito Sergio Bonelli Editore. Lo aggiorna GitHub ogni 4 ore (`.github/workflows/uscite.yml`).
- `strumenti/aggiorna.py`: legge le uscite.
- `strumenti/crea_catalogo.py`: rigenera `catalogo.json` da Wikipedia e ComicsBox.
- `strumenti/costruisci.py`: rimette il catalogo dentro `index.html`.

## Metterla online

1. Su GitHub crea un repository vuoto e pubblico chiamato `dylan-vault`.
2. Da questa cartella: `git push -u origin main`.
3. Settings → Pages → Deploy from a branch → `main` / root.
4. Actions → «Uscite Dylan Dog» → Run workflow, per provare subito l'aggiornamento.

## Backup

Menu (tre puntini) → «Invia CSV fuori dal telefono». Per tornare indietro: «Ripristina da CSV o JSON».

Il catalogo deriva da Wikipedia in italiano, licenza CC BY-SA 4.0.
