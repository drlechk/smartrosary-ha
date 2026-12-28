"""Generate the six static installation guides and blueprint links."""

import json
from html import escape
from pathlib import Path
from shutil import copytree
from urllib.parse import quote

REPO = "https://github.com/drlechk/smartrosary-ha"
LANGS = {
    "de": "Deutsch",
    "en": "English",
    "pl": "Polski",
    "fr": "Français",
    "es": "Español",
    "pt": "Português",
}
COPY = {
    "de": [
        "Dein Gebetsverlauf zu Hause",
        "Verbinde deinen Rosenkranz per Bluetooth mit Home Assistant. Jedes Familienmitglied kann eine eigene Karte mit sieben Tagen Gebetsverlauf, Akkustand und dem aktuellen Anliegen einrichten.",
        "Einrichten",
        "Öffne in Home Assistant ab 2026.12 den Marketplace. Füge das GitHub-Repository als benutzerdefinierte Integration hinzu, installiere Smart Rosary und starte Home Assistant neu.",
        "Öffne Geräte & Dienste → Integration hinzufügen → Smart Rosary. Schalte den Rosary ein und bestätige die Kopplung am Gerät. Ein Bluetooth-Adapter oder Proxy mit aktiven Verbindungen ist erforderlich.",
        "Lade das Dashboard neu. Wähle Bearbeiten → Karte hinzufügen → Smart Rosary, wähle deinen Rosary und speichere. Ein Name ist optional.",
        "Automationen für deinen Alltag",
        "Licht zum Gebet",
        "Wähle „Letzter Abruf“, eine dimmbare Lampe und die lichtreichen Geheimnisse. Beim ersten Erkennen des dritten Gesätzes stellt Home Assistant das Licht auf 35 %. Alternativ kann ein neu abgeschlossenes Gesätz die Lampe einschalten.",
        "Erinnerung am Abend",
        "Wähle „Letzter Abruf“ und 20 Uhr. Home Assistant meldet fehlende Daten oder ein noch nicht erfasstes Tagesanliegen. Bei unklarer Zuordnung bittet es um Prüfung. Als zusätzliche Aktion kannst du eine Ansage auf deinem Echo einrichten.",
        "Zeit zum Aufladen",
        "Wähle den Akkusensor. Fällt der Ladestand unter 20 %, erhältst du eine Nachricht in Home Assistant. Die nächste Meldung kommt erst nach erneutem Unterschreiten. Meldet der Rosary beim ersten Lesen 0 %, prüft die Integration den Wert in derselben Verbindung. Ohne Bestätigung bleibt der Akkustand unbekannt.",
        "Vorlage importieren",
        "Was die Karte weiß",
        "Der Rosary überträgt bei Erkennung und danach standardmäßig jede Minute, solange er sichtbar bleibt. Kurze Abschnitte zwischen Abrufen können fehlen. Die Firmware speichert keine Anliegen-ID. Ein passendes Gesätz ist ein Hinweis anhand von Tag, Geheimnis und Markierung. Wer die Entität sieht, kann auch den Titel lesen.",
        "Vier Karten mit Beispieldaten",
        "Anleitung und Hilfe",
        "Farbmodus",
    ],
    "en": [
        "Your prayer history at home",
        "Connect your rosary to Home Assistant over Bluetooth. Give each family member a card with seven days of prayer history, battery level and the active intention.",
        "Setup",
        "Open Marketplace in Home Assistant 2026.12 or later. Add the GitHub repository as a custom integration, install Smart Rosary and restart Home Assistant.",
        "Open Devices & services → Add integration → Smart Rosary. Turn on the rosary and confirm pairing on the device. Use a Bluetooth adapter or proxy supporting active connections.",
        "Reload the dashboard. Select Edit → Add card → Smart Rosary, choose your rosary and save. A name is optional.",
        "Automations for everyday life",
        "Prayer lighting",
        "Select Last sync, a dimmable lamp and the luminous mysteries. Set brightness to 35% when the third decade is first observed. You can also trigger on a newly completed decade.",
        "Evening reminder",
        "Select Last sync and 20:00. Home Assistant reports missing data, an unrecorded daily intention or an uncertain match. Add an optional announcement on a configured Echo.",
        "Time to recharge",
        "Select the battery sensor. When it drops below 20%, Home Assistant sends a notification. It only repeats on another downward crossing. If the first reading is 0%, the integration checks it again on the same connection. Without confirmation, the battery level stays unknown.",
        "Import blueprint",
        "How to read the card",
        "The integration reads on discovery and then every minute by default while visible. Short events can go unnoticed. History has no intention ID. A match uses the day, mystery, decade and intention flag. Anyone with access to the entity can read the title.",
        "Four cards with sample data",
        "Setup and help",
        "Appearance",
    ],
    "pl": [
        "Historia modlitwy w domu",
        "Połącz różaniec z Home Assistant przez Bluetooth. Każdy domownik może mieć kartę z historią siedmiu dni, stanem baterii i bieżącą intencją.",
        "Konfiguracja",
        "W Home Assistant od wersji 2026.12 otwórz Marketplace. Dodaj repozytorium GitHub jako integrację niestandardową, zainstaluj Smart Rosary i uruchom Home Assistant ponownie.",
        "Otwórz Urządzenia i usługi → Dodaj integrację → Smart Rosary. Włącz różaniec i zatwierdź parowanie na urządzeniu. Potrzebny jest adapter lub proxy Bluetooth obsługujące aktywne połączenia.",
        "Odśwież panel. Wybierz Edytuj → Dodaj kartę → Smart Rosary. Wybierz różaniec i zapisz. Nazwa jest opcjonalna.",
        "Automatyzacje na co dzień",
        "Światło do modlitwy",
        "Wybierz Ostatni odczyt, ściemnianą lampę i tajemnice światła. Po wykryciu trzeciej dziesiątki ustaw jasność na 35%. Możesz też wybrać zakończenie dziesiątki.",
        "Wieczorne przypomnienie",
        "Wybierz Ostatni odczyt i 20:00. Home Assistant zgłosi brak danych, brak wpisu dla dzisiejszej intencji lub niejasne dopasowanie. Możesz dodać komunikat na Echo.",
        "Ładowanie",
        "Wybierz czujnik baterii. Powiadomienie pojawi się po spadku poniżej 20%. Kolejne dopiero po ponownym przekroczeniu progu. Jeśli pierwszy odczyt wynosi 0%, integracja sprawdza go ponownie w tym samym połączeniu. Bez potwierdzenia poziom baterii pozostaje nieznany.",
        "Importuj schemat",
        "Jak czytać kartę",
        "Odczyt następuje po wykryciu i domyślnie co minutę, gdy urządzenie jest widoczne. Krótkie zdarzenia mogą umknąć. Historia nie zawiera identyfikatora intencji. Liczą się dzień, tajemnica, dziesiątka i znacznik. Osoby z dostępem do encji widzą tytuł.",
        "Cztery karty z przykładowymi danymi",
        "Instrukcja i pomoc",
        "Motyw",
    ],
    "fr": [
        "Votre historique de prière à la maison",
        "Connectez votre chapelet à Home Assistant en Bluetooth. Chaque membre de la famille peut afficher sept jours de prière, la batterie et son intention sur une carte.",
        "Installation",
        "Dans Home Assistant 2026.12 ou ultérieur, ouvrez Marketplace. Ajoutez le dépôt GitHub comme intégration personnalisée, installez Smart Rosary et redémarrez Home Assistant.",
        "Ouvrez Appareils et services → Ajouter une intégration → Smart Rosary. Allumez le chapelet et confirmez le jumelage sur l’appareil. Un adaptateur ou proxy Bluetooth acceptant les connexions actives est nécessaire.",
        "Rechargez le tableau de bord. Choisissez Modifier → Ajouter une carte → Smart Rosary. Choisissez votre chapelet et enregistrez. Le nom est facultatif.",
        "Automatisations du quotidien",
        "Éclairage de prière",
        "Choisissez Dernier relevé, une lampe réglable et les mystères lumineux. Réglez la lumière à 35 % dès la détection de la troisième dizaine ou à la fin d’une dizaine.",
        "Rappel du soir",
        "Choisissez Dernier relevé et 20 h. Home Assistant signale un relevé manquant, une intention sans dizaine enregistrée ou une correspondance incertaine. Ajoutez éventuellement une annonce sur Echo.",
        "Recharge",
        "Choisissez le capteur de batterie. Vous recevez une notification chaque fois que la charge passe sous 20 %. Si la première mesure indique 0 %, l’intégration vérifie à nouveau la valeur sur la même connexion. Sans confirmation, le niveau de batterie reste inconnu.",
        "Importer le modèle",
        "Comprendre la carte",
        "La lecture a lieu à la détection puis chaque minute par défaut si le chapelet reste visible. Une étape brève peut passer inaperçue. L’historique sans identifiant d’intention permet de comparer le jour, le mystère, la dizaine et le marqueur. Toute personne ayant accès à l’entité voit le titre.",
        "Quatre cartes avec des données fictives",
        "Guide et aide",
        "Thème",
    ],
    "es": [
        "Tu historial de oración en casa",
        "Conecta el rosario a Home Assistant por Bluetooth. Cada persona puede tener su tarjeta con siete días de oración, batería e intención activa.",
        "Instalación",
        "En Home Assistant 2026.12 o posterior abre Marketplace. Añade el repositorio de GitHub como integración personalizada, instala Smart Rosary y reinicia Home Assistant.",
        "Abre Dispositivos y servicios → Añadir integración → Smart Rosary. Enciende el rosario y confirma el enlace en el dispositivo. Usa un adaptador o proxy Bluetooth con conexiones activas.",
        "Recarga el panel. Elige Editar → Añadir tarjeta → Smart Rosary, selecciona tu rosario y guarda. El nombre es opcional.",
        "Automatizaciones cotidianas",
        "Luz para rezar",
        "Selecciona Última lectura, una luz regulable y los misterios luminosos. Ajusta la luz al 35 % al detectar la tercera decena o al completar una decena.",
        "Recordatorio nocturno",
        "Selecciona Última lectura y las 20:00. Home Assistant avisa si faltan datos, si no consta la intención de hoy o si la coincidencia es dudosa. Puedes añadir un aviso por Echo.",
        "Recargar la batería",
        "Selecciona el sensor de batería. Home Assistant avisa cada vez que la carga baja del 20 %. Si la primera lectura indica un 0 %, la integración vuelve a comprobarla en la misma conexión. Sin confirmación, el nivel de batería queda como desconocido.",
        "Importar plantilla",
        "Cómo leer la tarjeta",
        "La lectura se realiza al detectar el rosario y por defecto cada minuto si sigue visible. Pueden perderse eventos breves. El historial no incluye el identificador de la intención. Se comparan el día, misterio, decena y marca. Quien tenga acceso a la entidad verá el título.",
        "Cuatro tarjetas con datos de ejemplo",
        "Guía y ayuda",
        "Tema",
    ],
    "pt": [
        "O teu histórico de oração em casa",
        "Liga o terço ao Home Assistant por Bluetooth. Cada pessoa pode ter um cartão com sete dias de oração, bateria e intenção ativa.",
        "Instalação",
        "No Home Assistant 2026.12 ou posterior abre o Marketplace. Adiciona o repositório GitHub como integração personalizada, instala o Smart Rosary e reinicia o Home Assistant.",
        "Abre Dispositivos e serviços → Adicionar integração → Smart Rosary. Liga o terço e confirma o emparelhamento no dispositivo. Usa um adaptador ou proxy Bluetooth com ligações ativas.",
        "Atualiza o painel. Escolhe Editar → Adicionar cartão → Smart Rosary. Seleciona o terço e guarda. O nome é opcional.",
        "Automações para o dia a dia",
        "Luz para rezar",
        "Seleciona Última leitura, uma luz regulável e os mistérios luminosos. Ajusta a luz para 35 % ao detetar a terceira dezena ou ao terminar uma dezena.",
        "Lembrete à noite",
        "Escolhe Última leitura e 20:00. O Home Assistant avisa se faltarem dados, se não houver registo da intenção de hoje ou se a correspondência for duvidosa. Podes adicionar um aviso no Echo.",
        "Carregar a bateria",
        "Escolhe o sensor da bateria. Recebes um aviso sempre que a carga descer abaixo dos 20 %. Se a primeira leitura indicar 0 %, a integração volta a verificar o valor na mesma ligação. Sem confirmação, o nível da bateria fica desconhecido.",
        "Importar modelo",
        "Como ler o cartão",
        "A leitura ocorre ao detetar o terço e, por predefinição, a cada minuto enquanto estiver visível. Eventos breves podem passar despercebidos. Sem identificador de intenção, comparam-se dia, mistério, dezena e marca. Quem tiver acesso à entidade pode ler o título.",
        "Quatro cartões com dados de exemplo",
        "Guia e ajuda",
        "Tema",
    ],
}

DETAILS = {
    "de": [
        "Karten und Automationen",
        "Im Karteneditor kannst du zwischen Übersicht, Wochenverlauf, Anliegen und Kompakt wählen. Die Karte trennt das aktuelle Anliegen vom letzten markierten Gebet. Datum und Uhrzeit stammen aus dem Verlauf. Der Titel ist ein Hinweis aus dem heutigen Datenbestand des Zeitplans und wird nur bei genau einem passenden Eintrag angezeigt. Tippe auf einen Tag, um die gebeteten Geheimnisse zu sehen. Die Farbe zeigt die Gruppe, der Farbton das Gesätz. Schraffierte Abschnitte markieren Gebete mit Anliegen. Nach dem Update erscheinen die Farben beim nächsten erfolgreichen Verlaufsabruf.",
        "Der Rosary erlaubt nur eine Bluetooth-Verbindung. Ein Abruf kann die Verbindung der App kurz verzögern. Für längere Sitzungen wähle unter Konfigurieren 0 Minuten.",
        "Licht beim Gebet, Erinnerung um 20 Uhr und Akkuwarnung unter 20 %",
    ],
    "en": [
        "Cards and automations",
        "In the editor choose Overview, Weekly history, Intentions or Compact. The current intention is separate from the last marked prayer. The date and time come from history. A suggested title appears only for one matching entry in the currently stored schedule. Tap a day to see which mysteries you prayed. The color identifies the group and the shade identifies the decade. Stripes mark prayers with an intention. After updating, the colors appear at the next successful history sync.",
        "The rosary supports one Bluetooth connection. A read may briefly delay the app. For longer sessions set the interval to 0.",
        "Prayer light, 8 pm reminder and low battery alert below 20%",
    ],
    "es": [
        "Tarjetas y automatizaciones",
        "Elige Resumen, Semana, Intenciones o Compacta. La intención actual se muestra separada de la última oración marcada. La fecha y hora proceden del historial. Solo se sugiere un título si hay una única coincidencia en el calendario almacenado. Toca un día para ver los misterios rezados. El color indica el grupo y el tono la decena. Las rayas señalan las oraciones con intención. Tras actualizar, los colores aparecerán cuando se sincronice el historial.",
        "Solo hay una conexión Bluetooth. Una lectura puede retrasar la app. Para sesiones largas elige 0 minutos.",
        "Luz al rezar, recordatorio a las 20:00 y aviso de batería por debajo del 20 %",
    ],
    "fr": [
        "Cartes et automatisations",
        "Choisis Aperçu, Semaine, Intentions ou Compacte. La carte distingue l’intention actuelle de la dernière prière marquée. L’historique fournit la date et l’heure. Un titre est proposé uniquement en cas de correspondance unique dans le calendrier enregistré. Touchez un jour pour voir les mystères priés. La couleur indique le groupe et la nuance la dizaine. Les hachures signalent une intention. Après la mise à jour, les couleurs apparaîtront à la prochaine synchronisation de l’historique.",
        "Une seule connexion Bluetooth est possible. La lecture peut brièvement retarder l’application. Pour une longue session, choisis 0 minute.",
        "Lumière pendant la prière, rappel à 20 h et alerte sous 20 % de batterie",
    ],
    "pl": [
        "Karty i automatyzacje",
        "Wybierz Przegląd, Tydzień, Intencje lub Kompaktowy. Karta oddziela bieżącą intencję od ostatniej oznaczonej modlitwy. Data i godzina pochodzą z historii. Tytuł jest sugerowany tylko przy jednym dopasowaniu w zapisanym planie. Dotknij dnia, aby zobaczyć odmówione tajemnice. Kolor oznacza część różańca, a odcień dziesiątkę. Kreskowanie oznacza modlitwę w intencji. Po aktualizacji kolory pojawią się po kolejnym udanym odczycie historii.",
        "Możliwe jest jedno połączenie Bluetooth. Odczyt może na chwilę opóźnić połączenie aplikacji. Przy dłuższych sesjach ustaw 0 minut.",
        "Światło podczas modlitwy, przypomnienie o 20:00 i alert baterii poniżej 20%",
    ],
    "pt": [
        "Cartões e automações",
        "Escolhe Resumo, Semana, Intenções ou Compacta. A intenção atual é distinta da última oração marcada. A data e a hora vêm do histórico. Só é sugerido um título quando o calendário guardado tem uma única correspondência. Toca num dia para veres os mistérios rezados. A cor indica o grupo e o tom a dezena. As riscas assinalam as orações com intenção. Após a atualização, as cores surgem na próxima sincronização do histórico.",
        "Só há uma ligação Bluetooth. Uma leitura pode atrasar brevemente a aplicação. Para sessões longas escolhe 0 minutos.",
        "Luz durante a oração, lembrete às 20:00 e aviso de bateria abaixo de 20%",
    ],
}


def render(lang):
    c = [escape(text) for text in COPY[lang]]
    more = [escape(text) for text in DETAILS[lang]]
    options = "".join(
        f'<option value="{k}"{" selected" if lang == k else ""} title="{v}">{k.upper()}</option>'
        for k, v in LANGS.items()
    )
    steps = "".join(f"<li>{step}</li>" for step in c[3:6])
    examples = []
    for i, slug in enumerate(["light", "reminder", "battery"]):
        path = f"blueprints/smartrosary-{slug}.yaml"
        url = f"{REPO}/blob/main/{path}"
        assert url in Path(path).read_text()
        link = (
            "https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url="
            + quote(url, safe="")
        )
        examples.append(
            f'<article id="{slug}"><a class="example" href="assets/{lang}-light-{slug}.webp"><img src="assets/{lang}-light-{slug}.webp" loading="lazy" alt="Home Assistant · {c[7 + 2 * i]}"></a><b>0{i + 1}</b><h3>{c[7 + 2 * i]}</h3><p>{c[8 + 2 * i]}</p><a class="button" href="{link}">{c[13]} ↓</a> <a class="yaml" href="{url}">YAML ↗</a></article>'
        )
    version = json.loads(
        Path("custom_components/smartrosary/manifest.json").read_text()
    )["version"]
    return f"""<!doctype html>
<html lang="{lang}" data-site="home-assistant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Smart Rosary · Home Assistant</title><link rel="icon" href="assets/rosary.svg">
<meta name="description" content="{c[1]}"><link rel="stylesheet" href="assets/base.css"><link rel="stylesheet" href="style.css"><script src="smartrosary-card.js" defer></script><script src="page.js" defer></script></head>
<body><header class="sr-mast"><a class="sr-home" aria-label="Smart Rosary" href="../smartrosary/{lang}.html"><img width="40" height="40" src="assets/favicon.svg" alt=""><span class="sr-wordmark">Smart Rosary<span>Smart Home</span></span></a><div class="lang"><button id="sr-mode" aria-label="{c[18]}">◐</button><select class="sr-language" aria-label="Language">{options}</select></div></header>
<main><div class="sky"><section><div><strong><img width="30" height="30" alt="" src="assets/logo.svg"> Home Assistant · v{version}</strong>
<h1>{c[0]}</h1><p>{c[1]}</p><a class="button" href="#setup">{c[2]} ↓</a> <a href="#examples">{c[6]} ↓</a></div>
<a id="preview" href="assets/{lang}-light.webp"><img src="assets/{lang}-light.webp" width="1887" height="1050" alt="{c[16]}"></a></section></div>
<section id="setup"><h2>{c[2]}</h2><ol>{steps}</ol><a class="button" href="https://my.home-assistant.io/redirect/hacs_repository/?owner=drlechk&amp;repository=smartrosary-ha&amp;category=integration">Marketplace · HACS ↗</a> <a href="{REPO}#{LANGS[lang].lower()}">{c[17]} ↗</a></section>
<section id="views"><div><h2>{more[0]}</h2><p>{more[1]}</p><p>{more[2]}</p></div><div class="demo"><label>Demo · <select id="view"></select></label><smartrosary-card></smartrosary-card></div></section>
<section id="examples"><h2>{c[6]}</h2><div class="cards">{"".join(examples)}</div></section>
<section><h2>{c[14]}</h2><p>{c[15]}</p></section></main>
<footer><span>Smart Rosary · Home Assistant</span><a href="{REPO}">GitHub ↗</a></footer></body></html>"""


if __name__ == "__main__":
    output = Path("_site")
    copytree("site/assets", output / "assets", dirs_exist_ok=True)
    card = Path("custom_components/smartrosary/www/smartrosary-card.js").read_text()
    (output / "smartrosary-card.js").write_text(
        card.replace("/smartrosary/rosary.svg", "assets/rosary.svg")
    )
    for name in ("style.css", "page.js"):
        (output / name).write_text(Path("site", name).read_text())
    for lang in LANGS:
        (output / f"{lang}.html").write_text(render(lang))
    (output / "index.html").write_text(render("en"))
