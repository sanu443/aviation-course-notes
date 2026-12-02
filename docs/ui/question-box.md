# Question box: model and plan usage (`index.html` `#compune`, `app.js`)

The box itself (`#i-text`, send, stop) is in [screens](screens.md#chat-chat).

## Choosing the model

As in ChatGPT, in the question box. `#b-model` shows the current model's name without its note (`deseneazaModel`). A press opens `#meniu-model` above the box: the title „Model", one entry per model with its note on a second line and a tick on the current one. A choice saves it (`alegeModel`); a click outside or Escape closes the list. The hidden `<select id="s-model">` holds the list and the choice: `intra` fills it from `/api/modele`, the rest reads it.

Labels: `auto` is „Implicit (recomandat)" with GitHub Copilot and „Implicit (consum mai mare)" with ChatGPT, whose light model (`recomandat`, Luna) is „… (recomandat, economic)" and is chosen by default. The model is remembered per subscription (`cheieModel`: settings `model`, `model_chatgpt`). It can be changed between questions; the next question uses it.

## ChatGPT plan usage

`consum`, data from [`CodexAccount.usage`](../authentication/chatgpt.md#the-plans-usage-codexaccountusage): `#consum` inside `#plan-chatgpt` draws one small bar per window, „5 ore" and „săptămână", amber from 75 %, red from 90 %, reset time in the tooltip (`deseneazaConsum`). `alerteaza` shows `#alerta-consum` above the question box at 50, 75, 90 % and at the limit (the highest reached, once per window, period and threshold), with `#b-economic` „Treceți la GPT-6-Luna" when another model is chosen (the account's `recomandat` model; `economic`) and `#b-alerta-inchide`. Dismissed alerts are kept in the setting `consum_vazut` (the page's storage is lost at each start). Read when the main screen opens, after each answer and every 5 minutes; with GitHub Copilot nothing is shown.
