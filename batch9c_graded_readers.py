#!/usr/bin/env python3
r"""
VerbaVia Batch 9C: i+1 Graded Micro-Readers with Live % Known Coverage & 1-Tap Flashcard Queueing
- Creates js/graded-readers.js:
    * 18 graded passages (FR/DE/ES x A1-C2) with parallel translations, TTS (1.0x & 0.75x),
      and 2 comprehension questions per passage (+25 XP, synced in VV.state.readerProgress).
    * Live % Known coverage & i+1 Sweet Spot badge powered by user's masteredSet.
    * Tap/click any word -> Word Inspector with audio, deck match, '+ Queue in Flashcards'
      (VV.state.readerQueue), and 'Study Card Now ->'.
- Patches js/app-core.js (readerQueue priority sorting, FROM READER badge, Home & Flashcards buttons),
  css/app.css, index.html (#modal-readers + script tag), and sw.js (20261228b9c).
"""
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\VerbaVia")
READERS_JS = ROOT / "js" / "graded-readers.js"
CORE_PATH = ROOT / "js" / "app-core.js"
CSS_PATH = ROOT / "css" / "app.css"
INDEX_PATH = ROOT / "index.html"
SW_PATH = ROOT / "sw.js"
CACHE_TAG = "20261228b9c"


GRADED_READERS_CODE = r'''/* VerbaVia Batch 9C: i+1 Graded Micro-Readers (FR / DE / ES · A1-C2) */
(function () {
  const VV = (window.VV = window.VV || {});
  if (VV.readersApp && VV.readersApp._v9c) return;

  const PASSAGES = {
    fr: [
      {
        id: 'fr-r-a1', level: 'A1', topic: 'Café & Routine',
        title: 'Un matin calme à Lyon',
        paragraphs: [
          {
            tx: "Il est huit heures du matin à Lyon. Camille entre dans un petit café près de la gare. Elle dit bonjour au serveur avec un grand sourire.",
            en: "It is eight o'clock in the morning in Lyon. Camille enters a small café near the station. She says hello to the waiter with a big smile."
          },
          {
            tx: "Elle commande un café noir et un croissant chaud. Le serveur apporte son petit déjeuner très vite. Sur la table, Camille ouvre son livre de français et lit deux pages.",
            en: "She orders a black coffee and a warm croissant. The waiter brings her breakfast very quickly. On the table, Camille opens her French book and reads two pages."
          },
          {
            tx: "Dehors, le soleil brille sur la rue. Elle paie quatre euros, dit merci et marche lentement vers son travail. La journée commence vraiment bien.",
            en: "Outside, the sun shines on the street. She pays four euros, says thank you, and walks slowly toward her job. The day starts really well."
          }
        ],
        quiz: [
          { q: "Que commande Camille au café ?", opts: ["Un café noir et un croissant chaud", "Un thé vert et une pomme", "Un jus d'orange et du pain"], ans: 0 },
          { q: "Où va Camille après le petit déjeuner ?", opts: ["À la maison", "Vers son travail", "À la bibliothèque"], ans: 1 }
        ]
      },
      {
        id: 'fr-r-a2', level: 'A2', topic: 'Travel & Plans',
        title: 'Le train pour Bordeaux',
        paragraphs: [
          {
            tx: "Samedi dernier, Lucas a décidé de rendre visite à sa sœur à Bordeaux. Il a acheté son billet en ligne vendredi soir pour éviter la file d'attente à la gare.",
            en: "Last Saturday, Lucas decided to visit his sister in Bordeaux. He bought his ticket online Friday evening to avoid the line at the station."
          },
          {
            tx: "Mais le matin du départ, son réveil n'a pas sonné. Il a préparé son sac en dix minutes et il a couru jusqu'au métro. Heureusement, le train avait cinq minutes de retard.",
            en: "But on the morning of departure, his alarm did not ring. He packed his bag in ten minutes and ran to the metro. Luckily, the train was five minutes late."
          },
          {
            tx: "Pendant le voyage, il a regardé la campagne par la fenêtre et a écouté de la musique. À son arrivée, sa sœur l'attendait déjà devant la sortie principale.",
            en: "During the trip, he watched the countryside through the window and listened to music. Upon his arrival, his sister was already waiting for him in front of the main exit."
          }
        ],
        quiz: [
          { q: "Pourquoi Lucas a-t-il failli rater son train ?", opts: ["Il a perdu son billet", "Son réveil n'a pas sonné", "Le métro était fermé"], ans: 1 },
          { q: "Qu'est-ce qui l'a aidé à monter dans le train ?", opts: ["Sa sœur l'a conduit", "Le train avait cinq minutes de retard", "Il a pris un taxi"], ans: 1 }
        ]
      },
      {
        id: 'fr-r-b1', level: 'B1', topic: 'Work & Lifestyle',
        title: 'Travailler à distance depuis la côte',
        paragraphs: [
          {
            tx: "Depuis deux ans, Nadia travaille trois jours par semaine depuis son appartement en Bretagne. Avant ce changement, elle passait près de deux heures chaque jour dans les transports en commun.",
            en: "For two years, Nadia has been working three days a week from her apartment in Brittany. Before this change, she spent nearly two hours every day on public transport."
          },
          {
            tx: "Grâce au télétravail, elle organise sa journée plus librement. Le matin, elle commence tôt pour finir ses dossiers difficiles pendant que la maison reste silencieuse. À midi, elle sort marcher au bord de la mer.",
            en: "Thanks to remote work, she organizes her day more freely. In the morning, she starts early to finish her difficult files while the house stays quiet. At noon, she goes out to walk by the sea."
          },
          {
            tx: "Pourtant, elle apprécie toujours les deux jours passés au bureau. Discuter spontanément avec ses collègues autour d'un café aide souvent à résoudre des problèmes qu'un simple message ne suffit pas à clarifier.",
            en: "However, she still appreciates the two days spent at the office. Chatting spontaneously with her colleagues over coffee often helps solve problems that a simple message is not enough to clarify."
          }
        ],
        quiz: [
          { q: "Combien de temps Nadia économise-t-elle les jours de télétravail ?", opts: ["Trente minutes", "Près de deux heures", "Une demi-journée"], ans: 1 },
          { q: "Pourquoi aime-t-elle toujours aller au bureau deux jours par semaine ?", opts: ["La connexion internet y est meilleure", "Les échanges spontanés aident à résoudre des problèmes", "Le café y est gratuit"], ans: 1 }
        ]
      },
      {
        id: 'fr-r-b2', level: 'B2', topic: 'Urban Policy',
        title: 'Des centres-villes pensés sans voiture',
        paragraphs: [
          {
            tx: "Dans de nombreuses métropoles européennes, les municipalités réduisent progressivement la place accordée aux voitures individuelles. Bien que cette transition suscite d'abord des inquiétudes chez certains commerçants, les bilans publiés après deux ans montrent souvent une hausse de la fréquentation piétonne.",
            en: "In many European cities, municipalities are gradually reducing the space allocated to private cars. Although this transition initially raises concerns among some shopkeepers, reports published after two years often show an increase in pedestrian foot traffic."
          },
          {
            tx: "En remplaçant des voies rapides par des pistes cyclables protégées et des arbres, les quartiers deviennent plus silencieux et plus frais durant l'été. Cependant, une telle politique exige que les transports publics soient fiables, fréquents et accessibles dès les communes périphériques.",
            en: "By replacing express lanes with protected bike lanes and trees, neighborhoods become quieter and cooler during summer. However, such a policy requires public transport to be reliable, frequent, and accessible starting from suburban towns."
          },
          {
            tx: "Sans alternative crédible pour les habitants qui travaillent loin du centre, les restrictions risquent d'être perçues comme injustes plutôt que comme une amélioration collective de la qualité de vie.",
            en: "Without a credible alternative for residents who work far from the center, restrictions risk being perceived as unfair rather than as a collective improvement in quality of life."
          }
        ],
        quiz: [
          { q: "Que constatent souvent les bilans deux ans après la piétonnisation ?", opts: ["Une baisse durable des clients", "Une hausse de la fréquentation piétonne", "Une augmentation du bruit"], ans: 1 },
          { q: "Quelle condition est indispensable selon le texte ?", opts: ["Des transports publics fiables depuis la périphérie", "La fermeture de toutes les gares", "Des parkings gratuits dans le centre"], ans: 0 }
        ]
      },
      {
        id: 'fr-r-c1', level: 'C1', topic: 'Culture & Attention',
        title: "L'économie de l'attention et la lecture lente",
        paragraphs: [
          {
            tx: "Nos habitudes de lecture se sont profondément fragmentées sous l'effet des flux numériques permanents. Habitué à parcourir des titres brefs et à passer d'une notification à l'autre, l'esprit peine parfois à soutenir l'effort patient qu'exige un raisonnement complexe.",
            en: "Our reading habits have become deeply fragmented under the influence of constant digital feeds. Accustomed to skimming brief headlines and jumping from one notification to another, the mind sometimes struggles to sustain the patient effort required by a complex argument."
          },
          {
            tx: "Or, la lecture approfondie n'est pas un simple loisir nostalgique : elle façonne notre capacité à nuancer un jugement, à détecter une contradiction implicite et à tolérer l'ambiguïté. Lire lentement un texte exigeant revient à entraîner une discipline cognitive que la vitesse instantanée tend à éroder.",
            en: "Yet deep reading is not a mere nostalgic pastime: it shapes our ability to nuance a judgment, detect an implicit contradiction, and tolerate ambiguity. Reading a demanding text slowly amounts to training a cognitive discipline that instant speed tends to erode."
          },
          {
            tx: "C'est pourquoi de plus en plus de lecteurs instaurent des plages quotidiennes sans écran, redécouvrant dans le silence d'un chapitre imprimé une forme rare de clarté intellectuelle.",
            en: "That is why more and more readers are establishing daily screen-free windows, rediscovering in the silence of a printed chapter a rare form of intellectual clarity."
          }
        ],
        quiz: [
          { q: "Quelle compétence la lecture approfondie renforce-t-elle selon l'auteur ?", opts: ["La vitesse de frappe", "La nuance et la tolérance à l'ambiguïté", "La mémorisation de chiffres"], ans: 1 },
          { q: "Quelle pratique certains lecteurs adoptent-ils pour y remédier ?", opts: ["Lire uniquement des résumés", "Instaurer des moments quotidiens sans écran", "Arrêter de lire des livres imprimés"], ans: 1 }
        ]
      },
      {
        id: 'fr-r-c2', level: 'C2', topic: 'Philosophy & Memory',
        title: "La mémoire des archives et l'oubli numérique",
        paragraphs: [
          {
            tx: "On suppose volontiers que l'ère informatique garantit une conservation perpétuelle du savoir. Pourtant, les archivistes mettent en garde contre un paradoxe saisissant : jamais l'humanité n'a produit autant de traces, et jamais leur pérennité matérielle n'a paru aussi précaire.",
            en: "People readily assume that the computer age guarantees perpetual preservation of knowledge. Yet archivists warn of a striking paradox: never has humanity produced so many records, and never has their material permanence seemed so precarious."
          },
          {
            tx: "Tandis qu'un manuscrit sur parchemin traverse aisément les siècles pourvu qu'on le préserve de l'humidité, un fichier numérique dépend de supports magnétiques éphémères, de formats propriétaires voués à l'obsolescence et de serveurs dont la maintenance repose sur des intérêts économiques fluctuants.",
            en: "Whereas a manuscript on parchment easily endures across centuries provided it is kept from moisture, a digital file depends on ephemeral magnetic media, proprietary formats destined for obsolescence, and servers whose maintenance relies on fluctuating economic interests."
          },
          {
            tx: "Préserver la mémoire collective ne consiste donc pas à accumuler indifféremment des données, mais à exercer un discernement rigoureux quant à ce qui mérite d'être migré, vérifié et transmis aux générations futures.",
            en: "Preserving collective memory therefore does not consist of indiscriminately accumulating data, but of exercising rigorous discernment regarding what deserves to be migrated, verified, and passed down to future generations."
          }
        ],
        quiz: [
          { q: "Quel paradoxe les archivistes soulignent-ils ?", opts: ["Le papier coûte plus cher que les serveurs", "Une production massive de traces coexiste avec une grande fragilité de conservation", "Les bibliothèques ferment toutes"], ans: 1 },
          { q: "Que requiert réellement la préservation de la mémoire collective ?", opts: ["Tout stocker sans trier", "Un discernement rigoureux sur ce qui doit être migré et vérifié", "Revenir exclusivement au parchemin"], ans: 1 }
        ]
      }
    ],
    de: [
      {
        id: 'de-r-a1', level: 'A1', topic: 'Market & Food',
        title: 'Ein Samstag auf dem Wochenmarkt',
        paragraphs: [
          {
            tx: "Heute ist Samstag und das Wetter ist sehr schön. Jonas geht am Morgen mit seiner Tasche auf den Wochenmarkt. Auf dem Platz gibt es viele frische Früchte und Blumen.",
            en: "Today is Saturday and the weather is very nice. In the morning, Jonas goes to the weekly market with his bag. On the square there are many fresh fruits and flowers."
          },
          {
            tx: "Er kauft vier rote Äpfel, ein Brot und ein Stück Käse. Die Verkäuferin ist freundlich und sagt: Das macht zusammen neun Euro. Jonas bezahlt und sagt danke.",
            en: "He buys four red apples, a loaf of bread, and a piece of cheese. The saleswoman is friendly and says: That comes to nine euros altogether. Jonas pays and says thank you."
          },
          {
            tx: "Danach trinkt er einen warmen Kaffee in der Sonne und liest kurz die Zeitung. Am Mittag kocht er zu Hause eine einfache Suppe für seine Familie.",
            en: "Afterward he drinks a warm coffee in the sun and briefly reads the newspaper. At noon he cooks a simple soup at home for his family."
          }
        ],
        quiz: [
          { q: "Wie viel bezahlt Jonas auf dem Markt?", opts: ["Fünf Euro", "Neun Euro", "Zwölf Euro"], ans: 1 },
          { q: "Was macht Jonas am Mittag zu Hause?", opts: ["Er schläft", "Er kocht eine Suppe", "Er fährt Fahrrad"], ans: 1 }
        ]
      },
      {
        id: 'de-r-a2', level: 'A2', topic: 'City & New Job',
        title: 'Ein neuer Anfang in München',
        paragraphs: [
          {
            tx: "Vor einem Monat ist Clara für ihre neue Arbeit nach München umgezogen. Zuerst war es gar nicht einfach, eine bezahlbare Wohnung in der Nähe der U-Bahn zu finden.",
            en: "A month ago, Clara moved to Munich for her new job. At first it was not easy at all to find an affordable apartment near the subway."
          },
          {
            tx: "Am Ende hat sie ein kleines, helles Zimmer in einer Wohngemeinschaft gefunden. Ihre beiden Mitbewohner sind nett und haben ihr sofort geholfen, die schweren Kisten in den dritten Stock zu tragen.",
            en: "In the end, she found a small, bright room in a shared apartment. Her two roommates are kind and immediately helped her carry the heavy boxes up to the third floor."
          },
          {
            tx: "Jeden Morgen fährt sie jetzt mit dem Fahrrad zwanzig Minuten ins Büro. Am Wochenende entdeckt sie gern die Parks und lernt langsam die neue Stadt kennen.",
            en: "Every morning she now rides her bicycle twenty minutes to the office. On weekends she likes exploring the parks and slowly getting to know the new city."
          }
        ],
        quiz: [
          { q: "Was war am Anfang schwierig für Clara?", opts: ["Einen Job zu finden", "Eine bezahlbare Wohnung nahe der U-Bahn zu finden", "Fahrrad zu fahren"], ans: 1 },
          { q: "Wie kommt Clara jeden Morgen ins Büro?", opts: ["Mit dem Fahrrad", "Mit dem Auto", "Zu Fuß"], ans: 0 }
        ]
      },
      {
        id: 'de-r-b1', level: 'B1', topic: 'Travel & Mobility',
        title: 'Warum Nachtzüge wieder beliebt sind',
        paragraphs: [
          {
            tx: "In den letzten Jahren entscheiden sich immer mehr Reisende in Europa für den Nachtzug statt für ein frühes Flugzeug. Obwohl die Fahrt länger dauert, spart man oft eine Hotelübernachtung und kommt morgens direkt im Stadtzentrum an.",
            en: "In recent years, more and more travelers in Europe are choosing the night train instead of an early flight. Although the journey takes longer, one often saves a hotel stay and arrives right in the city center in the morning."
          },
          {
            tx: "Außerdem empfinden viele Menschen die Reise als entspannter, weil man ohne lange Sicherheitskontrollen einsteigen kann. Man legt sein Gepäck ins Abteil, liest noch ein Kapitel und wacht in einem anderen Land wieder auf.",
            en: "Moreover, many people find the trip more relaxing because you can board without long security checks. You put your luggage in the compartment, read another chapter, and wake up in another country."
          },
          {
            tx: "Trotzdem wünschen sich die Fahrgäste günstigere Tickets und mehr direkte Verbindungen zwischen großen Städten, damit der Zug auch für Familien eine realistische Alternative bleibt.",
            en: "Nevertheless, passengers wish for cheaper tickets and more direct connections between major cities so that the train remains a realistic alternative for families as well."
          }
        ],
        quiz: [
          { q: "Welcher praktische Vorteil des Nachtzugs wird genannt?", opts: ["Man spart oft eine Hotelübernachtung und landet im Zentrum", "Er ist immer schneller als ein Flugzeug", "Es gibt kostenloses Abendessen"], ans: 0 },
          { q: "Was fordern viele Fahrgäste noch?", opts: ["Größere Flughäfen", "Günstigere Tickets und mehr Direktverbindungen", "Längere Kontrollen"], ans: 1 }
        ]
      },
      {
        id: 'de-r-b2', level: 'B2', topic: 'Work Culture',
        title: 'Flexibles Arbeiten zwischen Freiheit und Grenze',
        paragraphs: [
          {
            tx: "Die Möglichkeit, regelmäßig im Homeoffice zu arbeiten, hat den Alltag vieler Berufstätiger spürbar verändert. Wer nicht täglich pendeln muss, gewinnt wertvolle Stunden für Familie, Sport oder ruhige Konzentration ohne Bürolärm.",
            en: "The option to work regularly from home has noticeably changed the daily life of many professionals. Anyone who does not have to commute daily gains valuable hours for family, exercise, or quiet concentration without office noise."
          },
          {
            tx: "Gleichzeitig berichten zahlreiche Angestellte, dass die Grenze zwischen Arbeitszeit und Feierabend allmählich verschwimmt. Wenn der Laptop auf dem Küchentisch steht, fällt es schwer, spätabends eingehende Nachrichten wirklich zu ignorieren.",
            en: "At the same time, numerous employees report that the boundary between working hours and time off gradually blurs. When the laptop sits on the kitchen table, it is hard to truly ignore messages arriving late in the evening."
          },
          {
            tx: "Erfolgreiche Teams vereinbaren daher klare Regeln zur Erreichbarkeit: Nicht die ständige Präsenz im Chat zählt, sondern verlässliche Ergebnisse und bewusste Pausen.",
            en: "Successful teams therefore agree on clear rules for availability: it is not constant presence in chat that counts, but reliable results and deliberate breaks."
          }
        ],
        quiz: [
          { q: "Welches Problem entsteht laut Text häufig im Homeoffice?", opts: ["Die Grenze zwischen Arbeit und Feierabend verschwimmt", "Es gibt keine Meetings mehr", "Die Computer sind zu langsam"], ans: 0 },
          { q: "Wie lösen erfolgreiche Teams dieses Problem?", opts: ["Durch ein striktes Homeoffice-Verbot", "Durch klare Regeln zur Erreichbarkeit", "Durch längere Arbeitszeiten"], ans: 1 }
        ]
      },
      {
        id: 'de-r-c1', level: 'C1', topic: 'Focus & Cognition',
        title: 'Die Kunst der ungeteilten Aufmerksamkeit',
        paragraphs: [
          {
            tx: "In einer Arbeitswelt, die schnelle Reaktionen belohnt, gilt Multitasking noch immer fälschlicherweise als Zeichen hoher Effizienz. Neurowissenschaftliche Studien zeigen jedoch eindeutig, dass das menschliche Gehirn Aufgaben nicht gleichzeitig bearbeitet, sondern in rascher Folge zwischen ihnen hin- und herspringt.",
            en: "In a working world that rewards quick reactions, multitasking is still mistakenly regarded as a sign of high efficiency. Neuroscientific studies clearly show, however, that the human brain does not process tasks simultaneously, but rather jumps rapidly back and forth between them."
          },
          {
            tx: "Jeder noch so kurze Kontextwechsel verursacht kognitive Reibungsverluste, die sich über einen ganzen Arbeitstag hinweg zu erheblicher geistiger Ermüdung summieren. Wer alle fünf Minuten seine E-Mails prüft, verliert weit mehr Zeit als die bloßen Sekunden des Lesens.",
            en: "Every context switch, however brief, causes cognitive friction losses that add up over an entire workday to substantial mental fatigue. Whoever checks their emails every five minutes loses far more time than the mere seconds of reading."
          },
          {
            tx: "Geistige Tiefe entsteht erst dort, wo man bewusst Reize abschirmt und einem einzigen Gedanken genügend Raum lässt, sich ohne Unterbrechung zu entfalten.",
            en: "Mental depth arises only where one deliberately screens out stimuli and gives a single thought enough space to unfold without interruption."
          }
        ],
        quiz: [
          { q: "Was tut das Gehirn beim sogenannten Multitasking tatsächlich?", opts: ["Es löst drei Probleme parallel", "Es springt rasch zwischen Aufgaben hin und her", "Es schaltet das Gedächtnis aus"], ans: 1 },
          { q: "Wozu führen häufige Kontextwechsel im Laufe des Tages?", opts: ["Zu höherer Kreativität", "Zu erheblicher geistiger Ermüdung", "Zu schnellerem Lernen"], ans: 1 }
        ]
      },
      {
        id: 'de-r-c2', level: 'C2', topic: 'Language & Society',
        title: 'Sprache als Seismograf gesellschaftlichen Wandels',
        paragraphs: [
          {
            tx: "Kaum ein kulturelles Phänomen reagiert so sensibel und zugleich so beharrlich auf historische Umbrüche wie die Alltagssprache. Während kurzlebige Modewörter innerhalb weniger Jahre wieder in Vergessenheit geraten, lagern sich tiefgreifende technische und soziale Verschiebungen dauerhaft in Metaphern und Redewendungen ab.",
            en: "Hardly any cultural phenomenon reacts as sensitively and at the same time as persistently to historical upheavals as everyday language. While short-lived buzzwords fade into oblivion within a few years, profound technical and social shifts settle permanently into metaphors and idioms."
          },
          {
            tx: "Die regelmäßige Klage über einen vermeintlichen Sprachverfall verkennt dabei zumeist, dass lebendige Sprachen ihre Ausdruckskraft nicht durch starre Abschottung bewahren, sondern durch die Fähigkeit, neue Erfahrungen begrifflich zu fassen.",
            en: "The recurring lament over an alleged decline of language mostly overlooks the fact that living languages do not preserve their expressive power through rigid isolation, but through the ability to grasp new experiences conceptually."
          },
          {
            tx: "Wer den Wandel des Wortschatzes nüchtern beobachtet, erkennt darin weniger einen Verlust an Präzision als vielmehr das fortwährende Bemühen einer Gemeinschaft, ihre sich wandelnde Wirklichkeit verständlich zu machen.",
            en: "Anyone who observes the transformation of vocabulary soberly sees in it less a loss of precision than the ongoing effort of a community to make its changing reality intelligible."
          }
        ],
        quiz: [
          { q: "Was verkennt die Klage über angeblichen Sprachverfall laut Text?", opts: ["Dass lebendige Sprachen durch Anpassung an neue Erfahrungen stark bleiben", "Dass Grammatik unwichtig ist", "Dass Modewörter ewig bestehen"], ans: 0 },
          { q: "Wodurch zeigen sich tiefgreifende soziale Verschiebungen in der Sprache?", opts: ["Nur in Wörterbüchern", "In dauerhaften Metaphern und Redewendungen", "In kürzeren Sätzen"], ans: 1 }
        ]
      }
    ],
    es: [
      {
        id: 'es-r-a1', level: 'A1', topic: 'Daily Life & Park',
        title: 'Una tarde tranquila en el parque',
        paragraphs: [
          {
            tx: "Hoy es domingo y hace muy buen tiempo en Madrid. Elena camina por el parque con su hermano pequeño Mateo. Hay muchas familias, perros y árboles verdes.",
            en: "Today is Sunday and the weather is very nice in Madrid. Elena walks through the park with her little brother Mateo. There are many families, dogs, and green trees."
          },
          {
            tx: "Cerca del lago, compran dos helados de chocolate y se sientan en un banco. Mateo mira los barcos pequeños en el agua y ríe mucho. Elena toma una foto con su teléfono.",
            en: "Near the lake, they buy two chocolate ice creams and sit on a bench. Mateo watches the small boats on the water and laughs a lot. Elena takes a photo with her phone."
          },
          {
            tx: "A las seis de la tarde, regresan a casa caminando despacio. Están un poco cansados, pero muy contentos después de pasar una tarde tan bonita juntos.",
            en: "At six in the evening, they return home walking slowly. They are a little tired, yet very happy after spending such a lovely afternoon together."
          }
        ],
        quiz: [
          { q: "¿Qué compran Elena y Mateo cerca del lago?", opts: ["Dos cafés", "Dos helados de chocolate", "Dos libros"], ans: 1 },
          { q: "¿A qué hora regresan a casa?", opts: ["A las cuatro", "A las seis de la tarde", "A las nueve"], ans: 1 }
        ]
      },
      {
        id: 'es-r-a2', level: 'A2', topic: 'Travel Story',
        title: 'Un viaje inesperado a Sevilla',
        paragraphs: [
          {
            tx: "El mes pasado, Diego tenía tres días libres y decidió visitar Sevilla por primera vez. Reservó un pequeño hotel en el centro histórico y preparó una maleta muy ligera.",
            en: "Last month, Diego had three days off and decided to visit Seville for the first time. He booked a small hotel in the historic center and packed a very light suitcase."
          },
          {
            tx: "Cuando llegó a la ciudad, las calles estaban llenas de música y olor a naranjas. Durante el día visitó la plaza principal y probó platos locales en un mercado antiguo.",
            en: "When he arrived in the city, the streets were full of music and the scent of oranges. During the day he visited the main square and tried local dishes at an old market."
          },
          {
            tx: "Lo mejor del viaje ocurrió el último día, cuando conoció a un guía muy amable que le contó historias fascinantes sobre los edificios del barrio. Diego prometió volver en primavera.",
            en: "The best part of the trip happened on the last day, when he met a very kind guide who told him fascinating stories about the neighborhood's buildings. Diego promised to return in spring."
          }
        ],
        quiz: [
          { q: "¿Cuántos días libres tenía Diego?", opts: ["Tres días", "Una semana", "Cinco días"], ans: 0 },
          { q: "¿Qué fue lo mejor del viaje para Diego?", opts: ["El hotel barato", "Conocer a un guía que le contó historias del barrio", "Comprar recuerdos"], ans: 1 }
        ]
      },
      {
        id: 'es-r-b1', level: 'B1', topic: 'Language Learning',
        title: 'Perder el miedo a equivocarse',
        paragraphs: [
          {
            tx: "Cuando Sofía empezó a estudiar español, conocía muchas reglas gramaticales pero evitaba hablar en voz alta por miedo a cometer errores. Cada vez que alguien le hacía una pregunta, pensaba demasiado antes de responder.",
            en: "When Sofía started studying Spanish, she knew many grammar rules but avoided speaking aloud for fear of making mistakes. Every time someone asked her a question, she overthought before answering."
          },
          {
            tx: "Todo cambió cuando se unió a un grupo semanal de intercambio lingüístico. Allí descubrió que los demás estudiantes tenían exactamente las mismas dudas y que nadie juzgaba una palabra mal pronunciada.",
            en: "Everything changed when she joined a weekly language exchange group. There she discovered that the other students had the exact same doubts and that nobody judged a mispronounced word."
          },
          {
            tx: "Poco a poco, comprendió que equivocarse no frena el aprendizaje, sino que forma parte esencial del camino hacia la fluidez real.",
            en: "Little by little, she understood that making mistakes does not slow down learning, but rather forms an essential part of the road toward real fluency."
          }
        ],
        quiz: [
          { q: "¿Por qué evitaba Sofía hablar en voz alta al principio?", opts: ["No conocía gramática", "Tenía miedo a cometer errores", "No le gustaba el idioma"], ans: 1 },
          { q: "¿Qué la ayudó a superar ese bloqueo?", opts: ["Un grupo semanal de intercambio lingüístico", "Leer diccionarios enteros", "Estudiar sola en silencio"], ans: 0 }
        ]
      },
      {
        id: 'es-r-b2', level: 'B2', topic: 'Culture & Cities',
        title: 'El regreso de las librerías independientes',
        paragraphs: [
          {
            tx: "Hace una década, muchos analistas aseguraban que las librerías de barrio desaparecerían frente al comercio electrónico. Sin embargo, en varias ciudades hispanohablantes han surgido en los últimos años nuevos locales especializados que combinan venta de libros, café y tertulias abiertas.",
            en: "A decade ago, many analysts claimed that neighborhood bookstores would disappear in the face of e-commerce. However, in several Spanish-speaking cities, new specialized shops have emerged in recent years combining book sales, coffee, and open discussions."
          },
          {
            tx: "Aunque los algoritmos recomiendan títulos según compras anteriores, rara vez ofrecen la sorpresa de una recomendación hecha por un librero que escucha con atención lo que busca el lector.",
            en: "Although algorithms recommend titles based on previous purchases, they rarely offer the surprise of a recommendation made by a bookseller who listens carefully to what the reader is looking for."
          },
          {
            tx: "Para que estos espacios sigan siendo viables, resulta clave que los vecinos los valoren no solo como comercios, sino como puntos de encuentro cultural que dan vida al barrio.",
            en: "For these spaces to remain viable, it is crucial that neighbors value them not only as shops, but as cultural meeting points that bring life to the neighborhood."
          }
        ],
        quiz: [
          { q: "¿Qué diferencia a una librería independiente de un algoritmo según el texto?", opts: ["Los precios siempre más bajos", "La recomendación atenta y sorprendente de un librero", "El envío en una hora"], ans: 1 },
          { q: "¿Qué papel cumplen estos locales en el barrio?", opts: ["Puntos de encuentro cultural", "Oficinas privadas", "Almacenes logísticos"], ans: 0 }
        ]
      },
      {
        id: 'es-r-c1', level: 'C1', topic: 'Technology & Cities',
        title: 'La paradoja de la hiperconectividad urbana',
        paragraphs: [
          {
            tx: "Las grandes ciudades contemporáneas disponen de redes de comunicación más veloces que en cualquier otro momento de la historia, y no obstante la sensación de aislamiento cotidiano parece intensificarse entre sus habitantes.",
            en: "Contemporary major cities have faster communication networks than at any other moment in history, and yet the feeling of everyday isolation seems to intensify among their residents."
          },
          {
            tx: "Esta paradoja responde en buena medida a la sustitución de las conversaciones breves e imprevistas —en el transporte, en el mercado o en la escalera— por interacciones filtradas a través de pantallas que permiten evitar cualquier fricción social.",
            en: "This paradox largely stems from the replacement of brief, unplanned conversations — on transit, at the market, or on the stairs — with interactions filtered through screens that allow one to avoid any social friction."
          },
          {
            tx: "Recuperar el tejido comunitario exige diseñar espacios públicos que inviten a detenerse sin prisa, recordándonos que la cercanía real requiere tiempo compartido y no únicamente disponibilidad instantánea.",
            en: "Restoring the community fabric requires designing public spaces that invite people to pause without haste, reminding us that real closeness requires shared time and not merely instant availability."
          }
        ],
        quiz: [
          { q: "¿A qué atribuye el texto la paradoja del aislamiento urbano?", opts: ["A la falta de internet", "A la sustitución de encuentros cotidianos imprevistos por pantallas", "Al cierre de parques"], ans: 1 },
          { q: "¿Qué requiere realmente la cercanía humana según el cierre?", opts: ["Disponibilidad instantánea", "Tiempo compartido en espacios que inviten a detenerse", "Más aplicaciones móviles"], ans: 1 }
        ]
      },
      {
        id: 'es-r-c2', level: 'C2', topic: 'Essays & History',
        title: 'Cartografía del tiempo y memoria compartida',
        paragraphs: [
          {
            tx: "Toda sociedad traza, de manera más o menos consciente, una cartografía selectiva de su pasado: ciertos acontecimientos adquieren relieve monumental, mientras que otros permanecen en los márgenes del relato oficial hasta que una nueva generación decide interrogarlos.",
            en: "Every society draws, more or less consciously, a selective cartography of its past: certain events acquire monumental prominence, while others remain on the margins of the official narrative until a new generation decides to question them."
          },
          {
            tx: "Lejos de constituir un depósito inmutable de fechas, la memoria colectiva opera como un diálogo incesante entre las fuentes heredadas y las inquietudes del presente, sometido siempre a la tensión entre el rigor documental y la necesidad simbólica de cohesión.",
            en: "Far from constituting an immutable repository of dates, collective memory operates as an incessant dialogue between inherited sources and present concerns, always subject to the tension between documentary rigor and the symbolic need for cohesion."
          },
          {
            tx: "Cultivar una conciencia histórica madura implica aceptar esa complejidad sin caer ni en la idealización acrítica ni en el escepticismo paralizante.",
            en: "Cultivating a mature historical awareness implies accepting that complexity without falling into either uncritical idealization or paralyzing skepticism."
          }
        ],
        quiz: [
          { q: "¿Cómo describe el autor la memoria colectiva?", opts: ["Un depósito fijo e inmutable de fechas", "Un diálogo constante entre fuentes heredadas e inquietudes del presente", "Un simple ejercicio de nostalgia"], ans: 1 },
          { q: "¿Qué exige una conciencia histórica madura?", opts: ["Idealizar el pasado", "Aceptar la complejidad evitando extremos acríticos o paralizantes", "Ignorar los documentos antiguos"], ans: 1 }
        ]
      }
    ]
  };

  function ensureReaderState() {
    if (!VV.state) VV.state = {};
    if (!Array.isArray(VV.state.readerQueue)) VV.state.readerQueue = [];
    if (!VV.state.readerProgress || typeof VV.state.readerProgress !== 'object') VV.state.readerProgress = {};
    return { queue: VV.state.readerQueue, progress: VV.state.readerProgress };
  }

  function tokenize(s) {
    const m = String(s || '').match(/[A-Za-z\u00c0-\u024f\u0152\u0153\u00df]+(?:['\u2019-][A-Za-z\u00c0-\u024f\u0152\u0153\u00df]+)*/g);
    return m ? m : [];
  }

  VV.readersApp = {
    _v9c: true,
    PASSAGES,
    lang: 'fr',
    activePassageId: null,
    showTranslation: false,
    highlightUnknown: true,
    selectedWord: null, // { token, card, gloss, isMastered }
    quizAnswers: {},
    quizSubmitted: false,
    _langCtxCache: {}, // lang -> { masteredSet, cardByToken, vocabDict, loadedKey }

    getPassages(lang) {
      return PASSAGES[String(lang || 'fr').toLowerCase()] || PASSAGES.fr;
    },

    getCompletedCount(lang) {
      const { progress } = ensureReaderState();
      return this.getPassages(lang).filter((p) => Boolean(progress[p.id])).length;
    },

    isQueued(cardId) {
      const { queue } = ensureReaderState();
      return queue.includes(String(cardId || ''));
    },

    queueCardForFlashcards(card) {
      if (!card || !card.id) return false;
      const { queue } = ensureReaderState();
      const cid = String(card.id);
      if (!queue.includes(cid)) {
        queue.unshift(cid);
        if (queue.length > 60) queue.length = 60;
      }
      // Make sure card is active in SRS (if it was mastered, move to learning so it appears in Due)
      if (!VV.state.srs || typeof VV.state.srs !== 'object') VV.state.srs = {};
      const existing = VV.state.srs[cid];
      if (!existing) {
        VV.state.srs[cid] = { status: 'learning', goodCount: 0, recoveryLeft: 0, reps: 0 };
      } else if (existing.status === 'mastered') {
        existing.status = 'learning';
      }
      if (typeof VV.saveState === 'function') VV.saveState();
      return true;
    },

    removeFromReaderQueue(cardId) {
      const { queue } = ensureReaderState();
      const cid = String(cardId || '');
      const idx = queue.indexOf(cid);
      if (idx >= 0) {
        queue.splice(idx, 1);
        if (typeof VV.saveState === 'function') VV.saveState();
        return true;
      }
      return false;
    },

    async buildLanguageContext(lang) {
      const l = String(lang || 'fr').toLowerCase();
      const activeLvl = typeof VV.getLevel === 'function' ? VV.getLevel(l) : 'A1';
      const decksToLoad = new Set(['A1', 'A2', 'B1', 'B2', activeLvl]);
      Object.entries((VV.state && VV.state.srs) || {}).forEach(([id, rec]) => {
        if (rec && rec.status === 'mastered' && id.toLowerCase().startsWith(`${l}-`)) {
          const lv = String(id).split('-')[1];
          if (lv) decksToLoad.add(lv.toUpperCase());
        }
      });

      const loaded = await Promise.all(Array.from(decksToLoad).map((lv) => VV.loadDeck(l, lv)));
      const allCards = [];
      const seen = new Set();
      // Sort A1 -> C2 so lower-CEFR everyday lemma wins lookup collisions
      const lvOrder = { A1: 0, A2: 1, B1: 2, B2: 3, C1: 4, C2: 5 };
      loaded
        .sort((a, b) => (lvOrder[String(a.level || '').toUpperCase()] ?? 9) - (lvOrder[String(b.level || '').toUpperCase()] ?? 9))
        .forEach((d) => {
          (d.cards || []).forEach((c) => {
            if (c && c.id && !seen.has(c.id)) {
              seen.add(c.id);
              allCards.push(c);
            }
          });
        });

      let masteredSet = new Set();
      let vocabDict = {};
      if (VV.checkpointApp && typeof VV.checkpointApp.buildVocabAndMastered === 'function') {
        const res = VV.checkpointApp.buildVocabAndMastered(l, allCards);
        masteredSet = res.masteredSet;
        vocabDict = res.vocabDict;
      } else {
        allCards.forEach((c) => {
          const rec = typeof VV.getCardRecord === 'function' ? VV.getCardRecord(c.id) : null;
          if (rec && rec.status === 'mastered') masteredSet.add(String(c.word || '').toLowerCase());
        });
      }

      // Build token -> card lookup (exact word + inflections + verb forms for A1-B1)
      const cardByToken = {};
      const addMap = (tok, card) => {
        const k = String(tok || '').trim().toLowerCase();
        if (k && !cardByToken[k]) cardByToken[k] = card;
      };
      allCards.forEach((c) => {
        const wl = String(c.word || '').trim().toLowerCase();
        if (!wl) return;
        addMap(wl, c);
        if (VV.checkpointApp && typeof VV.checkpointApp.getCardSurfaceForms === 'function') {
          const pos = String(c.pos || '').toLowerCase();
          if (pos !== 'verb' || c.level === 'A1' || c.level === 'A2' || c.level === 'B1') {
            VV.checkpointApp.getCardSurfaceForms(c).forEach((sf) => addMap(sf, c));
          }
        }
      });

      const ctx = { lang: l, masteredSet, vocabDict, cardByToken };
      this._langCtxCache[l] = ctx;
      return ctx;
    },

    isTokenKnown(token, ctx) {
      if (!ctx || !ctx.masteredSet) return false;
      if (VV.checkpointApp && typeof VV.checkpointApp.isTokenCovered === 'function') {
        return VV.checkpointApp.isTokenCovered(token, ctx.lang, ctx.masteredSet);
      }
      return ctx.masteredSet.has(String(token || '').toLowerCase());
    },

    resolveToken(rawToken, ctx) {
      const t = String(rawToken || '').trim().toLowerCase().replace(/\u2019/g, "'");
      if (!t || !ctx) return { token: rawToken, card: null, gloss: null, isMastered: false };
      const isMastered = this.isTokenKnown(rawToken, ctx);

      let card = ctx.cardByToken[t] || null;
      if (!card && ctx.lang === 'fr' && t.includes("'")) {
        const root = t.split("'").pop();
        card = ctx.cardByToken[root] || null;
      }
      if (!card && t.length >= 4 && t.endsWith('s')) card = ctx.cardByToken[t.slice(0, -1)] || null;
      if (!card && t.length >= 5 && t.endsWith('es')) card = ctx.cardByToken[t.slice(0, -2)] || null;

      let gloss = null;
      if (card) {
        gloss = {
          head: card.article ? `${card.article} ${card.word}` : card.word,
          pos: card.pos || '',
          meaning: card.meaning || ''
        };
      } else if (VV.checkpointApp && typeof VV.checkpointApp.lookupWordGloss === 'function') {
        gloss = VV.checkpointApp.lookupWordGloss(rawToken, ctx.lang, ctx.vocabDict);
      }
      return { token: rawToken, card, gloss, isMastered };
    },

    analyzePassage(passage, ctx) {
      let total = 0;
      let known = 0;
      const unknownUnique = new Set();
      (passage.paragraphs || []).forEach((p) => {
        tokenize(p.tx).forEach((tok) => {
          total += 1;
          if (this.isTokenKnown(tok, ctx)) {
            known += 1;
          } else {
            unknownUnique.add(tok.toLowerCase());
          }
        });
      });
      const pct = total ? Math.round((known / total) * 100) : 0;
      let badge = { label: 'Stretch Read', cls: 'bg-indigo-500/15 text-indigo-400 border-indigo-500/35' };
      if (pct >= 95) badge = { label: 'Comfort Read', cls: 'bg-emerald-500/15 text-emerald-500 border-emerald-500/35' };
      else if (pct >= 80) badge = { label: 'i+1 Sweet Spot', cls: 'bg-amber-500/20 text-amber-500 border-amber-500/45 font-bold' };
      return { total, known, pct, unknownCount: unknownUnique.size, badge };
    },

    renderInteractiveText(text, ctx) {
      const segs = String(text || '').split(/([A-Za-z\u00c0-\u024f\u0152\u0153\u00df]+(?:['\u2019][A-Za-z\u00c0-\u024f\u0152\u0153\u00df]+)*)/g);
      return segs.map((seg) => {
        if (!seg) return '';
        if (!/[A-Za-z\u00c0-\u024f\u0152\u0153\u00df]/.test(seg)) return VV.escapeHtml(seg);
        const known = this.isTokenKnown(seg, ctx);
        const isSel = this.selectedWord && this.selectedWord.token.toLowerCase() === seg.toLowerCase();
        const cls = isSel
          ? 'vv-reader-tok vv-reader-tok-active'
          : (!known && this.highlightUnknown ? 'vv-reader-tok vv-reader-tok-unk' : 'vv-reader-tok');
        return `<span class="${cls}" data-reader-tok="${VV.escapeHtml(seg)}" tabindex="0">${VV.escapeHtml(seg)}</span>`;
      }).join('');
    },

    async open(langOverride, passageId) {
      const lang = String(langOverride || (typeof VV.getLang === 'function' ? VV.getLang() : 'fr')).toLowerCase();
      this.lang = PASSAGES[lang] ? lang : 'fr';
      this.selectedWord = null;
      this.quizAnswers = {};
      this.quizSubmitted = false;

      if (typeof VV.openModal === 'function') VV.openModal('modal-readers');
      const body = document.getElementById('modal-readers-body');
      if (body) {
        body.innerHTML = '<div class="py-10 text-center text-xs font-mono text-slate-400">Analyzing your mastered vocabulary for i+1 coverage...</div>';
      }

      const ctx = await this.buildLanguageContext(this.lang);
      if (passageId) {
        this.activePassageId = passageId;
      } else {
        this.activePassageId = null;
      }
      this.render(ctx);
    },

    selectPassage(pid) {
      this.activePassageId = pid;
      this.selectedWord = null;
      this.showTranslation = false;
      this.quizAnswers = {};
      this.quizSubmitted = false;
      if (typeof window !== 'undefined' && window.speechSynthesis) {
        try { window.speechSynthesis.cancel(); } catch (_e) {}
      }
      this.render(this._langCtxCache[this.lang]);
    },

    inspectWord(rawToken) {
      const ctx = this._langCtxCache[this.lang];
      if (!ctx) return;
      this.selectedWord = this.resolveToken(rawToken, ctx);
      this.render(ctx);
    },

    submitQuiz() {
      const p = this.getPassages(this.lang).find((x) => x.id === this.activePassageId);
      if (!p || !Array.isArray(p.quiz)) return;
      let correct = 0;
      p.quiz.forEach((q, i) => {
        if (Number(this.quizAnswers[i]) === q.ans) correct += 1;
      });
      this.quizSubmitted = true;

      const { progress } = ensureReaderState();
      const prev = progress[p.id];
      const passed = correct === p.quiz.length;
      if (!prev || correct > (prev.score || 0)) {
        progress[p.id] = { completedAt: new Date().toISOString(), score: correct, total: p.quiz.length };
      }
      if (passed && !prev && VV.state) {
        VV.state.xp = (Number(VV.state.xp) || 0) + 25;
      }
      if (typeof VV.saveState === 'function') VV.saveState();
      if (VV.sfx) VV.sfx.play(passed ? 'mastered' : 'wrong');
      if (typeof VV.toast === 'function') {
        VV.toast(passed ? 'Passage completed! +25 XP logged.' : `Scored ${correct}/${p.quiz.length} — review the passage and try again!`, passed ? 'success' : 'warn');
      }
      this.render(this._langCtxCache[this.lang]);
    },

    render(ctx) {
      const body = document.getElementById('modal-readers-body');
      const titleEl = document.getElementById('modal-readers-title');
      const subEl = document.getElementById('modal-readers-sub');
      if (!body) return;

      const meta = (VV.LANG_META && VV.LANG_META[this.lang]) || { name: this.lang.toUpperCase() };
      const list = this.getPassages(this.lang);
      const { queue, progress } = ensureReaderState();

      if (titleEl) titleEl.textContent = `${meta.name} i+1 Graded Micro-Readers`;
      if (subEl) subEl.textContent = `Tap any word for instant meaning & 1-tap Flashcards queueing · ${this.getCompletedCount(this.lang)}/${list.length} completed · ${queue.length} queued`;

      // LIST VIEW
      if (!this.activePassageId) {
        const cardsHtml = list.map((p) => {
          const stats = this.analyzePassage(p, ctx);
          const done = Boolean(progress[p.id]);
          const wordCount = stats.total;
          return `
            <button type="button" data-open-passage="${VV.escapeHtml(p.id)}" class="w-full text-left rounded-xl border border-slate-200 dark:border-slate-800 hover:border-amber-500/60 bg-slate-50/70 dark:bg-slate-950/60 p-4 transition space-y-2">
              <div class="flex flex-wrap items-center justify-between gap-2">
                <div class="flex items-center gap-1.5">
                  <span class="px-2 py-0.5 rounded bg-amber-500/15 text-amber-500 font-mono text-[10px] font-bold">${VV.escapeHtml(p.level)}</span>
                  <span class="text-[11px] text-slate-400 font-mono">${VV.escapeHtml(p.topic)} · ${wordCount} words</span>
                  ${done ? '<span class="px-1.5 py-0.5 rounded bg-emerald-500/15 text-emerald-500 font-mono text-[9px] font-bold">DONE</span>' : ''}
                </div>
                <div class="flex items-center gap-1.5">
                  <span class="px-2 py-0.5 rounded border text-[10px] font-mono ${stats.badge.cls}">${stats.pct}% Known · ${stats.badge.label}</span>
                </div>
              </div>
              <div class="font-serif text-base sm:text-lg font-bold text-slate-900 dark:text-slate-100">${VV.escapeHtml(p.title)}</div>
              <p class="text-xs text-slate-500 dark:text-slate-400 line-clamp-2">${VV.escapeHtml(p.paragraphs[0].tx)}</p>
            </button>`;
        }).join('');

        body.innerHTML = `
          <div class="space-y-3">
            <div class="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-amber-500/30 bg-amber-500/[0.06] px-3.5 py-2.5 text-xs">
              <span><strong>i+1 Sweet Spot (80–94% known):</strong> ideal comprehensible input. Tap unknown words to queue them straight into Flashcards.</span>
              <span class="font-mono text-[11px] text-amber-500 font-bold shrink-0">Mastered: ${ctx && ctx.masteredSet ? ctx.masteredSet.size : 0} forms</span>
            </div>
            <div class="grid grid-cols-1 gap-2.5">${cardsHtml}</div>
          </div>`;

        document.querySelectorAll('[data-open-passage]').forEach((b) => {
          b.onclick = () => this.selectPassage(b.dataset.openPassage);
        });
        return;
      }

      // READER VIEW
      const p = list.find((x) => x.id === this.activePassageId) || list[0];
      const stats = this.analyzePassage(p, ctx);
      const fullText = p.paragraphs.map((x) => x.tx).join(' ');

      let inspectorHtml = `
        <div class="rounded-xl border border-dashed border-slate-300 dark:border-slate-700 bg-slate-50/50 dark:bg-slate-950/40 px-3.5 py-2.5 text-xs text-slate-500 dark:text-slate-400">
          Tap any word in the passage below to see its meaning, hear pronunciation, and queue it straight into your Flashcards deck.
        </div>`;

      if (this.selectedWord) {
        const sw = this.selectedWord;
        const c = sw.card;
        const g = sw.gloss;
        const queued = c ? this.isQueued(c.id) : false;
        const artHtml = (c && c.article)
          ? `<span class="${VV.genderTextClass ? VV.genderTextClass(c.gender, c.article) : 'text-amber-500'} mr-1 font-semibold">${VV.escapeHtml(c.article)}</span>`
          : '';
        const headWord = c ? `${artHtml}${VV.escapeHtml(c.word)}` : VV.escapeHtml((g && g.head) || sw.token);
        const meaningTxt = (c && c.meaning) || (g && g.meaning) || 'Tap full passage translation for context.';
        const statusPill = sw.isMastered
          ? '<span class="px-1.5 py-0.5 rounded bg-emerald-500/15 text-emerald-500 font-mono text-[9px] font-bold">MASTERED</span>'
          : '<span class="px-1.5 py-0.5 rounded bg-amber-500/15 text-amber-500 font-mono text-[9px] font-bold">UNMASTERED</span>';

        inspectorHtml = `
          <div id="vv-reader-inspector" class="rounded-xl border border-amber-500/45 bg-amber-500/[0.07] p-3.5 space-y-2">
            <div class="flex flex-wrap items-start justify-between gap-2">
              <div class="space-y-0.5 min-w-0">
                <div class="flex flex-wrap items-center gap-1.5">
                  <span class="font-serif text-lg font-bold">${headWord}</span>
                  ${c && c.ipa ? `<span class="font-mono text-[11px] text-indigo-400">${VV.escapeHtml(c.ipa)}</span>` : ''}
                  ${(c && c.pos) || (g && g.pos) ? `<span class="px-1.5 py-0.5 rounded bg-slate-200/70 dark:bg-slate-800 font-mono text-[9px] uppercase">${VV.escapeHtml((c && c.pos) || g.pos)}</span>` : ''}
                  ${c && c.level ? `<span class="px-1.5 py-0.5 rounded bg-indigo-500/15 text-indigo-400 font-mono text-[9px] font-bold">${VV.escapeHtml(c.level)}</span>` : ''}
                  ${statusPill}
                </div>
                <div class="text-xs font-semibold text-slate-800 dark:text-slate-100">${VV.escapeHtml(meaningTxt)}</div>
              </div>
              <div class="flex flex-wrap items-center gap-1.5 shrink-0">
                <button type="button" id="rdr-btn-spk-word" class="px-2.5 py-1 rounded-lg text-[11px] font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500">Audio</button>
                <button type="button" id="rdr-btn-spk-word-slow" class="px-2 py-1 rounded-lg text-[11px] font-mono border border-slate-300 dark:border-slate-700 hover:border-indigo-500">0.75x</button>
                ${c ? (queued
                  ? '<span class="px-2.5 py-1 rounded-lg text-[11px] font-bold bg-emerald-500/15 text-emerald-500 border border-emerald-500/35">Queued ✓</span>'
                  : '<button type="button" id="rdr-btn-queue-card" class="px-2.5 py-1 rounded-lg text-[11px] font-bold bg-amber-500 text-slate-950 hover:bg-amber-400">+ Queue in Flashcards</button>') : ''}
                ${c ? '<button type="button" id="rdr-btn-study-now" class="px-2.5 py-1 rounded-lg text-[11px] font-bold border border-indigo-500/45 text-indigo-400 hover:bg-indigo-500/15">Study Now →</button>' : ''}
              </div>
            </div>
          </div>`;
      }

      const parasHtml = p.paragraphs.map((para, idx) => `
        <div class="space-y-1.5">
          <div class="flex items-start gap-2">
            <button type="button" data-rdr-para-spk="${idx}" title="Play paragraph" class="mt-1 shrink-0 px-2 py-1 rounded-lg text-[10px] border border-slate-300 dark:border-slate-700 hover:border-amber-500 text-slate-400 hover:text-amber-500">▶</button>
            <p class="font-serif text-base sm:text-lg leading-relaxed text-slate-800 dark:text-slate-100">${this.renderInteractiveText(para.tx, ctx)}</p>
          </div>
          ${this.showTranslation ? `<p class="pl-8 text-xs italic text-slate-500 dark:text-slate-400 leading-relaxed">${VV.escapeHtml(para.en)}</p>` : ''}
        </div>`).join('');

      const quizHtml = (p.quiz || []).map((q, qi) => `
        <div class="space-y-1.5">
          <div class="text-xs font-semibold">${qi + 1}. ${VV.escapeHtml(q.q)}</div>
          <div class="grid grid-cols-1 gap-1.5">
            ${q.opts.map((opt, oi) => {
              const picked = Number(this.quizAnswers[qi]) === oi;
              let cls = 'border-slate-200 dark:border-slate-800 hover:border-amber-500';
              if (this.quizSubmitted) {
                if (oi === q.ans) cls = 'border-emerald-500 bg-emerald-500/15 text-emerald-500 font-bold';
                else if (picked) cls = 'border-rose-500 bg-rose-500/15 text-rose-500';
                else cls = 'opacity-50 border-slate-200 dark:border-slate-800';
              } else if (picked) {
                cls = 'border-amber-500 bg-amber-500/15 text-amber-500 font-bold';
              }
              return `<button type="button" data-rdr-q="${qi}" data-rdr-opt="${oi}" ${this.quizSubmitted ? 'disabled' : ''} class="px-3 py-2 rounded-xl border text-left text-xs transition ${cls}">${VV.escapeHtml(opt)}</button>`;
            }).join('')}
          </div>
        </div>`).join('');

      const allAnswered = (p.quiz || []).every((_q, qi) => this.quizAnswers[qi] !== undefined);

      body.innerHTML = `
        <div class="space-y-4">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <button type="button" id="rdr-btn-back" class="px-3 py-1.5 rounded-lg text-xs font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500">← All Passages</button>
            <div class="flex flex-wrap items-center gap-1.5">
              <span class="px-2 py-0.5 rounded bg-amber-500/15 text-amber-500 font-mono text-[10px] font-bold">${VV.escapeHtml(p.level)}</span>
              <span class="px-2 py-0.5 rounded border text-[10px] font-mono ${stats.badge.cls}">${stats.pct}% Known (${stats.unknownCount} new) · ${stats.badge.label}</span>
            </div>
          </div>

          <div class="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-slate-200 dark:border-slate-800">
            <h3 class="font-serif text-xl sm:text-2xl font-bold">${VV.escapeHtml(p.title)}</h3>
            <div class="flex flex-wrap items-center gap-1.5">
              <button type="button" id="rdr-btn-play-all" class="px-2.5 py-1.5 rounded-lg text-[11px] font-bold bg-amber-500 text-slate-950 hover:bg-amber-400">Play Passage</button>
              <button type="button" id="rdr-btn-play-slow" class="px-2.5 py-1.5 rounded-lg text-[11px] font-mono border border-slate-300 dark:border-slate-700 hover:border-indigo-500">0.75x</button>
              <button type="button" id="rdr-btn-stop-audio" class="px-2 py-1.5 rounded-lg text-[11px] border border-slate-300 dark:border-slate-700 text-slate-400 hover:text-rose-400">Stop</button>
              <button type="button" id="rdr-btn-toggle-unk" class="px-2.5 py-1.5 rounded-lg text-[11px] font-mono border border-slate-300 dark:border-slate-700 ${this.highlightUnknown ? 'text-amber-500 border-amber-500/50' : 'text-slate-400'}">Highlight New</button>
              <button type="button" id="rdr-btn-toggle-en" class="px-2.5 py-1.5 rounded-lg text-[11px] font-semibold border border-slate-300 dark:border-slate-700 hover:border-indigo-500">${this.showTranslation ? 'Hide EN' : 'Show EN'}</button>
            </div>
          </div>

          ${inspectorHtml}

          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950/60 p-4 sm:p-5 space-y-4">
            ${parasHtml}
          </div>

          <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/50 p-4 space-y-3">
            <div class="flex items-center justify-between">
              <span class="text-[11px] font-mono uppercase tracking-wider text-indigo-400 font-bold">Quick Comprehension Check (+25 XP)</span>
              ${this.quizSubmitted ? '<button type="button" id="rdr-btn-retry-quiz" class="text-[11px] text-amber-500 hover:underline">Retry</button>' : ''}
            </div>
            ${quizHtml}
            ${!this.quizSubmitted
              ? `<button type="button" id="rdr-btn-submit-quiz" ${allAnswered ? '' : 'disabled'} class="px-4 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white disabled:opacity-40">Check Comprehension</button>`
              : ''}
          </div>
        </div>`;

      const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
      bind('rdr-btn-back', () => { this.activePassageId = null; this.selectedWord = null; this.render(ctx); });
      bind('rdr-btn-play-all', () => { if (VV.tts) VV.tts.speak(fullText, this.lang); });
      bind('rdr-btn-play-slow', () => { if (VV.speakSlow) VV.speakSlow(fullText, this.lang); });
      bind('rdr-btn-stop-audio', () => { if (typeof window !== 'undefined' && window.speechSynthesis) window.speechSynthesis.cancel(); });
      bind('rdr-btn-toggle-unk', () => { this.highlightUnknown = !this.highlightUnknown; this.render(ctx); });
      bind('rdr-btn-toggle-en', () => { this.showTranslation = !this.showTranslation; this.render(ctx); });

      document.querySelectorAll('[data-rdr-para-spk]').forEach((b) => {
        b.onclick = () => {
          const para = p.paragraphs[Number(b.dataset.rdrParaSpk)];
          if (para && VV.tts) VV.tts.speak(para.tx, this.lang);
        };
      });

      document.querySelectorAll('[data-reader-tok]').forEach((el) => {
        el.onclick = () => this.inspectWord(el.dataset.readerTok);
        el.onkeydown = (e) => { if (e && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); this.inspectWord(el.dataset.readerTok); } };
      });

      if (this.selectedWord) {
        const sw = this.selectedWord;
        const spkStr = sw.card ? (sw.card.article ? `${sw.card.article} ${sw.card.word}` : sw.card.word) : sw.token;
        bind('rdr-btn-spk-word', () => { if (VV.tts) VV.tts.speak(spkStr, this.lang); });
        bind('rdr-btn-spk-word-slow', () => { if (VV.speakSlow) VV.speakSlow(spkStr, this.lang); });
        bind('rdr-btn-queue-card', () => {
          if (sw.card && this.queueCardForFlashcards(sw.card)) {
            if (typeof VV.toast === 'function') VV.toast(`Queued "${sw.card.word}" at the front of ${sw.card.level} Flashcards!`, 'success');
            this.render(ctx);
          }
        });
        bind('rdr-btn-study-now', () => {
          if (!sw.card) return;
          if (typeof VV.closeModal === 'function') VV.closeModal('modal-readers');
          const slug = VV.router && typeof VV.router.slugFor === 'function' ? VV.router.slugFor(this.lang) : 'french';
          if (VV.router) VV.router.navigate(`/${slug}/${String(sw.card.level || 'a1').toLowerCase()}`);
          if (VV.flashcardsApp && typeof VV.flashcardsApp.open === 'function') {
            setTimeout(() => VV.flashcardsApp.open(sw.card.id), 30);
          }
        });
      }

      document.querySelectorAll('[data-rdr-q]').forEach((b) => {
        b.onclick = () => {
          this.quizAnswers[Number(b.dataset.rdrQ)] = Number(b.dataset.rdrOpt);
          this.render(ctx);
        };
      });
      bind('rdr-btn-submit-quiz', () => this.submitQuiz());
      bind('rdr-btn-retry-quiz', () => { this.quizAnswers = {}; this.quizSubmitted = false; this.render(ctx); });
    }
  };
})();
'''


BATCH9C_CSS = """
/* === BATCH 9C: i+1 Graded Micro-Readers Interactive Tokens === */
.vv-reader-tok {
  cursor: pointer;
  border-radius: 0.25rem;
  padding: 0 1px;
  transition: background-color 0.12s ease, color 0.12s ease;
}
.vv-reader-tok:hover,
.vv-reader-tok:focus {
  background: rgba(99, 102, 241, 0.18);
  outline: none;
}
.vv-reader-tok-unk {
  border-bottom: 1.5px dotted rgba(245, 158, 11, 0.85);
}
.vv-reader-tok-active {
  background: rgba(245, 158, 11, 0.28);
  border-bottom: 2px solid #f59e0b;
}
"""


READERS_MODAL_HTML = """  <!-- BATCH 9C: i+1 Graded Micro-Readers Modal -->
  <div id="modal-readers" class="hidden fixed inset-0 z-50 bg-slate-950/75 backdrop-blur-sm flex items-center justify-center p-3 sm:p-4">
    <div class="w-full max-w-3xl max-h-[90vh] flex flex-col rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-editorial-card shadow-2xl overflow-hidden">
      <div class="px-5 py-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between gap-2 shrink-0">
        <div class="min-w-0">
          <h2 id="modal-readers-title" class="font-serif text-lg font-bold truncate">i+1 Graded Micro-Readers</h2>
          <p id="modal-readers-sub" class="text-[11px] text-slate-500 dark:text-slate-400 truncate">Connected reading with live % Known coverage and 1-tap Flashcards queueing.</p>
        </div>
        <button type="button" data-close-modal="modal-readers" class="px-2.5 py-1 rounded-lg text-sm text-slate-400 hover:text-amber-500 shrink-0">×</button>
      </div>
      <div id="modal-readers-body" class="p-4 sm:p-5 overflow-y-auto flex-1"></div>
    </div>
  </div>"""


def write_readers_js_and_css():
    READERS_JS.write_text(GRADED_READERS_CODE.lstrip(), encoding="utf-8", newline="\n")
    print(f"[OK] Wrote js/graded-readers.js ({READERS_JS.stat().st_size / 1024:.1f} KB)")

    css = CSS_PATH.read_text(encoding="utf-8")
    marker = "/* === BATCH 9C: i+1 Graded Micro-Readers"
    if marker in css:
        css = css[:css.index(marker)].rstrip() + "\n" + BATCH9C_CSS.lstrip()
    else:
        css = css.rstrip() + "\n\n" + BATCH9C_CSS.lstrip()
    CSS_PATH.write_text(css, encoding="utf-8", newline="\n")
    print("[OK] Patched css/app.css (interactive reader word tokens)")


def patch_app_core():
    core = CORE_PATH.read_text(encoding="utf-8")

    # 1. Float readerQueue cards to the top of VV.flashcardsApp.open() when filter is 'due' or 'all'
    if "readerQueue" not in core:
        old_sort_end = """          const rank = { recovery: 0, learning: 1, new: 2, pending: 3, mastered: 4 };
          list.sort((a, b) => (rank[VV.getCardRecord(a.id).status] ?? 2) - (rank[VV.getCardRecord(b.id).status] ?? 2));
        }
      }"""
        new_sort_end = """          const rank = { recovery: 0, learning: 1, new: 2, pending: 3, mastered: 4 };
          const rq = Array.isArray(VV.state && VV.state.readerQueue) ? VV.state.readerQueue : [];
          const rqPos = (id) => { const i = rq.indexOf(id); return i >= 0 ? i : 999999; };
          list.sort((a, b) => {
            const pa = rqPos(a.id), pb = rqPos(b.id);
            if (pa !== pb) return pa - pb;
            return (rank[VV.getCardRecord(a.id).status] ?? 2) - (rank[VV.getCardRecord(b.id).status] ?? 2);
          });
        }
      }"""
        if old_sort_end not in core:
            raise RuntimeError("Could not locate card sort block in VV.flashcardsApp.open()")
        core = core.replace(old_sort_end, new_sort_end, 1)

    # 2. Pop rated card from readerQueue inside VV.flashcardsApp.rate()
    if "removeFromReaderQueue" not in core:
        old_rate_head = """    rate(rating) {
      const card = this.currentCard();
      if (!card) return;"""
        new_rate_head = """    rate(rating) {
      const card = this.currentCard();
      if (!card) return;
      if (VV.readersApp && typeof VV.readersApp.removeFromReaderQueue === 'function') {
        VV.readersApp.removeFromReaderQueue(card.id);
      }"""
        if old_rate_head not in core:
            raise RuntimeError("Could not locate rate(rating) head in VV.flashcardsApp")
        core = core.replace(old_rate_head, new_rate_head, 1)

    # 3. Display FROM READER badge on queued flashcards + Read launch pill in Flashcards header
    if "FROM READER" not in core:
        old_leech_badge = """        const leechBadge = (VV.retention && VV.retention.isLeech(rec))
          ? `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-rose-500/20 text-rose-400 border border-rose-500/40 font-bold">LEECH (${Number(rec.lapses || 3)}x)</span>`
          : '';"""
        new_leech_badge = (
            old_leech_badge + "\n"
            "        const readerQueueBadge = (VV.readersApp && VV.readersApp.isQueued(card.id))\n"
            "          ? '<span class=\"px-2 py-0.5 rounded text-[10px] font-mono bg-sky-500/20 text-sky-400 border border-sky-500/40 font-bold\">FROM READER</span>'\n"
            "          : '';"
        )
        if old_leech_badge not in core:
            raise RuntimeError("Could not locate leechBadge in VV.flashcardsApp.render()")
        core = core.replace(old_leech_badge, new_leech_badge, 1)
        core = core.replace(
            "${statusBadge}\n                    ${leechBadge}\n                    ${frontGenderTag}",
            "${statusBadge}\n                    ${leechBadge}\n                    ${readerQueueBadge}\n                    ${frontGenderTag}",
            1,
        )

    if "fc-btn-readers" not in core:
        old_clinic_btn = """            ${retCounts.leeches > 0 ? `<button type="button" id="fc-btn-leech-clinic" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-rose-500/45 bg-rose-500/10 text-rose-400 hover:bg-rose-500/20 transition">Clinic (${retCounts.leeches})</button>` : ''}"""
        new_clinic_btn = (
            '            <button type="button" id="fc-btn-readers" class="px-2.5 py-1.5 rounded-lg text-xs font-bold border border-emerald-500/45 bg-emerald-500/10 text-emerald-500 dark:text-emerald-300 hover:bg-emerald-500/20 transition">Read</button>\n'
            + old_clinic_btn
        )
        if old_clinic_btn not in core:
            raise RuntimeError("Could not locate fc-btn-leech-clinic in VV.flashcardsApp.render()")
        core = core.replace(old_clinic_btn, new_clinic_btn, 1)

        old_bind_lc = "bind('fc-btn-leech-clinic', () => { if (VV.leechClinic) VV.leechClinic.start(VV.getLang()); });"
        new_bind_lc = (
            old_bind_lc + "\n"
            "      bind('fc-btn-readers', () => { if (VV.readersApp) VV.readersApp.open(VV.getLang()); });"
        )
        if old_bind_lc not in core:
            raise RuntimeError("Could not locate fc-btn-leech-clinic binding in bindEvents()")
        core = core.replace(old_bind_lc, new_bind_lc, 1)

    # 4. Add i+1 Micro-Readers button to Home Daily Study Hub Active Skill Drills bar
    if "vv-btn-home-readers" not in core:
        old_vs_btn = """          <button type="button" id="vv-btn-home-vsniper" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-indigo-500/45 bg-indigo-500/10 text-indigo-500 dark:text-indigo-300 hover:bg-indigo-500/20 transition">
            Weak-Verb Sniper${(VV.drillsApp && VV.drillsApp.getWeakVerbCount(lang) > 0) ? ` (${VV.drillsApp.getWeakVerbCount(lang)})` : ''}
          </button>"""
        new_vs_btn = (
            old_vs_btn + "\n"
            '          <button type="button" id="vv-btn-home-readers" class="px-3 py-1.5 rounded-xl text-xs font-bold border border-emerald-500/45 bg-emerald-500/10 text-emerald-500 dark:text-emerald-300 hover:bg-emerald-500/20 transition">\n'
            '            i+1 Micro-Readers${VV.readersApp ? ` (${VV.readersApp.getCompletedCount(lang)}/6)` : \'\'}\n'
            '          </button>'
        )
        if old_vs_btn not in core:
            raise RuntimeError("Could not locate vv-btn-home-vsniper in injectHomeBeginnerHub()")
        core = core.replace(old_vs_btn, new_vs_btn, 1)

        old_vs_bind = "const vsBtn = document.getElementById('vv-btn-home-vsniper');\n    if (vsBtn) vsBtn.onclick = () => { if (VV.drillsApp) VV.drillsApp.startVerbSniper(lang); };"
        new_vs_bind = (
            old_vs_bind + "\n\n"
            "    const rdBtn = document.getElementById('vv-btn-home-readers');\n"
            "    if (rdBtn) rdBtn.onclick = () => { if (VV.readersApp) VV.readersApp.open(lang); };"
        )
        if old_vs_bind not in core:
            raise RuntimeError("Could not locate vv-btn-home-vsniper listener in injectHomeBeginnerHub()")
        core = core.replace(old_vs_bind, new_vs_bind, 1)

    CORE_PATH.write_text(core, encoding="utf-8", newline="\n")
    print("[OK] Patched js/app-core.js (readerQueue priority sort, FROM READER badge & Home/Flashcards buttons)")


def wire_index_and_sw():
    html = INDEX_PATH.read_text(encoding="utf-8")

    if 'id="modal-readers"' not in html:
        if 'id="modal-drills"' in html:
            html = html.replace(
                "  <!-- BATCH 9B: Active Skill Drills Modal (60s Gender Blitz & Weak-Verb Sniper) -->",
                READERS_MODAL_HTML + "\n\n  <!-- BATCH 9B: Active Skill Drills Modal (60s Gender Blitz & Weak-Verb Sniper) -->",
                1,
            )
        else:
            html = html.replace("</body>", READERS_MODAL_HTML + "\n</body>", 1)

    if "graded-readers.js" not in html:
        tag = f'<script src="/js/graded-readers.js?v={CACHE_TAG}"></script>'
        html, n = re.subn(
            r'(<script\s+src="/js/active-drills\.js(?:\?v=[\w.-]+)?"></script>)',
            lambda m: m.group(1) + "\n  " + tag,
            html,
            count=1,
        )
        if n != 1:
            raise RuntimeError("Could not locate /js/active-drills.js script tag in index.html")

    html = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", html)
    INDEX_PATH.write_text(html, encoding="utf-8", newline="\n")

    sw = SW_PATH.read_text(encoding="utf-8")
    if "/js/graded-readers.js" not in sw:
        sw = sw.replace(
            "'/js/active-drills.js",
            f"'/js/graded-readers.js?v={CACHE_TAG}',\n  '/js/active-drills.js",
            1,
        )
    sw = re.sub(
        r"const\s+CACHE_VERSION\s*=\s*'[^']+';",
        lambda _m: f"const CACHE_VERSION = 'verbavia-{CACHE_TAG}';",
        sw,
    )
    sw = re.sub(r"\?v=[\w.-]+", f"?v={CACHE_TAG}", sw)
    SW_PATH.write_text(sw, encoding="utf-8", newline="\n")
    print(f"[OK] Wired js/graded-readers.js & #modal-readers into index.html & sw.js ({CACHE_TAG})")


E2E_9C_JS = r'''
const assert = (c, m) => { if (!c) throw new Error('BATCH 9C QA FAILED: ' + m); };
const fs = require('fs');
const store = {};
global.localStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.location = { protocol: 'https:', origin: 'https://verbavia.pages.dev', pathname: '/french/a1', hash: '', search: '' };
global.history = { pushState: () => {}, replaceState: () => {} };
global.window = global;

const rendered = {};
const homePrepended = [];
global.document = {
  readyState: 'loading', title: '', visibilityState: 'visible',
  body: { contains: () => true },
  documentElement: { classList: { toggle: () => {} } },
  addEventListener: () => {},
  createElement: (tag) => ({ tagName: tag.toUpperCase(), id: '', className: '', innerHTML: '', textContent: '', style: {}, classList: { add: () => {}, remove: () => {}, toggle: () => {} }, remove: () => {} }),
  querySelector: () => null,
  querySelectorAll: () => [],
  getElementById: (id) => {
    if (id === 'view-home') return { innerHTML: '<div>hero</div>', prepend: (el) => homePrepended.push(el) };
    if (id === 'vv-home-daily-hub') return null;
    return {
      set innerHTML(v) { rendered[id] = v; },
      get innerHTML() { return rendered[id] || ''; },
      textContent: '',
      style: {},
      classList: { contains: () => false, toggle: () => {}, add: () => {}, remove: () => {} },
      appendChild: () => {}, removeChild: () => {}, focus: () => {}
    };
  }
};

require('C:/VerbaVia/js/state.js');
require('C:/VerbaVia/js/retention-engine.js');
require('C:/VerbaVia/js/data-vocab.js');
require('C:/VerbaVia/js/data-verbs.js');
require('C:/VerbaVia/js/verb-conjugator.js');
require('C:/VerbaVia/js/active-drills.js');
require('C:/VerbaVia/js/graded-readers.js');
require('C:/VerbaVia/js/app-core.js');
const VV = global.VV;
const rd = VV.readersApp;

// 1. Verify all 18 graded passages across FR/DE/ES (A1-C2)
['fr', 'de', 'es'].forEach((l) => {
  const ps = rd.getPassages(l);
  assert(ps.length === 6, `Expected 6 passages for ${l}, got ${ps.length}`);
  ps.forEach((p) => {
    assert(p.paragraphs.length >= 3 && p.quiz.length === 2, `Invalid structure in ${p.id}`);
  });
});

// 2. Load real FR A1 & A2 decks and test % Known coverage + word lookup + 1-tap queueing
const frA1 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/fr/a1.json', 'utf8'));
const frA2 = JSON.parse(fs.readFileSync('C:/VerbaVia/decks/fr/a2.json', 'utf8'));
VV.loadDeck = async (_lang, lv) => ({
  source: 'json',
  level: lv,
  cards: lv === 'A1' ? frA1 : (lv === 'A2' ? frA2 : [])
});

VV.state.srs = {};
frA1.slice(0, 300).forEach((c) => { VV.state.srs[c.id] = { status: 'mastered', goodCount: 3, reps: 4 }; });

(async () => {
  await rd.open('fr');
  const listHtml = rendered['modal-readers-body'] || '';
  assert(listHtml.includes('Un matin calme') && listHtml.includes('% Known'), 'Reader list missing passage or % Known badge');

  // Open A1 passage and inspect an unmastered word that exists in A1/A2 decks
  rd.selectPassage('fr-r-a1');
  const pHtml = rendered['modal-readers-body'] || '';
  assert(pHtml.includes('vv-reader-tok') && pHtml.includes('Quick Comprehension Check'), 'Passage view missing interactive tokens or quiz');

  const ctx = rd._langCtxCache.fr;
  const statsA1 = rd.analyzePassage(rd.getPassages('fr')[0], ctx);
  assert(statsA1.total >= 70 && statsA1.pct > 0, 'Coverage analysis failed: ' + JSON.stringify(statsA1));

  // Find a deck-backed unmastered word from the A1 passage
  const p0 = rd.getPassages('fr')[0];
  const sampleWords = p0.paragraphs.map(x => x.tx).join(' ').match(/[A-Za-z\u00c0-\u024f]+/g) || [];
  let targetResolved = null;
  for (const w of sampleWords) {
    const r = rd.resolveToken(w, ctx);
    if (r.card && !r.isMastered && r.card.level === 'A1') { targetResolved = r; break; }
  }
  assert(targetResolved && targetResolved.card, 'Could not resolve an unmastered A1 deck card inside fr-r-a1');

  rd.inspectWord(targetResolved.token);
  const inspHtml = rendered['modal-readers-body'] || '';
  assert(inspHtml.includes('id="vv-reader-inspector"') && inspHtml.includes('+ Queue in Flashcards'), 'Word Inspector or Queue button missing');

  // 3. Queue word -> verify it floats to index 0 of Flashcards Due queue with FROM READER badge, then pops on rate()
  rd.queueCardForFlashcards(targetResolved.card);
  assert(rd.isQueued(targetResolved.card.id), 'Card not added to VV.state.readerQueue');

  VV.flashcardsApp.filter = 'due';
  await VV.flashcardsApp.open();
  assert(VV.flashcardsApp.queue[0].id === targetResolved.card.id, 'Queued reader card did not float to index 0 of Flashcards queue!');
  assert((rendered['view-flashcards'] || '').includes('FROM READER'), 'FROM READER badge missing on prioritized card');

  VV.flashcardsApp.rate('good');
  assert(!rd.isQueued(targetResolved.card.id), 'Rated card was not popped from VV.state.readerQueue');

  // 4. Pass comprehension quiz -> marks passage done & awards +25 XP
  const xpBefore = Number(VV.state.xp || 0);
  rd.quizAnswers = { 0: p0.quiz[0].ans, 1: p0.quiz[1].ans };
  rd.submitQuiz();
  assert(rd.getCompletedCount('fr') === 1 && Number(VV.state.xp) === xpBefore + 25, 'Comprehension quiz completion/XP failed');

  // 5. Home Hub renders i+1 Micro-Readers button with 1/6 completion badge
  VV.injectHomeBeginnerHub();
  const hubHtml = homePrepended[homePrepended.length - 1].innerHTML;
  assert(hubHtml.includes('vv-btn-home-readers') && hubHtml.includes('(1/6)'), 'Home Hub missing i+1 Micro-Readers (1/6) button');

  console.log(`[PASS] Batch 9C QA PASSED: 18 passages verified, A1 coverage=${statsA1.pct}% (${statsA1.badge.label}), Word Inspector queued "${targetResolved.card.word}" to #1 in Flashcards, Quiz +25 XP verified!`);
  process.exit(0);
})().catch((e) => { console.error(e); process.exit(1); });
'''


def verify_all():
    for rel in ("sw.js", "js/state.js", "js/retention-engine.js", "js/active-drills.js", "js/graded-readers.js", "js/app-core.js", "js/app-exams.js"):
        res = subprocess.run(["node", "--check", str(ROOT / rel)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Syntax FAIL in {rel}:\n{res.stderr}")
        print(f"[PASS] node --check {rel}")

    ut = subprocess.run(["node", "-e", E2E_9C_JS], capture_output=True, text=True)
    if ut.stdout:
        print(ut.stdout.strip())
    if ut.returncode != 0:
        raise RuntimeError(f"Batch 9C E2E failed:\n{ut.stderr}")


def main():
    write_readers_js_and_css()
    patch_app_core()
    wire_index_and_sw()
    verify_all()
    print(f"\n=== BATCH 9C COMPLETE — VERIFIED & READY ({CACHE_TAG}) ===")


if __name__ == "__main__":
    main()