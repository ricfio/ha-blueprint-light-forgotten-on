Voglio ottimizzare il blueprint Home Assistant “Light Forgotten On”.

Obiettivo principale:
gestire una luce lasciata accesa presumibilmente per errore, sapendo però che durante alcune fasce orarie — per esempio la notte — la luce può rimanere accesa intenzionalmente e non deve generare notifiche.

Prima di modificare qualsiasi file:

1. Leggi le istruzioni del progetto e tutti i file coinvolti.
2. Analizza il blueprint esistente, la documentazione e il changelog.
3. Valuta criticamente trigger, condizioni, finestre orarie, durata minima, notifiche, azioni mobile, TTS, modalità di esecuzione e gestione delle risposte.
4. Presenta una proposta tecnica concisa con:
   - problemi individuati;
   - comportamento desiderato;
   - modifiche minime necessarie;
   - eventuali compromessi.
5. Non modificare nulla finché non confermo il piano.

Requisiti funzionali:

- La luce deve essere controllata solo durante fasce orarie configurabili.
- La luce accesa durante le ore escluse, ad esempio la notte, non deve generare notifiche.
- Deve essere gestito anche il caso in cui la luce sia stata accesa prima dell’inizio della fascia di controllo e sia ancora accesa quando la fascia inizia.
- Evitare, quando possibile, un controllo continuo ogni minuto.
- Preferire una logica basata su:
  - transizione della luce a `on` con durata minima;
  - controllo all’inizio di una fascia oraria, se la luce è già accesa da abbastanza tempo.
- Le finestre orarie devono essere semplici da capire e configurare.
- Valutare se servono davvero due slot indipendenti oppure se una configurazione più semplice sarebbe sufficiente.
- Gestire correttamente slot disabilitati, giorni vuoti e fasce che attraversano la mezzanotte.
- Evitare notifiche duplicate per lo stesso episodio di luce accesa.
- Quando la luce torna `off`, l’episodio deve considerarsi concluso.
- L’automazione non deve accumulare esecuzioni in coda mentre attende una risposta mobile.
- Le azioni delle notifiche devono essere filtrate correttamente e non devono reagire ad azioni appartenenti ad altre automazioni.
- L’azione “Turn off now” deve spegnere la luce.
- L’azione “Leave on” deve sospendere l’avviso in modo prevedibile e documentato, senza introdurre helper obbligatori se è possibile evitarlo.
- TTS tramite Alexa deve restare opzionale.
- Le notifiche mobile devono restare opzionali.
- Non aggiungere complessità solo per rendere il blueprint più generico.
- Privilegiare semplicità, comportamento prevedibile e configurazione intuitiva.

Vincoli:

- Mantieni il blueprint separato da `Binary Sensor Alert`.
- Non trasformarlo in un blueprint generico per altri tipi di entità.
- Mantieni l’inglese per nomi, descrizioni, messaggi e documentazione del repository.
- Conserva il comportamento esistente quando non è in conflitto con i requisiti sopra.
- Fai modifiche mirate e non introdurre dipendenze esterne o helper obbligatori senza una motivazione forte.
- Non cambiare la versione finché non lo richiedo esplicitamente.
- Non creare, modificare o fare push di commit Git.

Dopo la mia conferma:

1. Applica solo il piano approvato.
2. Verifica che lo YAML sia valido.
3. Controlla input, selector, trigger, condizioni, azioni, timeout e modalità di esecuzione.
4. Aggiorna README e CHANGELOG solo se necessario.
5. Esegui una revisione finale del diff.
6. Distingui chiaramente i controlli statici dai test non eseguibili senza una vera istanza Home Assistant.
7. Proponi un messaggio di commit Conventional Commits, senza creare il commit.
