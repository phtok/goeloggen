# Sommer-Zähler 2026 — Backend

Backend des Aktions-Cockpits [`apps/sommer-zaehler/`](../../apps/sommer-zaehler/).
Zieht live aus dem Werkzeug-Supabase (`dagcsnfrlbpxcmdimnrw`) über drei
Aggregat-RPCs. Es verlassen **nur Summen** die Datenbank, keine Personendaten.

## Aufbau der App (mehrseitig)

Die Kampagne ist eine mehrseitige App in `apps/sommer-zaehler/`, geklammert
durch die gemeinsame Unter-Leiste (`data-onpage` von `nav.js`):
**Cockpit** (`index.html`) · **Aktivitäten** (`aktivitaeten.html`, Zeitband +
Protokoll) · **Kosten** (`kosten.html`) · **Multiplikatoren**
(`multiplikatoren.html`) — dazu verlinkt **Links** (`../utm-generator/`) und
**Mail** (`../mail-editor/`). (Im Backend heisst die Tabelle weiterhin
`sommer2026_massnahmen`; „Aktivität" ist nur die Oberflächen-Benennung.)
Geteiltes CSS/JS liegt in `campaign.css` und `campaign.js`; jede Seite bindet
beide ein und rendert per Element-Guards nur ihre eigenen Abschnitte, so bleibt
der Code einfach (eine Datei, aus dem Cache). Der Hub-Eintrag `sommer-zaehler`
bleibt die Startseite; die Unterseiten sind nur über die Leiste erreichbar.

## Datenmodell

Eine Zeile in `public.sommer2026_signups` = eine Anmeldung im Gratis-Zeitraum.
Dimensionen: `produkt` (wos/gtv) · `sprache` (de/en) · `format`
(papier/digital/stream) · `tarif` (standard/ermaessigt) · `intervall`
(monatlich/jaehrlich) · `status` (neu/bleibt/gekuendigt/laeuft-aus) · `source` ·
`ext_id` (Dedup). Schema und RPCs: [`schema.sql`](./schema.sql).

RPCs (für `anon` per Publishable-Key aufrufbar, wie in `statistik.html`):
`sommer2026_stats` (Breakdown), `sommer2026_timeline` (Momentum je Tag),
`sommer2026_kohorten` (der 3-Monats-Moment), `sommer2026_kanaele` (Attribution
je Herkunftsweg), `sommer2026_attribution` (feiner: je UTM-Motiv),
`sommer2026_trichter` (Wirkungskette Sichtbarkeit→Bindung),
`sommer2026_massnahmen_public` (Massnahmen-Protokoll, kuratiert),
`sommer2026_ereignisse` (Einzel-Anmeldungen der letzten 14 Tage für «Was ist
passiert?» – stundengenau gerundet, ohne jede Personenspalte),
`sommer2026_kuendigungen` (laufende Kündigungen: Tag der Kündigung, Ende des
Zugangs, Abstand zur Anmeldung).

**Laufende Kündigungen.** `status = 'gekuendigt'` sagt nur *dass*, nicht *wann*
und nicht *bis wann*. Das Zeitliche steht im Roh-Protokoll der Ingestion: Der
Uscreen-Webhook `subscription_canceled` bringt `access_ends_at` mit. Die RPC
`sommer2026_kuendigungen` liest von dort statt aus einer eigenen Spalte – so
gibt es keine zweite Wahrheit und keinen Deploy nachzuziehen. Wichtig für die
Lesart: **gekündigt heisst nicht weg.** Uscreen beendet den Zugang zum Ende der
laufenden Frist, bei diesen Abos also meist erst im Oktober oder November, wenn
die drei Gratismonate ohnehin abgelaufen wären. Das Cockpit zeigt darum beide
Zahlen nebeneinander (Abschnitt «Laufende Kündigungen»). Zeilen aus dem
Uscreen-Vollabgleich vom 10. August tragen kein Ereignis und kommen mit
`tag = null` herein – sie zählen mit und werden in der Anzeige als datumslos
ausgewiesen.

## Attribution (Woher) und Kosten

`kanal` (newsletter / mailer / social / popup / website / empfehlung / andere)
hält den **Herkunftsweg** je Anmeldung als groben Bucket. Darunter wird das
**volle UTM-Tupel** roh gespeichert (`utm_source` / `utm_medium` / `utm_campaign`
/ `utm_content`) plus `landing_path` und die offene `selbstauskunft` («Wie sind
Sie aufmerksam geworden?», E-Mail-redigiert). So bleibt sichtbar, welches
**Motiv** (z. B. `reel_ernst_zuercher` vs. `footer_link`) getragen hat, nicht nur
welcher Kanal. Die Ingestion (Paperform / Uscreen) schreibt das mit; der
`kanal`-Bucket wird daraus abgeleitet. Die **Kosten** liegen (wie Preise und
Zielmarken) im `CONFIG`-Block der Seite; daraus rechnet das Cockpit Kosten je Abo
(CPA) und den Rückfluss je eingesetztem Franken. Der Folgejahr-Umsatz rechnet
je **Zahlungswährung** getrennt (`waehrung` je Anmeldung; goetheanum.tv
rechnet ausschliesslich in EUR) mit den **echten Preisen** aus den
Kampagnen-Formularen bzw. dem Uscreen-Store (`CONFIG.preise`, Stand
17.7.2026); die EUR-Summe fliesst über `CONFIG.eurChf` in die
CHF-Gesamtsumme ein.

## Wirkungskette und Aktivitäten-Protokoll

Das Cockpit liest die Aktion als **Kette gemessener Zahlen**, nicht als
Einzelwerte: **Reichweite → Klicks → Abschlüsse → Geblieben**
(`sommer2026_trichter`). Alle vier Stufen sind gemessen, **nicht** eine im
Eintrag gewählte Kategorie: Reichweite = Summe der `reichweite`, Klicks = Summe
der `klicks` (beide aus den Aktivitäten); Abschlüsse = Anzahl Anmeldungen,
Geblieben = Anmeldungen mit Status `bleibt` (beide live aus `sommer2026_signups`).
Darum zeigt der Trichter zusätzlich die **Reichweite je Kanal** (Social,
Newsletter, Popup …), client-seitig aus den Aktivitäten summiert. Reichweite und
Klicks werden direkt beim Eintrag der Aktivität erfasst (oder später über
Bearbeiten). Das frühere Feld „Aufgabe der Aktivität" (`rolle`) ist aus der
Oberfläche entfernt, weil es dieselben vier Wörter trug wie die Trichterstufen
und so den Eindruck erweckte, es steuere die Zählung – die Spalte bleibt in der
DB, wird aber nicht mehr gepflegt.

Quelle ist das **Aktivitäten-Protokoll** `sommer2026_massnahmen` – eine Zeile je
Aktivität (Newsletter, Inserat, Post) mit Datum, Kanal, Kosten, Reichweite,
Klicks, einer öffentlichen **`notiz`** (klärende Präzisierung, z. B. „Reichweite =
geöffnete Mails, nicht versendete") und **internen** Notizen (`beobachtung` /
`entscheidung`). Die internen Freitext-Spalten verlassen die DB **nie**: der
öffentliche RPC `sommer2026_massnahmen_public` gibt nur die kuratierten Zahlen
plus `notiz` zurück. So wird CPA je **Aktivität** rechenbar (nicht nur je Bucket),
und aus der Aktion wird eine lesbare Geschichte statt eines Datenhaufens.

**Eintragen und Bearbeiten** über die RPCs `sommer2026_massnahme_eintragen` und
`…_aendern` (offener Schreibweg fürs Team, Muster Link-Register; `notiz` ist
Bestandteil beider). Im Cockpit lässt sich jede Aktivität **direkt im Zeitband
anklicken** – der Chip lädt die Zeile in die Bearbeiten-Maske. Chips mit Notiz
tragen sie als Zeile im Chip und einen goldenen Rand.

## Ströme und Tarife

Sechs Ströme: Wochenschrift DE Papier · DE Digital · EN Papier · EN Digital,
goetheanum.tv DE · EN — je mit Tarifstufe (Standard/Ermässigt) und Zahlungsweise
(Monatlich/Jährlich). Die Aktion ist «3 Monate gratis, jederzeit kündbar»; nach
drei Monaten fällt je Kohorte die Bleibe-Entscheidung (`status` → bleibt /
gekuendigt / laeuft-aus).

## Betrieb: gepflegte Backend-Tabelle

Zahlen werden in `sommer2026_signups` gepflegt (CSV-Import / kleiner Upsert),
die Seite zieht live daraus — kein Commit je Aktualisierung nötig. `ext_id`
verhindert Doppelzählung beim erneuten Import.

## Live-Anbindung (je Quelle, sobald Zugang vorliegt)

Geplant je Quelle eine Ingestion (Supabase Edge Function + `pg_cron`), die nach
`sommer2026_signups` upsertet. Benötigt wird:

- **Zoho-Stand (seit 5. Dezember 2026):** Der Export vom 4. Dezember liegt
  ohne Namen in `sommer2026_zoho_stand`; die RPC `sommer2026_wos_stand` gibt
  Summen je Zustand (zahlt · laeuft_aus · gekuendigt_bezahlt ·
  nicht_umgewandelt · offen). Kein Schlüssel zu `sommer2026_signups` – der
  Export trägt keine E-Mail; die Einreichungen bleiben darum auf `neu`, und das
  Cockpit rechnet die Wochenschrift-Quote aus dem Zoho-Stand. Neuer Export:
  Tabelle leeren, neu laden, `stand` setzen. Auswertung:
  `docs/wochenschrift-zoho-04-12.md`.
- **Uscreen (goetheanum.tv):** Admin-API-Token **oder** täglicher Subscriber-CSV.
  Felder: Anmeldedatum, Plan-Name (→ Sprache, Tarif, Intervall), Status
  (trialing/active/cancelled), **Trial-Ende** (= 3-Monats-Moment). Offen: DE/EN
  getrennte Stores oder ein Store mit Plan-Tags? «3 Monate gratis» als Trial
  oder Coupon?
- **Zoho (Wochenschrift):** Zoho Subscriptions (Billing) **oder** CRM — OAuth-
  Client (Client-ID/-Secret + Refresh-Token, Read-Scope) **oder** planbarer
  Export. Felder: Start-/Erstelldatum, Plan-Code (→ Papier/Digital, Tarif,
  Intervall, Sprache), Status, Erst-Abbuchungsdatum. Plus die Zuordnung
  Plan-Code → Dimension. Zoho = Wahrheitsstand für WoS.
- **Paperform:** API-Key **oder** Webhook je Formular (DE/EN) — nur als
  Echtzeitpuls «gerade angemeldet»; entprellt gegen Zoho.

## Uscreen-Webhook (aktiv)

Edge Function [`ingest-uscreen/index.ts`](./ingest-uscreen/index.ts) nimmt
Uscreen-Webhooks entgegen (kein API-Key nötig) und upsertet nach
`sommer2026_signups` (`source='uscreen'`, Dedup über `ext_id` =
`subscription_id`). Jeder Payload wird PII-redigiert (E-Mail/Name → `***`) in
`sommer2026_ingest_raw` geloggt, um das Mapping am ersten echten Event zu
verfeinern.

- **URL:** `…/functions/v1/ingest-uscreen?key=<webhook_secret>`
  (Secret liegt in `sommer2026_config`, nicht im Code/Repo).
- **In Uscreen:** Settings → Webhooks → obige URL; Events *subscription
  created / canceled* (und *payment/charge* für die Umwandlung `bleibt`).
- **Attribution:** Das Event «User Created» liefert `utm_params` (volles
  UTM-Tupel aus Uscreens Session-Erfassung) und die Custom-Field-Antwort
  «Wie sind Sie auf uns aufmerksam geworden?» (Slot `custom_field_1`,
  Schlüssel im Payload = Fragetext). Die Function heftet beides an die
  Anmeldung derselben Person (nur wo leer) und mappt auf `kanal`;
  Registrierungen zählen nie als Abo. Rückwirkend lässt sich dasselbe über
  den People-CSV-Export ziehen (Filter «Created on date», enthält
  UTM-Spalten; so am 18.7. für den Altbestand geschehen).
- **Herkunftsland (`land`, seit 24.7.):** Die Sprache lässt sich bei
  goetheanum.tv nicht messen — die Uscreen-Plan-Titel sind durchweg deutsch, und
  DE- wie EN-Landingpage führen in **dasselbe** Angebot (`?o=84317`). Auch das
  Link-Register hilft kaum: 47 der 64 UTM-Tupel sind für beide Sprachen
  registriert (dieselbe Spur, nur andere Landingpage), womit
  `spracheAusRegister` leer zurückkommt und der deutsche Titel-Rat stehen
  bleibt. Darum wird das **Land aus der Zahlung** (`order_paid.country_code`)
  mitgeschrieben: gemessen statt geraten. Es kommt mit dem Zahlungs-Ereignis,
  wird bei der Anlage aus dem Roh-Log nachgezogen und sonst vom `isPay`-Zweig
  nachgetragen. Land ist **nicht** Sprache — es beantwortet nur die Frage, wie
  viel Nachfrage von ausserhalb des deutschen Sprachraums kommt (RPC
  `sommer2026_herkunft`, im Cockpit unter «Woher die Abos kommen»).
  Paperform liefert kein Land; dort ist die Sprache am Formular gemessen.
- **Deploy:** Workflow [`deploy-ingest-uscreen.yml`](../../.github/workflows/deploy-ingest-uscreen.yml)
  deployt die Funktion, sobald sich ihre Quelle auf `main` ändert — von Hand
  deployt fiel die Produktion schon einmal hinter das Repo zurück (#482).
- **Aktions-Isolierung:** jede Neuanmeldung (`subscription_assigned` u. ä.) im
  Aktionszeitraum zählt als `neu`. Trials hinterlegen eine Kreditkarte, darum ist
  `transaction_id` **kein** Unterscheidungsmerkmal. Verlängerungen legen nichts an
  (nur Neuanmeldungen). Kündigung → `gekuendigt`. **Umwandlung (seit 5. Oktober
  2026):** die erste Zahlung über 0 frühestens 80 Tage nach der Anmeldung setzt
  `bleibt` (Gratiszeit 90 Tage; die 0.00-Zahlung bei der Anmeldung ist nur die
  hinterlegte Karte). Die bis dahin eingegangenen Zahlungen sind einmalig aus
  dem Roh-Log nachgetragen; `sommer2026_faellig()` zählt fällig · bezahlt ·
  gekündigt. Zeitlich
  begrenzt durch `aktion_start` **und `aktion_ende`**; schärfer stellbar über
  `aktion_coupon` / `aktion_plan`.
- **Die Aktion hat ein Ende (`aktion_ende`, seit 25. August).** Nach hinten war
  die Zählung offen, und das hatte Folgen: Anmeldungen ab dem 12. August liefen
  weiter in die Aktionszahlen, obwohl das Angebot 84317 seither **drei Tage
  Probe** gibt statt drei Monate gratis – drei dieser Personen zahlten binnen
  drei Tagen und standen dennoch als Gratis-Probeabo in der Zählung. Solche
  Zeilen werden weiterhin geschrieben, aber als **`art = 'nachfrist'`**: sichtbar
  in der Tabelle, ausserhalb der View `sommer2026_neuabos` und damit ausserhalb
  jeder Zahl – derselbe Weg wie `verlaengerung`. Kündigungen dieser Personen
  kommen weiter an (`patchStatus` geht über `dedup_key` und kennt die Art nicht).
  Dieselbe Regel steht zusätzlich als **Trigger an der Tabelle**
  (`sommer2026_art_nach_frist`), weil ein Deploy ausbleiben kann – genau das
  geschah am 25. August, als der Workflow an einem abgelaufenen
  `SUPABASE_ACCESS_TOKEN` scheiterte – und weil es mehr Schreibwege gibt als die
  zwei Funktionen (Zoho-Import, manuelle Nachträge).

> **Offen: `SUPABASE_ACCESS_TOKEN` ist abgelaufen.** Seit dem 25. August
> scheitern beide Deploy-Workflows mit `401 Unauthorized`; die Produktion läuft
> auf dem Funktionsstand vom 10. August. Fachlich ist das aufgefangen (der
> Trigger oben erzwingt die Frist-Grenze in der Datenbank), aber jede künftige
> Änderung an den Ingestionen bleibt liegen, bis das Repo-Secret erneuert ist:
> Supabase → Account → Access Tokens → neues Token, dann in den
> Repo-Secrets ersetzen.
- **Abos ohne Aktionsangebot (`art = 'anderes_angebot'`, 25. August).** Derselbe
  Test wie bei `verlaengerung`, nur vorwärts: Ein Abo mit drei Gratismonaten kann
  in den ersten 85 Tagen keine echte Zahlung haben. Sechs goetheanum.tv-Zeilen
  hatten eine – vier **App-Käufe über Apple** (Angebote 210182/211202), ein
  **ermässigtes Jahresabo** (85072) und eine **Sofortzahlung am Anmeldetag**. Auf
  diesen Angeboten gibt es sieben Tage Probe statt drei Monate gratis. Sie fallen
  aus der Zählung, aber nicht aus der Würdigung: Wer die Mail liest und dann in
  der App abonniert, ist sehr wohl Wirkung der Aktion – darum stehen sie im
  Bericht. Einmalige Korrektur, keine laufende Regel; seit `aktion_ende`
  entstehen keine Aktionszeilen mehr, die zu prüfen wären.
- **Scharf/Log:** zählt nur wenn `sommer2026_config.aktion_aktiv = 'true'`,
  sonst reiner Log-Modus.

## Paperform-Webhook (Wochenschrift, aktiv)

Edge Function [`ingest-paperform/index.ts`](./ingest-paperform/index.ts) nimmt die
Formular-Einreichungen entgegen (Paperform → After submission → Webhook, **kein
API-Key nötig**). Das Formular ist die Aktion – jede Einreichung zählt als `neu`
(`produkt='wos'`). Es gibt **vier Formulare** (Währung EUR/CHF × Sprache DE/EN);
Sprache, Währung und Format je Formular über die URL:
`…/ingest-paperform?key=<secret>&sprache=de&waehrung=eur` (bzw. `&sprache=en`,
`&waehrung=chf`, optional `&format=papier|digital`). Tarif/Intervall werden aus
den Feldern erraten und am ersten echten Payload verfeinert (Roh-Log).

## Entdopplung (Dupletten filtern)

Strikt über `dedup_key`:
- Innerhalb einer Quelle: eine Zeile je Abonnent (mehrere Events derselben
  Person – Anmeldung, Zahlung, Verlängerung, Kündigung – aktualisieren dieselbe
  Zeile, statt neue anzulegen).
- Über Quellen hinweg (Paperform **und** Zoho für dieselbe WoS-Person):
  `dedup_key = <produkt>:<gesalzener E-Mail-Hash>` – E-Mail wird **nur gehasht**
  gespeichert (Salt in `sommer2026_config.hash_salt`), nie im Klartext.

## Fest im Cockpit hinterlegt

Im `CONFIG`-Block von `apps/sommer-zaehler/campaign.js`: Aktionsstart/-ende,
Zielmarken je Strom, Preise je Tarif/Intervall, angenommene Bleibe-Quote,
Dunkelfeld-Anteile, Ergebnis der Abschalt-Probe. Nur diese Werte ersetzen —
die Aggregation rechnet unverändert weiter.

Echt sind Preise und Zielmarken (Formular- und Uscreen-Preise Stand 17. Juli,
GF-Vorgabe 500). Annahme bleibt allein die **Bleibe-Quote**: Die Aktion läuft
drei Monate gratis, die erste Kohorte entscheidet frühestens Anfang Oktober
2026 — bis dahin trägt keine Anmeldung den Status `bleibt`.

Die **Dunkelfeld-Anteile** (`CONFIG.dunkel`) sind eine datierte Lesart und
gehören bei jeder neuen Auswertung nachgezogen (stand / doc / anteile), zuletzt
`docs/wirkungs-lesart-08-08.md` vom 8. August (nachrechenbar: das gleichnamige `.js` daneben). Sie verteilt die Anmeldungen ohne Spur aus drei Ankern: Grundlinie
der Tageskurve vor der ersten Mail-Welle, gemessene Anteile desselben Fensters,
Selbstauskunft. Historie: `wirkungs-lesart-18-07.md`, `-22-07`, `-24-07`, `-07-08` und
die Abschalt-Probe der bezahlten Anzeige (`abschaltprobe-anzeige-27-07.md`).
