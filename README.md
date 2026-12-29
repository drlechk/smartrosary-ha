# Smart Rosary for Home Assistant

[Deutsch](#deutsch) · [English](#english) · [Polski](#polski) · [Français](#français) · [Español](#español) · [Português](#português)

[**HACS · Smart Rosary**](https://my.home-assistant.io/redirect/hacs_repository/?owner=drlechk&repository=smartrosary-ha&category=integration) · [HACS setup](https://www.hacs.xyz/docs/faq/custom_repositories/)

```text
https://github.com/drlechk/smartrosary-ha
```

![Four Smart Rosary cards with illustrative household data](docs/family.webp)

[**Automation · Blueprint**](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fdrlechk%2Fsmartrosary-ha%2Fblob%2Fmain%2Fblueprints%2Fsmartrosary-reminder.yaml) · [YAML](blueprints/smartrosary-reminder.yaml)

## Deutsch

[**Karten und Automationen**](https://drlechk.github.io/smartrosary-ha/de.html#examples) · Licht beim Gebet, Erinnerung um 20 Uhr und Akkuwarnung unter 20 %

Meldet der Rosary beim ersten Lesen 0 %, prüft die Integration den Wert in derselben Verbindung. Ohne Bestätigung bleibt der Akkustand unbekannt.

Tippe auf einen Tag, um die gebeteten Geheimnisse zu sehen. Die Farbe zeigt die Gruppe, der Farbton das Gesätz. Schraffierte Abschnitte markieren Gebete mit Anliegen. Nach dem Update erscheinen die Farben beim nächsten erfolgreichen Verlaufsabruf.

Im Karteneditor kannst du zwischen Übersicht, Wochenverlauf, Anliegen und Kompakt wählen. Die Karte trennt das aktuelle Anliegen vom letzten markierten Gebet. Datum und Uhrzeit stammen aus dem Verlauf. Der Titel ist ein Hinweis aus dem heutigen Datenbestand des Zeitplans und wird nur bei genau einem passenden Eintrag angezeigt. Auf einem Rosary mit eigenem Lesezugang für Home Assistant kannst du die App während eines Abrufs per Bluetooth verbinden und bei Bedarf WLAN einschalten. Aktualisiere dafür Firmware und Integration. Beim C3 und bei älterer Firmware warte das Ende des Abrufs ab.

Die Karte zeigt den Titel des aktiven Anliegens und den Stand des letzten Abrufs. Wer die Entität sehen kann, sieht auch den Titel.

1. Du brauchst Home Assistant ab 2026.12, Bluetooth mit aktiver Verbindung oder einen passenden Proxy und einen Rosary mit App-Kopplung. Getestetes Protokoll der Firmware 2.20.
2. Öffne HACS → ⋮ → Benutzerdefinierte Repositories. Füge die Adresse oben als **Integration** hinzu. Lade **Smart Rosary** herunter und starte Home Assistant neu.
3. Schalte den Rosary ein und trenne andere Bluetooth-Verbindungen. Öffne **Einstellungen → Geräte & Dienste → Integration hinzufügen → Smart Rosary**. Wähle dein Gerät, bestätige und tippe am Rosary auf **Erlauben**. Die Kopplung belegt einen von vier App-Plätzen.
4. Die Suche wartet, bis du den Rosary einschaltest. Lade die Seite nach dem Neustart neu. Öffne **Dashboard → Bearbeiten → Karte hinzufügen → Smart Rosary**, wähle deinen Rosary und speichere. Ein eigener Kartenname ist optional.
5. Bei Erkennung und danach jede Minute bei frischen Signalen erfolgt ein kurzer Abruf. Unter **Konfigurieren** sind 0 (nur bei Erkennung), 1, 5, 15 und 30 Minuten möglich. **Jetzt aktualisieren** fordert einen Abruf an. Eine Funkpause ab 45 Sekunden gilt als neuer Start.

**[Erinnerung einrichten](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fdrlechk%2Fsmartrosary-ha%2Fblob%2Fmain%2Fblueprints%2Fsmartrosary-reminder.yaml)**

Wähle **Letzter Abruf** und z. B. 20 Uhr. Home Assistant meldet, wenn heute Daten fehlen oder beim letzten Abruf kein passendes Gesätz vorlag. Ohne aktiven Zeitplan oder bei passendem Eintrag bleibt es still, sofern heute Daten vorliegen. Die Karte zeigt den letzten Stand. Optional kannst du bei den weiteren Aktionen einen eingerichteten Echo mit der Nachricht `{{ reminder }}` auswählen. Die Firmware speichert keine Anliegen-ID. Ein passender Eintrag ist ein Hinweis anhand von Tag, Geheimnis, Gesätz und Anliegen-Markierung. Mehrdeutige Zuordnungen oder fehlende Daten lösen eine Prüfmeldung aus.

## English

[**Cards and automations**](https://drlechk.github.io/smartrosary-ha/en.html#examples) · Prayer light, 8 pm reminder and low battery alert below 20%

If the first reading is 0%, the integration checks it again on the same connection. Without confirmation, the battery level stays unknown.

Tap a day to see which mysteries you prayed. The color identifies the group and the shade identifies the decade. Stripes mark prayers with an intention. After updating, the colors appear at the next successful history sync.

In the editor choose Overview, Weekly history, Intentions or Compact. The current intention is separate from the last marked prayer. The date and time come from history. A suggested title appears only for one matching entry in the currently stored schedule. On a rosary with a dedicated Home Assistant reader, you can connect the app over Bluetooth during a read and optionally turn on Wi-Fi. Update both the firmware and the integration. On the C3 and older firmware, wait for the read to finish.

The card shows the active intention title and last sync status. Anyone with access to the entity can see the title.

1. Use Home Assistant 2026.12 or newer, a Bluetooth adapter or proxy supporting active connections and a rosary with app pairing. The simulated protocol matches firmware 2.20.
2. Open HACS → ⋮ → Custom repositories. Add the URL above as an **Integration**. Download **Smart Rosary** and restart Home Assistant.
3. Power on the rosary and disconnect other Bluetooth clients. Open **Settings → Devices & services → Add integration → Smart Rosary**. Choose your device, confirm and tap **Allow** on the rosary. This uses one of four app slots.
4. Setup keeps looking while you turn on your rosary. Refresh the browser, then open **Dashboard → Edit → Add card → Smart Rosary**. Choose your rosary and save. A custom name is optional.
5. Reads on discovery and every minute with fresh signals. Configure 0 (on discovery only), 1, 5, 15 or 30 minutes or use **Refresh now**. A gap of 45 seconds counts as a new wake.

**[Import reminder](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fdrlechk%2Fsmartrosary-ha%2Fblob%2Fmain%2Fblueprints%2Fsmartrosary-reminder.yaml)**

Select **Last sync** and a time such as 20:00. Home Assistant reports missing data today or no matching decade at the last sync. With fresh data it stays quiet for an inactive schedule or a match. The card shows the last snapshot. An optional action can announce `{{ reminder }}` on a configured Echo. Firmware history carries no intention ID. A match is inferred from date, mystery, decade and the intention flag. Ambiguity or missing detail produces a check notice.

## Polski

[**Karty i automatyzacje**](https://drlechk.github.io/smartrosary-ha/pl.html#examples) · Światło podczas modlitwy, przypomnienie o 20:00 i alert baterii poniżej 20%

Jeśli pierwszy odczyt wynosi 0%, integracja sprawdza go ponownie w tym samym połączeniu. Bez potwierdzenia poziom baterii pozostaje nieznany.

Dotknij dnia, aby zobaczyć odmówione tajemnice. Kolor oznacza część różańca, a odcień dziesiątkę. Kreskowanie oznacza modlitwę w intencji. Po aktualizacji kolory pojawią się po kolejnym udanym odczycie historii.

Wybierz Przegląd, Tydzień, Intencje lub Kompaktowy. Karta oddziela bieżącą intencję od ostatniej oznaczonej modlitwy. Data i godzina pochodzą z historii. Tytuł jest sugerowany tylko przy jednym dopasowaniu w zapisanym planie. Jeśli różaniec ma osobny kanał odczytu dla Home Assistant, podczas odczytu możesz połączyć aplikację przez Bluetooth i w razie potrzeby włączyć Wi-Fi. Zaktualizuj oprogramowanie różańca i integrację. W przypadku C3 i starszego oprogramowania poczekaj na zakończenie odczytu.

Karta pokazuje tytuł aktywnej intencji i ostatni stan. Tytuł widzą osoby mające dostęp do encji.

1. Potrzebujesz Home Assistant 2026.12 lub nowszego, adaptera Bluetooth lub proxy obsługującego aktywne połączenia i różańca z parowaniem aplikacji. Symulacja obejmuje protokół 2.20.
2. W HACS → ⋮ → Repozytoria niestandardowe dodaj powyższy adres jako **Integrację**. Pobierz **Smart Rosary** i uruchom ponownie Home Assistant.
3. Włącz różaniec i rozłącz pozostałe połączenia Bluetooth. Wybierz **Ustawienia → Urządzenia i usługi → Dodaj integrację → Smart Rosary**. Wskaż urządzenie, potwierdź i dotknij **Zezwól** na różańcu. Zajmie to jedno z czterech miejsc.
4. Wyszukiwanie trwa do włączenia różańca. Odśwież stronę, wybierz **Panel → Edytuj → Dodaj kartę → Smart Rosary**, wybierz różaniec i zapisz. Nazwa jest opcjonalna.
5. Odczyt po wykryciu i co minutę przy świeżym sygnale. Ustaw 0 (tylko po wykryciu), 1, 5, 15 lub 30 minut albo wybierz **Odśwież teraz**. Przerwa 45 sekund oznacza nowe uruchomienie.

**[Importuj przypomnienie](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fdrlechk%2Fsmartrosary-ha%2Fblob%2Fmain%2Fblueprints%2Fsmartrosary-reminder.yaml)**

Wybierz **Ostatni odczyt** i np. 20:00. Home Assistant powiadomi o braku odczytu dzisiaj lub pasującej dziesiątki. Karta pokazuje ostatni odczyt. Możesz wysłać `{{ reminder }}` do skonfigurowanego Echo. Historia nie zawiera identyfikatora intencji. Dopasowanie opiera się na dniu, tajemnicy, dziesiątce i znaczniku intencji. Niepewność powoduje prośbę o sprawdzenie.

## Français

[**Cartes et automatisations**](https://drlechk.github.io/smartrosary-ha/fr.html#examples) · Lumière pendant la prière, rappel à 20 h et alerte sous 20 % de batterie

Si la première mesure indique 0 %, l’intégration vérifie à nouveau la valeur sur la même connexion. Sans confirmation, le niveau de batterie reste inconnu.

Touchez un jour pour voir les mystères priés. La couleur indique le groupe et la nuance la dizaine. Les hachures signalent une intention. Après la mise à jour, les couleurs apparaîtront à la prochaine synchronisation de l’historique.

Choisis Aperçu, Semaine, Intentions ou Compacte. La carte distingue l’intention actuelle de la dernière prière marquée. L’historique fournit la date et l’heure. Un titre est proposé uniquement en cas de correspondance unique dans le calendrier enregistré. Si le chapelet dispose d’un canal de lecture dédié à Home Assistant, tu peux connecter l’application par Bluetooth pendant la lecture et activer le Wi-Fi si nécessaire. Mets à jour le micrologiciel et l’intégration. Sur le C3 et les anciens micrologiciels, attends la fin de la lecture.

La carte affiche le titre de l’intention active et le dernier état. Les personnes ayant accès à l’entité voient aussi le titre.

1. Prévoyez Home Assistant 2026.12 ou ultérieur, un adaptateur ou proxy Bluetooth acceptant les connexions actives et un chapelet compatible avec le jumelage d’applications. Le protocole simulé est celui de la version 2.20.
2. Dans HACS → ⋮ → Dépôts personnalisés, ajoutez l’adresse ci-dessus comme **Intégration**. Téléchargez **Smart Rosary** et redémarrez Home Assistant.
3. Allumez le chapelet et fermez les autres connexions Bluetooth. Dans **Paramètres → Appareils et services → Ajouter une intégration → Smart Rosary**, choisissez votre appareil, confirmez et touchez **Autoriser** sur le chapelet. Une des quatre places sera utilisée.
4. La recherche reste active pendant que vous allumez le chapelet. Actualisez la page. Dans **Tableau de bord → Modifier → Ajouter une carte → Smart Rosary**, choisissez votre chapelet et enregistrez. Le nom est facultatif.
5. Lecture à la détection et chaque minute si le signal est récent. Choisissez 0 (à la détection), 1, 5, 15 ou 30 minutes ou **Actualiser**. Une pause de 45 secondes marque un nouveau démarrage.

**[Importer le rappel](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fdrlechk%2Fsmartrosary-ha%2Fblob%2Fmain%2Fblueprints%2Fsmartrosary-reminder.yaml)**

Choisissez **Dernier relevé** et par exemple 20 h. Home Assistant signale une absence de données du jour ou de dizaine correspondante. La carte montre le dernier relevé. Vous pouvez envoyer `{{ reminder }}` à un Echo configuré. L’historique ne contient pas d’identifiant d’intention. La correspondance repose sur le jour, le mystère, la dizaine et le marqueur d’intention. En cas de doute, vérifiez le relevé.

## Español

[**Tarjetas y automatizaciones**](https://drlechk.github.io/smartrosary-ha/es.html#examples) · Luz al rezar, recordatorio a las 20:00 y aviso de batería por debajo del 20 %

Si la primera lectura indica un 0 %, la integración vuelve a comprobarla en la misma conexión. Sin confirmación, el nivel de batería queda como desconocido.

Toca un día para ver los misterios rezados. El color indica el grupo y el tono la decena. Las rayas señalan las oraciones con intención. Tras actualizar, los colores aparecerán cuando se sincronice el historial.

Elige Resumen, Semana, Intenciones o Compacta. La intención actual se muestra separada de la última oración marcada. La fecha y hora proceden del historial. Solo se sugiere un título si hay una única coincidencia en el calendario almacenado. Si el rosario tiene un canal de lectura para Home Assistant, puedes conectar la app por Bluetooth durante una lectura y activar el wifi si lo necesitas. Actualiza el firmware y la integración. Con el C3 o un firmware anterior, espera a que termine la lectura.

La tarjeta muestra el título de la intención activa y el último estado. Quien tenga acceso a la entidad podrá leer el título.

1. Necesitas Home Assistant 2026.12 o posterior, un adaptador o proxy Bluetooth con conexiones activas y un rosario con vinculación de aplicaciones. La simulación utiliza el protocolo 2.20.
2. En HACS → ⋮ → Repositorios personalizados, añade la dirección anterior como **Integración**. Descarga **Smart Rosary** y reinicia Home Assistant.
3. Enciende el rosario y cierra las demás conexiones Bluetooth. Ve a **Ajustes → Dispositivos y servicios → Añadir integración → Smart Rosary**. Elige el dispositivo, confirma y pulsa **Permitir** en el rosario. Se ocupa una de las cuatro plazas.
4. La búsqueda continúa mientras enciendes el rosario. Recarga la página y abre **Panel → Editar → Añadir tarjeta → Smart Rosary**. Elige el rosario y guarda. El nombre es opcional.
5. Lectura al detectar y cada minuto con señal reciente. Configura 0 (solo al detectar), 1, 5, 15 o 30 minutos o pulsa **Actualizar ahora**. Una pausa de 45 segundos se considera un nuevo inicio.

**[Importar recordatorio](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fdrlechk%2Fsmartrosary-ha%2Fblob%2Fmain%2Fblueprints%2Fsmartrosary-reminder.yaml)**

Selecciona **Última lectura** y por ejemplo las 20:00. Home Assistant avisa si faltan datos de hoy o una decena coincidente. La tarjeta muestra la última lectura. Puedes enviar `{{ reminder }}` a un Echo configurado. El historial no incluye el identificador de la intención. Se comparan el día, misterio, decena y marca de intención. Si hay dudas se solicita una comprobación.

## Português

[**Cartões e automações**](https://drlechk.github.io/smartrosary-ha/pt.html#examples) · Luz durante a oração, lembrete às 20:00 e aviso de bateria abaixo de 20%

Se a primeira leitura indicar 0 %, a integração volta a verificar o valor na mesma ligação. Sem confirmação, o nível da bateria fica desconhecido.

Toca num dia para veres os mistérios rezados. A cor indica o grupo e o tom a dezena. As riscas assinalam as orações com intenção. Após a atualização, as cores surgem na próxima sincronização do histórico.

Escolhe Resumo, Semana, Intenções ou Compacta. A intenção atual é distinta da última oração marcada. A data e a hora vêm do histórico. Só é sugerido um título quando o calendário guardado tem uma única correspondência. Se o rosário tiver um canal de leitura dedicado ao Home Assistant, podes ligar a aplicação por Bluetooth durante a leitura e ativar o Wi-Fi se precisares. Atualiza o firmware e a integração. No C3 e em versões anteriores do firmware, espera pelo fim da leitura.

O cartão mostra o título da intenção ativa e o último estado. Quem tiver acesso à entidade pode ler o título.

1. Usa o Home Assistant 2026.12 ou posterior, um adaptador ou proxy Bluetooth com ligações ativas e um terço com emparelhamento de aplicações. A simulação usa o protocolo 2.20.
2. Em HACS → ⋮ → Repositórios personalizados, adiciona o endereço acima como **Integração**. Transfere o **Smart Rosary** e reinicia o Home Assistant.
3. Liga o terço e fecha as outras ligações Bluetooth. Abre **Definições → Dispositivos e serviços → Adicionar integração → Smart Rosary**. Escolhe o dispositivo, confirma e toca em **Permitir** no terço. É ocupada uma das quatro vagas.
4. A pesquisa continua enquanto ligas o terço. Atualiza a página e abre **Painel → Editar → Adicionar cartão → Smart Rosary**. Escolhe o terço e guarda. O nome é opcional.
5. Leitura ao detetar e a cada minuto com sinal recente. Configura 0 (só ao detetar), 1, 5, 15 ou 30 minutos ou usa **Atualizar agora**. Uma pausa de 45 segundos conta como novo arranque.

**[Importar lembrete](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fdrlechk%2Fsmartrosary-ha%2Fblob%2Fmain%2Fblueprints%2Fsmartrosary-reminder.yaml)**

Seleciona **Última leitura** e por exemplo as 20:00. O Home Assistant avisa se faltarem dados de hoje ou uma dezena correspondente. O cartão mostra a última leitura. Podes enviar `{{ reminder }}` para um Echo configurado. O histórico não inclui o identificador da intenção. Comparam-se dia, mistério, dezena e marca de intenção. Em caso de dúvida é pedida uma verificação.

## Technical notes

On Home Assistant 2026.12, use Settings → Marketplace for the custom repository. This is a community custom integration with a bundled Lovelace card. For manual installation copy `custom_components/smartrosary` into the corresponding Home Assistant config directory and restart. The card registers automatically as `custom:smartrosary-card`. Its entity is the timestamp sensor with a `smartrosary` attribute. The other sensors remain available to native cards and automations.

Pairing requires physical approval. A random grant is stored in the config entry. Subsequent connections only check the existing grant. Removing an entry deletes the stored snapshot. Revoke its pairing slot on the rosary too. The integration does not reset counters or write settings. Individual history records are reduced in memory to daily counts in the Home Assistant time zone. The separate week_segments attribute contains only daily counts by mystery, decade and intention flag. It is excluded from recording. A complete chaplet uses the height of five decades. The schedule reader uses the read cursor and skips descriptions. The local snapshot keeps the current and last matching titles. Both separate title attributes are excluded from recording. Anyone with access to this entity can see the title. Public screenshots omit that attribute. History entries have no stable intention ID, and edits made after prayer can affect attribution. A successful read confirms a transfer, not a particular power-on time. Compact or older firmware may omit fields. A total can differ from the history chart because the chart counts entries, including individual decades. The last successful sync time identifies the snapshot. Radio dropouts and another client holding the device can resemble a power cycle.

Prayer history is personal. Share dashboards only with the household members who agreed to share their data. Protect Home Assistant backups and the recorder database. The example uses simulated data. Firmware 2.20 was observed synchronizing on a real device with 0.1.0. The scheduler, minute interval and retained pairing were also verified with firmware 2.20 after a Core restart. The blueprint defaults to German. Its three messages can be customized during import. Each rosary needs its own automation. The reminder reports the saved state, including when a later prayer has not synced yet.

Run `python -m pip install -r requirements-test.txt` under Python 3.14 and `python -m pytest -q`. From a sibling checkout of Dashboard and smartrosary-language, run `node scripts/sync-history.mjs --check` to verify the bundled colors and mystery names. Omit `--check` to refresh them. For the card install Playwright for Node and Chromium and run `node tests/card.cjs`. Smart Rosary branding and code follow the [project license](LICENSE). Home Assistant and its [logo](https://github.com/home-assistant/assets/tree/master/logo) belong to the Open Home Foundation.
