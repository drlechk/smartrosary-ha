# Smart Rosary for Home Assistant

[Deutsch](#deutsch) · [English](#english) · [Polski](#polski) · [Français](#français) · [Español](#español) · [Português](#português)

[**HACS · Smart Rosary**](https://my.home-assistant.io/redirect/hacs_repository/?owner=drlechk&repository=smartrosary-ha&category=integration) · [HACS setup](https://www.hacs.xyz/docs/faq/custom_repositories/)

```text
https://github.com/drlechk/smartrosary-ha
```

![Four Smart Rosary cards with illustrative household data](docs/family.webp)

## Deutsch

1. Du brauchst Home Assistant ab 2026.12, Bluetooth mit aktiver Verbindung oder einen passenden Proxy und einen Rosary mit App-Kopplung. Getestetes Protokoll der Firmware 2.20.
2. Öffne HACS → ⋮ → Benutzerdefinierte Repositories. Füge die Adresse oben als **Integration** hinzu. Lade **Smart Rosary** herunter und starte Home Assistant neu.
3. Schalte den Rosary ein und trenne andere Bluetooth-Verbindungen. Öffne **Einstellungen → Geräte & Dienste → Integration hinzufügen → Smart Rosary**. Wähle dein Gerät, bestätige und tippe am Rosary auf **Erlauben**. Die Kopplung belegt einen von vier App-Plätzen.
4. Lade die Browserseite neu. Wähle im Dashboard **Bearbeiten → Karte hinzufügen → Smart Rosary**. Wähle den Sensor **Letzter Abruf** und gib der Karte einen Namen. Wiederhole die Kopplung und die Karte für jedes Familienmitglied mit eigenem Rosary.
5. Die Karte zeigt die letzten Werte und sieben Tage mit Verlaufseinträgen. Nach 45 Sekunden Funkpause löst die nächste Erkennung einen neuen Abruf aus. Sehr kurze Neustarts können unerkannt bleiben. Der Rosary bleibt nach der Übertragung frei. Bei widerrufener Freigabe bestätige die erneute Kopplung in Home Assistant.

## English

1. Use Home Assistant 2026.12 or newer, a Bluetooth adapter or proxy supporting active connections and a rosary with app pairing. The simulated protocol matches firmware 2.20.
2. Open HACS → ⋮ → Custom repositories. Add the URL above as an **Integration**. Download **Smart Rosary** and restart Home Assistant.
3. Power on the rosary and disconnect other Bluetooth clients. Open **Settings → Devices & services → Add integration → Smart Rosary**. Choose your device, confirm and tap **Allow** on the rosary. This uses one of four app slots.
4. Reload the browser. Edit your dashboard, add **Smart Rosary**, select the **Last sync** sensor and name the card. Pair each family member’s rosary separately and add one card per device.
5. Last values and seven days of history counts stay visible. A new advertisement after 45 seconds of silence starts a fresh read. Very quick restarts can be missed. The connection closes after sync. If access is revoked, confirm reauthentication in Home Assistant.

## Polski

1. Potrzebujesz Home Assistant 2026.12 lub nowszego, adaptera Bluetooth lub proxy obsługującego aktywne połączenia i różańca z parowaniem aplikacji. Symulacja obejmuje protokół 2.20.
2. W HACS → ⋮ → Repozytoria niestandardowe dodaj powyższy adres jako **Integrację**. Pobierz **Smart Rosary** i uruchom ponownie Home Assistant.
3. Włącz różaniec i rozłącz pozostałe połączenia Bluetooth. Wybierz **Ustawienia → Urządzenia i usługi → Dodaj integrację → Smart Rosary**. Wskaż urządzenie, potwierdź i dotknij **Zezwól** na różańcu. Zajmie to jedno z czterech miejsc.
4. Odśwież stronę. W edycji pulpitu dodaj kartę **Smart Rosary**, wybierz czujnik **Ostatni odczyt** i nadaj karcie nazwę. Dla każdej osoby sparuj osobny różaniec i dodaj kartę.
5. Ostatnie wartości i wykres wpisów z siedmiu dni pozostają widoczne. Nowy odczyt następuje po 45 sekundach ciszy radiowej. Bardzo krótki restart może pozostać niezauważony. Po odczycie połączenie zostaje zamknięte. Po cofnięciu zgody potwierdź ponowne parowanie.

## Français

1. Prévoyez Home Assistant 2026.12 ou ultérieur, un adaptateur ou proxy Bluetooth acceptant les connexions actives et un chapelet compatible avec le jumelage d’applications. Le protocole simulé est celui de la version 2.20.
2. Dans HACS → ⋮ → Dépôts personnalisés, ajoutez l’adresse ci-dessus comme **Intégration**. Téléchargez **Smart Rosary** et redémarrez Home Assistant.
3. Allumez le chapelet et fermez les autres connexions Bluetooth. Dans **Paramètres → Appareils et services → Ajouter une intégration → Smart Rosary**, choisissez votre appareil, confirmez et touchez **Autoriser** sur le chapelet. Une des quatre places sera utilisée.
4. Actualisez la page. Modifiez le tableau de bord, ajoutez la carte **Smart Rosary**, choisissez le capteur **Dernier relevé** et nommez la carte. Répétez pour chaque chapelet de la famille.
5. Les valeurs et le nombre d’entrées sur sept jours restent visibles. Après 45 secondes de silence radio, la prochaine détection déclenche une lecture puis une déconnexion. Un redémarrage rapide peut passer inaperçu. Si l’autorisation est révoquée, confirmez à nouveau le jumelage.

## Español

1. Necesitas Home Assistant 2026.12 o posterior, un adaptador o proxy Bluetooth con conexiones activas y un rosario con vinculación de aplicaciones. La simulación utiliza el protocolo 2.20.
2. En HACS → ⋮ → Repositorios personalizados, añade la dirección anterior como **Integración**. Descarga **Smart Rosary** y reinicia Home Assistant.
3. Enciende el rosario y cierra las demás conexiones Bluetooth. Ve a **Ajustes → Dispositivos y servicios → Añadir integración → Smart Rosary**. Elige el dispositivo, confirma y pulsa **Permitir** en el rosario. Se ocupa una de las cuatro plazas.
4. Recarga la página. Edita el panel, añade la tarjeta **Smart Rosary**, selecciona el sensor **Última lectura** y dale un nombre. Repite el proceso con el rosario de cada familiar.
5. Se conservan los valores y el recuento de registros de siete días. Tras 45 segundos sin señal, la próxima detección inicia la lectura y después se desconecta. Un reinicio rápido puede pasar inadvertido. Si se revoca el acceso, confirma la vinculación de nuevo.

## Português

1. Usa o Home Assistant 2026.12 ou posterior, um adaptador ou proxy Bluetooth com ligações ativas e um terço com emparelhamento de aplicações. A simulação usa o protocolo 2.20.
2. Em HACS → ⋮ → Repositórios personalizados, adiciona o endereço acima como **Integração**. Transfere o **Smart Rosary** e reinicia o Home Assistant.
3. Liga o terço e fecha as outras ligações Bluetooth. Abre **Definições → Dispositivos e serviços → Adicionar integração → Smart Rosary**. Escolhe o dispositivo, confirma e toca em **Permitir** no terço. É ocupada uma das quatro vagas.
4. Atualiza a página. Edita o painel, adiciona o cartão **Smart Rosary**, seleciona o sensor **Última leitura** e dá um nome ao cartão. Repete com o terço de cada pessoa da família.
5. Os valores e o número de registos de sete dias ficam visíveis. Após 45 segundos sem sinal, a próxima deteção inicia a leitura e depois desliga-se. Um reinício rápido pode passar despercebido. Se a autorização for revogada, confirma o emparelhamento de novo.

## Technical notes

This is a community custom integration with a bundled Lovelace card. For manual installation copy `custom_components/smartrosary` into the corresponding Home Assistant config directory and restart. The card registers automatically as `custom:smartrosary-card`. Its entity is the timestamp sensor with a `smartrosary` attribute. The other sensors remain available to native cards and automations.

Pairing requires physical approval. A random grant is stored in the config entry. Subsequent connections only check the existing grant. Removing an entry deletes the stored snapshot. Revoke its pairing slot on the rosary too. The integration does not reset counters or write settings. Individual history records are reduced in memory to daily counts in the Dashboard’s Europe/Berlin calendar. No intention text is requested. Compact or older firmware may omit fields. A total can differ from the history chart because the chart counts entries, including individual decades. The last successful sync time identifies the snapshot. Radio dropouts and another client holding the device can resemble a power cycle.

Prayer history is personal. Share dashboards only with the household members who agreed to share their data. Protect Home Assistant backups and the recorder database. The example uses simulated data. Hardware verification is pending.

Run `python -m pip install -r requirements-test.txt` under Python 3.14 and `python -m pytest -q`. For the card install Playwright for Node and Chromium and run `node tests/card.cjs`. Smart Rosary branding and code follow the [project license](LICENSE). Home Assistant and its [logo](https://github.com/home-assistant/assets/tree/master/logo) belong to the Open Home Foundation.
