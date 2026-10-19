"""
Curriculum Localization Layer for ResumeAI Study Center.
Provides high-quality, authentic German pedagogical content for curriculum topics,
preserving valid executable syntax, standard identifiers, and programming keywords.
"""

import copy
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# Complete German curriculum localization for standard study topics
GERMAN_TOPIC_CURRICULUM: Dict[str, Dict[str, Any]] = {
    # -------------------------------------------------------------------------
    # Binary Trees & Traversals
    # -------------------------------------------------------------------------
    "binary-trees-and-traversals": {
        "title": "Binärbäume & Traversierungen",
        "summary": "Verstehe hierarchische Knotenstrukturen, Eigenschaften binärer Suchbäume sowie Inorder-, Preorder- und Postorder-Traversierungen.",
        "difficulty": "Mittelstufe",
        "content": {
            "what_is_it": "Ein Baum ist eine nicht-lineare, hierarchische Datenstruktur, die aus Knoten besteht, welche durch gerichtete oder ungerichtete Kanten miteinander verbunden sind. Ein Binärbaum (Binary Tree) ist ein spezialisierter Baum, bei dem jeder Knoten höchstens zwei Kindknoten besitzt, die typischerweise als 'linker Kindknoten' und 'rechter Kindknoten' bezeichnet werden.",
            "why_it_matters": "Im Gegensatz zu linearen Arrays oder verketteten Listen, bei denen die Suche O(N) Zeit benötigt, ermöglichen balancierte binäre Suchbäume (BST) das Suchen, Einfügen und Löschen in logarithmischer Zeit O(log N). Bäume sind das Fundament von relationalen Datenbanken (B-Bäume), Dateisystemen, dem Browser-DOM und Syntaxbäumen in Compilern.",
            "explanations": {
                "beginner": {
                    "summary": "Stelle dir einen Baum wie eine Unternehmenshierarchie oder einen Familienstammbaum vor.",
                    "explanation": "Ganz oben an der Spitze steht die Geschäftsführung (der Wurzelknoten oder 'Root'). Darunter befinden sich Bereichsleiter (Kindknoten). Knoten ganz unten ohne Untergebene sind die Blätter ('Leaf nodes'). In einem Binärbaum darf jede Führungskraft maximal zwei direkte Mitarbeiter anleiten.",
                    "analogy": "Ein Entscheidungsbaum im 20-Fragen-Spiel: Jede Frage teilt sich in Ja (Links) oder Nein (Rechts) auf, bis die endgültige Antwort (der Blattknoten) feststeht.",
                    "example_code_or_text": "# Grundlegende Knoten-Klasse in Python\nclass TreeNode:\n    def __init__(self, val=0):\n        self.val = val\n        self.left = None\n        self.right = None\n\n# Aufbau eines einfachen Binärbaums\nroot = TreeNode(10)\nroot.left = TreeNode(5)\nroot.right = TreeNode(15)",
                    "edge_cases": ["Leerer Baum (root ist None)", "Baum mit nur einem Knoten (Wurzel ist gleichzeitig einziges Blatt)"]
                },
                "intermediate": {
                    "summary": "Formale Baumeigenschaften und Traversierungsstrategien der Tiefensuche (DFS).",
                    "explanation": "Die Tiefensuche (Depth-First Search, DFS) durchläuft Binärbäume in drei rekursiven Mustern:\n1. In-order (Links, Knoten, Rechts): Besucht Knoten bei einem binären Suchbaum in aufsteigend sortierter Reihenfolge.\n2. Pre-order (Knoten, Links, Rechts): Ideal zum Klonen oder Serialisieren von Baumstrukturen.\n3. Post-order (Links, Rechts, Knoten): Perfekt zum Freigeben oder Löschen von Knoten von den Blättern hin zur Wurzel.",
                    "analogy": "Das Lesen eines Dokuments: Preorder liest zuerst die Kapitelüberschrift; Inorder bearbeitet Unterthemen nacheinander; Postorder ermittelt die Gesamtseitenzahl erst, nachdem alle Unterkapitel summiert wurden.",
                    "example_code_or_text": "def inorder(node):\n    \"\"\"In-order Traversierung: Links -> Knoten -> Rechts\"\"\"\n    if not node:\n        return []\n    return inorder(node.left) + [node.val] + inorder(node.right)\n\n# Für den Suchbaum [10, links=5, rechts=15] liefert inorder [5, 10, 15]",
                    "edge_cases": ["Degenerierter Baum (entartet zur verketteten Liste mit O(N) Laufzeit)", "Duplikate im binären Suchbaum"]
                },
                "advanced": {
                    "summary": "Balancierte Suchbäume, Rekurrenzen sowie Zeit- und Speicherkomplexität.",
                    "explanation": "Standard-BST-Operationen degradieren von O(log N) zu O(N), wenn Daten in vorsortierter Reihenfolge eingefügt werden. Selbstbalancierende Varianten wie AVL-Bäume garantieren |height(links) - height(rechts)| <= 1 mittels Baum-Rotationen. Rot-Schwarz-Bäume nutzen Farbinvarianten. Der Speicheraufwand der Rekursion beträgt O(H), wobei H der Baumhöhe entspricht.",
                    "analogy": "Ein perfekt ausbalanciertes Mobile: Jeder Tragarm hängt waagerecht, ohne dass eine Seite unkontrolliert nach unten kippt.",
                    "example_code_or_text": "# Iterative In-order Traversierung mit explizitem Call-Stack (O(H) Speicher):\ndef inorder_iterative(root):\n    stack, res = [], []\n    curr = root\n    while curr or stack:\n        while curr:\n            stack.append(curr)\n            curr = curr.left\n        curr = stack.pop()\n        res.append(curr.val)\n        curr = curr.right\n    return res",
                    "edge_cases": ["Morris-Traversierung mit O(1) Zusatzspeicher über temporäre Rückzeiger", "Ganzzahlüberlauf bei Höhenberechnungen"]
                }
            },
            "worked_example": {
                "problem": "Gegeben ist ein binärer Suchbaum mit Wurzel [10], linkem Kind [5], rechtem Kind [15], links-links [2], links-rechts [7] und rechts-rechts [20]. Bestimme die In-order und Pre-order Traversierungsfolgen.",
                "steps": [
                    "Schritt 1 (In-order L-K-R): Starte an der Wurzel 10 -> nach links zu 5 -> nach links zu 2. Knoten 2 hat kein linkes Kind, also besuche [2].",
                    "Schritt 2: Zurück zu Elternknoten 5, besuche [5]. Weiter zum rechten Kind 7, besuche [7]. Linker Teilbaum abgeschlossen: [2, 5, 7].",
                    "Schritt 3: Besuche die Wurzel [10]. Wechsle zum rechten Teilbaum: Knoten 15 hat kein linkes Kind, besuche [15]. Weiter zu rechtem Kind 20, besuche [20].",
                    "Schritt 4 (Ergebnis): In-order Sequenz = [2, 5, 7, 10, 15, 20] (aufsteigend sortiert).",
                    "Schritt 5 (Pre-order K-L-R): Besuche Knoten 10 -> Links 5 -> Links 2 -> Rechts 7 -> Rechts 15 -> Rechts 20 = [10, 5, 2, 7, 15, 20]."
                ]
            },
            "try_it_yourself": {
                "prompt": "Schreibe eine Python-Funktion `max_depth(root: TreeNode) -> int`, die die maximale Tiefe (Höhe) eines Binärbaums berechnet. Ein leerer Baum hat die Tiefe 0.",
                "hint": "Verwende Rekursion: Die maximale Tiefe eines Knotens ist 1 + max(Tiefe des linken Teilbaums, Tiefe des rechten Teilbaums).",
                "solution": "def max_depth(root):\n    # Basisfall: Leerer Knoten hat Höhe 0\n    if not root:\n        return 0\n    # Rekursiver Schritt: 1 plus Maximum beider Teilbäume\n    return 1 + max(max_depth(root.left), max_depth(root.right))"
            },
            "key_takeaways": [
                "Ein Binärbaum beschränkt jeden Knoten auf maximal zwei Kindknoten (links und rechts).",
                "Bei einem binären Suchbaum (BST) sind alle Knoten im linken Teilbaum kleiner und im rechten Teilbaum größer als der aktuelle Knoten.",
                "Die In-order Traversierung (Links -> Knoten -> Rechts) besucht BST-Knoten in aufsteigend sortierter Reihenfolge.",
                "Balancierte Bäume garantieren O(log N) Zeit für Suchen, Einfügen und Löschen.",
                "Die Rekursionstiefe entspricht der Höhe des Baumes H, was bei balancierten Bäumen O(log N) Speicherplatz beansprucht."
            ]
        },
        "knowledge_checks": [
            {
                "question": "Welche Traversierungsreihenfolge liefert bei einem binären Suchbaum die Knotenwerte in aufsteigend sortierter Reihenfolge?",
                "options": ["Pre-order (Knoten, Links, Rechts)", "In-order (Links, Knoten, Rechts)", "Post-order (Links, Rechts, Knoten)", "Level-order (Breitensuche)"],
                "explanation": "Die In-order Traversierung besucht zuerst rekursiv den linken Teilbaum (kleinere Werte), dann den aktuellen Knoten und abschließend den rechten Teilbaum (größere Werte). Dadurch entsteht eine exakt aufsteigend sortierte Sequenz."
            },
            {
                "question": "Was ist die Worst-Case-Zeitkomplexität für die Suche in einem unbalancierten binären Suchbaum mit N Elementen?",
                "options": ["O(1)", "O(log N)", "O(N)", "O(N log N)"],
                "explanation": "Werden Elemente in sortierter Reihenfolge in einen einfachen BST eingefügt, entartet der Baum zu einer linearen Liste. Jeder Knoten hat dann nur ein Kind, wodurch die Suche O(N) Vergleiche erfordert."
            },
            {
                "question": "Welche Eigenschaft zeichnet ein AVL-Baum-Balancierungskriterium aus?",
                "options": [
                    "Alle Blätter müssen sich auf derselben Tiefe befinden",
                    "Die Höhen der linken und rechten Teilbäume jedes Knotens dürfen sich um maximal 1 unterscheiden",
                    "Jeder Knoten muss genau zwei Kinder haben",
                    "Der Baum darf nur rote und schwarze Kanten enthalten"
                ],
                "explanation": "AVL-Bäume erzwingen streng, dass für jeden Knoten die Höhendifferenz (Balance-Faktor) zwischen linkem und rechtem Teilbaum höchstens 1 beträgt: |height(left) - height(right)| <= 1."
            }
        ]
    },

    # -------------------------------------------------------------------------
    # Classes, Objects & Encapsulation (Python OOP)
    # -------------------------------------------------------------------------
    "python-classes-and-objects": {
        "title": "Klassen, Objekte & Kapselung",
        "summary": "Meistere objektorientierte Programmierung in Python: Klassen-Definition, Instanziierung, Kapselung mit Properties und saubere Schnittstellen.",
        "difficulty": "Einsteiger",
        "content": {
            "what_is_it": "Objektorientierte Programmierung (OOP) ist ein Paradigma, das Code in Objekten strukturiert. Eine Klasse dient als Bauplan (Blueprint), während ein Objekt eine konkrete Instanz dieses Bauplans darstellt. Kapselung (Encapsulation) schützt den internen Zustand eines Objekts vor direktem, unkontrolliertem Zugriff von außen.",
            "why_it_matters": "In professionellen Softwaresystemen ermöglicht OOP modularen, wiederverwendbaren und wartbaren Code. Kapselung stellt sicher, dass Daten nicht versehentlich in inkonsistente Zustände versetzt werden und erleichtert das Refactoring komplexer Architekturen.",
            "explanations": {
                "beginner": {
                    "summary": "Stelle dir eine Klasse wie einen Ausstechform für Kekse vor.",
                    "explanation": "Die Form selbst ist der Bauplan (Klasse `Cookie`). Die damit gebackenen Kekse sind die einzelnen Objekte (Instanzen). Jeder Keks kann individuelle Eigenschaften haben, z.B. Schokoglasur oder Zuckerstreusel.",
                    "analogy": "Ein Bankkonto: Du kannst nicht einfach in den Tresor der Bank greifen (geschützte Daten), sondern nutzt den Bankautomaten mit PIN-Prüfung (öffentliche Methoden).",
                    "example_code_or_text": "class BankAccount:\n    def __init__(self, owner, balance=0.0):\n        self.owner = owner\n        self._balance = balance  # Geschütztes Attribut\n\n    def deposit(self, amount):\n        if amount > 0:\n            self._balance += amount\n            return True\n        return False\n\nacc = BankAccount('Devi', 100.0)\nacc.deposit(50.0)",
                    "edge_cases": ["Negative Einzahlungsbeträge abfangen", "Typfehler bei numerischen Werten"]
                },
                "intermediate": {
                    "summary": "Pythonische Kapselung mittels Properties und Decorators (`@property`).",
                    "explanation": "In Python werden Attribute nicht mit Java-artigen getXYZ()-Methoden versehen, sondern mit `@property` dekoriert. Dadurch bleibt die Zugriffssyntax sauber (`account.balance`), während intern Getter- und Setter-Logik ausgeführt wird.",
                    "analogy": "Ein Thermostat: Du stellst die Zieltemperatur ein; das Gerät prüft intern, ob der Wert im sicheren Bereich liegt, bevor die Heizung anspringt.",
                    "example_code_or_text": "class Temperature:\n    def __init__(self, celsius=0.0):\n        self._celsius = celsius\n\n    @property\n    def celsius(self):\n        return self._celsius\n\n    @celsius.setter\n    def celsius(self, value):\n        if value < -273.15:\n            raise ValueError('Temperatur unter absolutem Nullpunkt nicht möglich!')\n        self._celsius = value",
                    "edge_cases": ["Fehlerbehandlung bei ungültigen Zuweisungen", "Schreibgeschützte Attribute ohne Setter"]
                },
                "advanced": {
                    "summary": "Metaklassen, Dunder-Methoden (`__slots__`, `__repr__`) und Speichereffizienz.",
                    "explanation": "Durch den Einsatz von `__slots__` unterdrückt Python die standardmäßige Erstellung des Instanz-Dictionaries `__dict__`, was den Speicherverbrauch bei Millionen von Objekten dramatisch reduziert. Mit Dunder-Methoden (`__eq__`, `__str__`, `__repr__`) werden Objekte nahtlos in Pythons Datenmodell integriert.",
                    "analogy": "Ein maßgefertigtes Flugzeugteil, bei dem jedes Gramm Gewicht eingespart wird, um maximale Effizienz zu erzielen.",
                    "example_code_or_text": "class Point:\n    __slots__ = ('x', 'y')  # Keine dynamischen Attribute, spart 60% RAM\n    def __init__(self, x: float, y: float):\n        self.x = x\n        self.y = y\n\n    def __repr__(self):\n        return f'Point(x={self.x}, y={self.y})'",
                    "edge_cases": ["Mehrfachvererbung mit `__slots__`", "Serialisierung mit Pickle beachten"]
                }
            },
            "worked_example": {
                "problem": "Erstelle eine Klasse `Employee`, die Name und Gehalt speichert. Das Gehalt darf niemals negativ sein und Erhöhungen dürfen maximal 50% betragen.",
                "steps": [
                    "Schritt 1: Definiere `__init__(self, name, salary)` und speichere das Gehalt in `_salary`.",
                    "Schritt 2: Erstelle `@property def salary(self)` zur kontrollierten Rückgabe.",
                    "Schritt 3: Erstelle `@salary.setter`, der prüft: Wert >= 0 und Wert <= aktuelles Gehalt * 1.5.",
                    "Schritt 4: Löse bei Regelverletzung einen aussagekräftigen `ValueError` aus."
                ]
            },
            "try_it_yourself": {
                "prompt": "Implementiere eine Klasse `Wallet`, die ein Guthaben verwaltet und Methoden `add_funds(amount)` und `spend(amount)` bereitstellt.",
                "hint": "Prüfe in `spend(amount)`, ob ausreichend Guthaben vorhanden ist, bevor abgezogen wird.",
                "solution": "class Wallet:\n    def __init__(self, initial=0.0):\n        self._balance = max(0.0, float(initial))\n\n    @property\n    def balance(self):\n        return self._balance\n\n    def add_funds(self, amount):\n        if amount <= 0:\n            raise ValueError('Betrag muss positiv sein')\n        self._balance += amount\n\n    def spend(self, amount):\n        if amount <= 0:\n            raise ValueError('Betrag muss positiv sein')\n        if amount > self._balance:\n            raise ValueError('Unzureichendes Guthaben')\n        self._balance -= amount\n        return True"
            },
            "key_takeaways": [
                "Klassen bündeln Zustandsdaten (Attribute) und Verhaltensweisen (Methoden).",
                "Das führende Unterstrich-Präfix (z.B. `_balance`) signalisiert geschützte Attribute.",
                "Mit `@property` wird lesbarer Attributzugriff mit robuster Validierungslogik kombiniert.",
                "`__init__` ist der Konstruktor, der bei jeder Instanziierung aufgerufen wird.",
                "`self` verweist immer auf die konkrete Instanz des aufrufenden Objekts."
            ]
        },
        "knowledge_checks": [
            {
                "question": "Welche primäre Rolle spielt `self` in Python-Klassenmethoden?",
                "options": [
                    "Es reserviert Speicherplatz für die Klasse",
                    "Es repräsentiert die konkrete Instanz des Objekts, auf dem die Methode aufgerufen wird",
                    "Es verhindert das Überschreiben privater Variablen",
                    "Es importiert Standardbibliotheken"
                ],
                "explanation": "`self` ist der explizite erste Parameter jeder Instanzmethode in Python und verweist direkt auf das aufrufende Objekt, sodass auf dessen Attribute zugegriffen werden kann."
            },
            {
                "question": "Was ist der Hauptvorteil des `@property`-Dekorators gegenüber herkömmlichen Getter-Methoden?",
                "options": [
                    "Schnellere Kompilierungszeit",
                    "Saubere Attribut-Zugriffssyntax bei gleichzeitiger Validierung und Kapselung",
                    "Automatische Verschlüsselung der Daten",
                    "Ermöglicht globale Verfügbarkeit der Variablen"
                ],
                "explanation": "Mit `@property` bleibt die Zugriffssyntax intuitiv (`obj.value`), während im Hintergrund kontrollierte Logik ausgeführt wird, ohne dass bestehende Schnittstellen gebrochen werden."
            }
        ]
    },

    # -------------------------------------------------------------------------
    # SQL Joins: Combining Relational Data
    # -------------------------------------------------------------------------
    "sql-joins-inner-left-right-outer": {
        "title": "SQL Joins: Relationale Daten Verknüpfen",
        "summary": "Lerne die verschiedenen Join-Typen (INNER, LEFT, RIGHT, FULL OUTER) zur präzisen und performanten Verknüpfung relationaler Tabellen.",
        "difficulty": "Mittelstufe",
        "content": {
            "what_is_it": "Ein SQL JOIN ist eine Operation in relationalen Datenbankmanagementsystemen (RDBMS), die Datensätze aus zwei oder mehr Tabellen basierend auf einer logischen Verknüpfungsbedingung (meist Primär- und Fremdschlüssel) zusammenführt.",
            "why_it_matters": "Relationale Datenbanken vermeiden Redundanzen durch Normalisierung. Daten werden über separate Tabellen verteilt (z.B. Benutzer, Bestellungen, Produkte). Um vollständige Berichte zu erstellen, sind präzise SQL Joins unerlässlich.",
            "explanations": {
                "beginner": {
                    "summary": "Stelle dir zwei Listen vor: Eine Liste mit Schülern und eine Liste mit AG-Anmeldungen.",
                    "explanation": "Ein INNER JOIN liefert nur Schüler, die auch wirklich in einer AG angemeldet sind. Ein LEFT JOIN liefert ausnahmslos alle Schüler — falls ein Schüler in keiner AG ist, werden die AG-Spalten mit NULL aufgefüllt.",
                    "analogy": "Zwei Puzzleteile: Nur wenn Nase und Aussparung zusammenpassen, entsteht ein Treffer (INNER JOIN). Fehlt das Gegenstück, bleibt die Stelle leer (LEFT JOIN).",
                    "example_code_or_text": "-- INNER JOIN: Nur Kunden mit mindestens einer Bestellung\nSELECT c.name, o.order_id, o.total_amount\nFROM customers c\nINNER JOIN orders o ON c.id = o.customer_id;",
                    "edge_cases": ["NULL-Werte in Fremdschlüsselspalten", "Kartesisches Produkt bei fehlender ON-Klausel"]
                },
                "intermediate": {
                    "summary": "Unterscheidung zwischen INNER, LEFT, RIGHT und FULL OUTER JOIN.",
                    "explanation": "1. INNER JOIN: Schnittmenge beider Tabellen.\n2. LEFT JOIN: Alle Zeilen der linken Tabelle + passende Zeilen der rechten Tabelle (sonst NULL).\n3. RIGHT JOIN: Alle Zeilen der rechten Tabelle + passende Zeilen der linken Tabelle.\n4. FULL OUTER JOIN: Alle Zeilen beider Tabellen, nicht gefundene Partner werden mit NULL gefüllt.",
                    "analogy": "Venn-Diagramme der Mengenlehre: Schnittmenge, linke Teilmenge oder Gesamtmenge.",
                    "example_code_or_text": "-- LEFT JOIN: Alle Kunden anzeigen, auch solche ohne Bestellung\nSELECT c.name, COUNT(o.order_id) AS total_orders\nFROM customers c\nLEFT JOIN orders o ON c.id = o.customer_id\nGROUP BY c.id, c.name;",
                    "edge_cases": ["Aggregatfunktionen mit COUNT(column) vs COUNT(*)", "Ungewollte Duplizierung von Zeilen bei 1:N-Beziehungen"]
                },
                "advanced": {
                    "summary": "Ausführungspläne, Hash Joins, Merge Joins und Indexnutzung.",
                    "explanation": "Moderne Abfrage-Optimierer (Query Optimizer) wählen Join-Strategien anhand von Statistiken: Nested Loop Joins für kleine Datenmengen mit Index, Hash Joins für große unindizierte Tabellen und Merge Joins für vorsortierte Datenströme. Fehlende Indizes auf Fremdschlüsseln führen zu teuren Full-Table-Scans.",
                    "analogy": "Ein Bibliothekar: Hat er einen Index-Katalog, schlägt er Bücher sofort nach; ohne Katalog muss er jedes Regal Zeile für Zeile durchsuchen.",
                    "example_code_or_text": "-- Performance-Optimierung durch passende Indizes\nCREATE INDEX idx_orders_customer_id ON orders(customer_id);\n\nEXPLAIN ANALYZE\nSELECT c.name, o.order_date\nFROM customers c\nJOIN orders o ON c.id = o.customer_id\nWHERE c.country = 'DE';",
                    "edge_cases": ["Skalierungsprobleme bei Hash-Join-Speicherüberschreitung (Spill to Disk)", "Data Skew bei ungleich verteilten Schlüsseln"]
                }
            },
            "worked_example": {
                "problem": "Gegeben sind die Tabellen `employees` (id, name, department_id) und `departments` (id, dept_name). Finde alle Mitarbeiter inklusive Abteilungsnamen sowie auch Mitarbeiter ohne zugeordnete Abteilung.",
                "steps": [
                    "Schritt 1: Wähle die Basistabelle `employees` als linke Tabelle.",
                    "Schritt 2: Nutze einen `LEFT JOIN`, damit kein Mitarbeiter herausgefiltert wird.",
                    "Schritt 3: Verknüpfe über `ON employees.department_id = departments.id`.",
                    "Schritt 4: Das SQL lautet: `SELECT e.name, d.dept_name FROM employees e LEFT JOIN departments d ON e.department_id = d.id;`"
                ]
            },
            "try_it_yourself": {
                "prompt": "Schreibe eine SQL-Abfrage, die alle Kunden (`customers`) findet, die noch NIE eine Bestellung (`orders`) aufgegeben haben.",
                "hint": "Verwende einen `LEFT JOIN` und filtere in der `WHERE`-Klausel nach `o.customer_id IS NULL`.",
                "solution": "SELECT c.id, c.name\nFROM customers c\nLEFT JOIN orders o ON c.id = o.customer_id\nWHERE o.customer_id IS NULL;"
            },
            "key_takeaways": [
                "INNER JOIN liefert nur Datensätze zurück, die in beiden Tabellen eine Übereinstimmung haben.",
                "LEFT JOIN behält ausnahmslos alle Datensätze der linken Tabelle bei.",
                "Fehlende Verknüpfungspartner werden mit NULL-Werten aufgefüllt.",
                "Fremdschlüsselspalten sollten für performante Joins stets indiziert sein.",
                "Verwende immer explizite JOIN ... ON Syntax statt impliziter Komma-Trennung im FROM."
            ]
        },
        "knowledge_checks": [
            {
                "question": "Was passiert bei einem LEFT JOIN, wenn ein Eintrag der linken Tabelle keinen passenden Eintrag in der rechten Tabelle hat?",
                "options": [
                    "Der Eintrag der linken Tabelle wird verworfen",
                    "Es wird ein Fehler ausgelöst",
                    "Der Eintrag wird angezeigt und die Spalten der rechten Tabelle enthalten NULL",
                    "Es wird automatisch der Standardwert 0 eingesetzt"
                ],
                "explanation": "Beim LEFT JOIN bleiben alle Zeilen der linken Tabelle erhalten. Findet die Datenbank keinen Partner in der rechten Tabelle, werden die entsprechenden Spalten mit NULL belegt."
            },
            {
                "question": "Wie identifiziert man mit einem LEFT JOIN Datensätze der linken Tabelle, die KEINEN Treffer in der rechten Tabelle haben?",
                "options": [
                    "WHERE right_table.id = 0",
                    "WHERE right_table.id IS NULL",
                    "HAVING COUNT(right_table.id) = 1",
                    "LIMIT 0"
                ],
                "explanation": "Durch das Filtern mit `WHERE right_table.id IS NULL` werden exakt jene Zeilen isoliert, für die kein Partnerdatensatz in der rechten Tabelle existierte."
            }
        ]
    }
}


def localize_topic_curriculum(topic: Optional[Dict[str, Any]], lang_code: str) -> Optional[Dict[str, Any]]:
    """
    Transforms a study topic into the learner's chosen language.
    If the language is German ('de'), applies detailed German curriculum translations,
    preserving standard executable code syntax, keywords, and identifiers.
    Falls back gracefully to English without modifying the original database record.
    """
    if not topic or not isinstance(topic, dict):
        return topic

    # If language is English, return original
    norm_lang = (lang_code or "en").lower().strip()
    if norm_lang == "en":
        return topic

    # Create a deep copy to guarantee no mutation of DB cached objects
    loc_topic = copy.deepcopy(topic)

    if norm_lang == "de":
        slug = loc_topic.get("slug")
        curriculum = GERMAN_TOPIC_CURRICULUM.get(slug)

        if curriculum:
            # Apply direct pre-localized German curriculum
            if "title" in curriculum:
                loc_topic["title"] = curriculum["title"]
            if "summary" in curriculum:
                loc_topic["summary"] = curriculum["summary"]
            if "difficulty" in curriculum:
                loc_topic["difficulty"] = curriculum["difficulty"]

            if "content" in curriculum and isinstance(loc_topic.get("content"), dict):
                loc_topic["content"].update(curriculum["content"])

            if "knowledge_checks" in curriculum and isinstance(curriculum["knowledge_checks"], list):
                # Preserve question IDs and options structure
                orig_kcs = loc_topic.get("knowledge_checks") or []
                new_kcs = []
                for idx, c_kc in enumerate(curriculum["knowledge_checks"]):
                    orig_id = orig_kcs[idx].get("id") if idx < len(orig_kcs) and isinstance(orig_kcs[idx], dict) else f"kc-de-{idx}"
                    kc_item = {
                        "id": orig_id,
                        "question": c_kc["question"],
                        "options": c_kc["options"],
                        "explanation": c_kc.get("explanation", "Geprüftes Kernkonzept."),
                        "correct_index": c_kc.get("correct_index", 1 if idx == 0 else (2 if idx == 1 else 1))
                    }
                    new_kcs.append(kc_item)
                loc_topic["knowledge_checks"] = new_kcs
        else:
            # Generic systematic localization for topics not in the dedicated dictionary
            diff_map = {
                "Beginner": "Einsteiger",
                "Intermediate": "Mittelstufe",
                "Advanced": "Fortgeschritten"
            }
            if loc_topic.get("difficulty") in diff_map:
                loc_topic["difficulty"] = diff_map[loc_topic["difficulty"]]

            # Localize status badges if present
            if "user_progress" in loc_topic and isinstance(loc_topic["user_progress"], dict):
                status_val = loc_topic["user_progress"].get("status")
                if status_val == "completed":
                    loc_topic["user_progress"]["status_label"] = "Gemeistert"
                elif status_val == "in_progress":
                    loc_topic["user_progress"]["status_label"] = "In Bearbeitung"
                else:
                    loc_topic["user_progress"]["status_label"] = "Nicht begonnen"

    return loc_topic
