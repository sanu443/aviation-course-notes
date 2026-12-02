# HTTP API

## Access (`Handler.allowed`)

Exact `Host: 127.0.0.1:<port>` and the key as an HttpOnly, SameSite=Strict cookie set by the first page load (`/?k=<key>`). POST needs `application/json`. A Content-Security-Policy allows only the app's own files.

GET: `/` (page), `/fig/<8 hex>` (course figure), files of `web/`. Everything else is POST `/api/<name>` → method `api_<name>` of `App`, JSON in and out. Errors: `{eroare, detalii}`; 503 while starting.

| `/api/…` | In | Out |
|---|---|---|
| `stare` | | `pornit`, `conectat`, `cont`, `gazda`, `setari`, `cadere` (true if the last run did not end normally; also present next to `eroare`); or `eroare`, `detalii` |
| `cadere_vazuta` | | the crash notice was answered; `cadere` becomes false |
| `setari` | `model`, `model_chatgpt`, `tema`, `furnizor`, `consum_vazut` (dismissed usage alerts, a list) (any) | all settings |
| `modele` | | `[{id, nume, recomandat}]` of the active subscription |
| `consum` | `nou` (skip the 60 s reuse) | ChatGPT: `plan`, `blocat`, `ferestre` `[{fel, procent, resetare}]`; `{}` with GitHub Copilot or if unreadable |
| `conectare` | `furnizor`, and for GitHub `gazda`, `metoda` (`web`/`cod`) | login state; makes that subscription active |
| `conectare_stare` | | login state |
| `conectare_acord` | `da` | answers the plain-file question (GitHub) |
| `conectare_anulare` | | |
| `deschide` | | reopens the announced sign-in page |
| `deconectare` | | signs out of the active subscription |
| `jurnal` | `mesaj`, `unde` | records an error seen by the page |
| `jurnal_folder` | | opens the journal folder in Explorer: `folder` |
| `jurnal_export` | | writes the report on the Desktop: `fisier`, `nume`, `folder`, `text` |
| `conversatii` | `text` (optional: words that must all occur in title or messages; case and diacritics ignored; at most 12 words) | `[{id, titlu, data}]`, newest first; with `text` also `fragment` (the words in context) when they are not all in the title |
| `conversatie` | `id` | whole conversation, `lucru` = being answered |
| `redenumire` | `id`, `titlu` | |
| `stergere` | `id` | also stops it and deletes the CLI sessions |
| `pagina` | `adresa` (`met/10/02`), `text` (an answer, optional) | `titlu`, `curs`, `capitol`, `text`; with `text` also `evidentiate` (blocks the answer comes from) and `sectiune` ([sources](../ui/sources.md)) |
| `surse` | `adrese`, `text` | `[{adresa, curs, capitol, titlu, sectiune, evidentiate}]` for the course pages an answer cites (`chest/…` left out) |
| `figuri` | `adrese`, `text` | `[{id, legenda, adresa, paragraf}]` of those pages, closest first; `paragraf` = beside a paragraph the text uses |
| `cursuri` | | `cursuri` (contents), `stare` (what the reader saved) |
| `curs_stare` | any of `pagina` + `pozitie`, `citita`, `semn` (`{adresa, da}`), `marime` | |
| `curs_cauta` | `text`, `curs` (optional) | `[{adresa, titlu, fragment}]` |
| `insemnare` | `adresa`, `inceput`, `sfarsit`, `text`, `culoare`, `nota`, `id` (to change one) | the saved highlight; `{}` if invalid |
| `insemnare_stergere` | `id` | |
| `chestionar` | | both question sets |
| `opreste` | `id` | stops the answer |
| `chat` | `text`, `id`, `repeta` | JSON lines, below; 409 if empty or already answering |

## Chat stream

`{t:'id', id, titlu}` first, then any of `{t:'pas', v}`, `{t:'delta', v}`, `{t:'sterge'}`, and finally `{t:'gata', v, oprit}` or `{t:'eroare', v, detalii}`. If the window reloads, the answer is still finished and saved.

Adding an endpoint: write `api_x(self, h, b)`, call `api('x', …)` in `app.js`, add a row here.
