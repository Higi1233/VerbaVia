/* VerbaVia Batch 14B: Complete Spanish Structural Grammar Curriculum (16 Lessons · DELE A1 – C2) */
(function () {
  const VV = (window.VV = window.VV || {});
  VV.GRAMMAR_PRO_DATA = VV.GRAMMAR_PRO_DATA || {};

  VV.GRAMMAR_PRO_DATA.es = {
    title: "Spanish Structural Grammar Reference (DELE A1 – C2)",
    lessons: [
      {
        id: "es-gender-articles",
        level: "A1",
        category: "Nouns & Determiners",
        title: "1. Gender Rules, Stressed A-, Contractions & Apocopation",
        summary: "Predict Spanish noun gender beyond -o/-a, avoid Greek -ma and stressed a- traps, and master contractions and shortened adjectives.",
        rules: [
          { tag: "Core Pattern", rule: "Nouns ending in -o, -or, -aje, -án, days, rivers, and oceans are mostly masculine (el); -a, -ción, -sión, -dad, -tad, -tud, -umbre, -ez are feminine (la).", ex: "el viaje, el lunes, la ciudad, la decisión, la costumbre", en: "the trip, Monday, the city, the decision, the custom" },
          { tag: "Greek -ma Trap", rule: "Greek-origin words ending in -ma, -pa, -ta are MASCULINE: el problema, el sistema, el tema, el programa, el idioma, el clima, el mapa, el planeta.", ex: "Este idioma tiene un sistema muy lógico y ningún problema grave.", en: "This language has a very logical system and no serious problem." },
          { tag: "Key Exceptions", rule: "High-frequency reversals: la mano, la foto, la moto, la radio (fem.); el día, el sofá, el tranvía (masc.).", ex: "Hoy hace un día precioso; saca una foto con la mano firme.", en: "Today is a lovely day; take a photo with a steady hand." },
          { tag: "Stressed A- Rule", rule: "Feminine singular nouns starting with stressed a-/ha- take 'el/un' to avoid hiatus, yet REMAIN FEMININE for adjectives and plurals!", ex: "el agua fría, el águila blanca, el área metropolitana → las aguas frías", en: "cold water, the white eagle, the metro area → cold waters" },
          { tag: "Gender = Meaning", rule: "Several nouns change meaning by gender: el capital (money) vs. la capital (city); el orden (neatness) vs. la orden (command); el frente (front) vs. la frente (forehead); el coma vs. la coma.", ex: "El banco busca capital nuevo en la capital del país.", en: "The bank seeks new capital in the country's capital." },
          { tag: "2 Contractions", rule: "Spanish has ONLY two mandatory contractions: a + el → al, de + el → del (never contract if 'El' is part of a proper name like El Salvador).", ex: "Voy al mercado y vuelvo del parque a las seis.", en: "I go to the market and return from the park at six." },
          { tag: "Apocopation (-o)", rule: "bueno, malo, alguno, ninguno, primero, tercero drop -o before MASCULINE SINGULAR nouns (buen, mal, algún, ningún, primer, tercer).", ex: "Es un buen momento para dar el primer paso sin ningún miedo.", en: "It is a good moment to take the first step without any fear." },
          { tag: "Gran / Cien / Cualquier", rule: "'grande → gran' before ANY singular noun (m/f); 'ciento → cien' before any noun; 'cualquiera → cualquier' before any singular noun.", ex: "Es una gran oportunidad para cualquier estudiante.", en: "It is a great opportunity for any student." },
          { tag: "Plural Rules", rule: "Vowel → +s (casas); consonant → +es (ciudades); -z → -ces (lápiz→lápices); drop accent when syllable stress stays regular (avión→aviones, joven→jóvenes adds accent!).", ex: "Los aviones salen puntuales y los jóvenes leen en la sala.", en: "The planes depart on time and the young people read in the lounge." },
          { tag: "Article Omission", rule: "Omit un/una before unmodified professions, nationalities, and religions after 'ser' (add un/una ONLY when modified by an adjective!).", ex: "Mi hermana es arquitecta — es una arquitecta muy creativa.", en: "My sister is an architect — she is a very creative architect." }
        ],
        headers: ["Trap Word", "Article & Gender", "Agreement Example"],
        rows: [
          ["problema / sistema / idioma", "el (Masculine — Greek -ma)", "un problema complejo"],
          ["agua / área / aula / hambre", "el sg. / las pl. (Feminine!)", "el agua fría / las aulas llenas"],
          ["mano / foto / moto / radio", "la (Feminine despite -o)", "la mano derecha / la foto antigua"],
          ["día / mapa / planeta / sofá", "el (Masculine despite -a)", "todo el día / el mapa europeo"],
          ["bueno / primero / grande", "buen / primer (m sg) · gran (m/f sg)", "un buen libro / una gran ciudad"]
        ],
        traps: [
          "Never say 'el agua frío' — 'agua' is feminine even though it uses 'el', so always write 'el agua fría' and 'mucha agua'.",
          "Never say 'la problema' or 'una idioma' — Greek -ma nouns are masculine ('el problema', 'un idioma').",
          "Remember accent marks on 'algún' and 'ningún' when they shorten before a masculine singular noun."
        ],
        checks: [
          { q: "Complete: 'En verano siempre llevo ___ botella con ___ agua ___.'", opts: ["una / el / frío", "una / el / fría", "una / la / fría"], ans: "una / el / fría", why: "Stressed 'a-' takes 'el' in singular, but the noun remains feminine ('fría')." },
          { q: "Complete: 'Mi primo es ___ médico y vive en ___ gran piso.'", opts: ["un / un", "(no article) / un", "un / una"], ans: "(no article) / un", why: "Omit 'un' before an unmodified profession after 'ser'; 'grande' shortens to 'gran' before singular nouns." }
        ]
      },
      {
        id: "es-ser-estar-hay",
        level: "A1",
        category: "Core Verbs",
        title: "2. Ser vs. Estar vs. Hay & Meaning-Shifting Adjectives",
        summary: "Separate identity and events (ser) from states and locations (estar) and unspecified existence (hay), plus master high-yield adjective shifts.",
        rules: [
          { tag: "SER (Identity)", rule: "Use SER for permanent/defining traits, nationality, profession, material (de madera), possession (es de Ana), dates, and clock time.", ex: "Son las tres; mi colega es ingeniera y es de Valencia.", en: "It is three o'clock; my colleague is an engineer and is from Valencia." },
          { tag: "SER (Events!)", rule: "CRITICAL TRAP: Use SER (not estar!) for the LOCATION and time of scheduled EVENTS (concerts, meetings, weddings, classes).", ex: "La reunión es en la sala cuatro y el concierto es en el parque.", en: "The meeting is in room four and the concert is in the park." },
          { tag: "ESTAR (Location)", rule: "Use ESTAR for the physical location of ALL people, buildings, cities, and objects — even permanent ones like mountains or capitals!", ex: "Madrid está en el centro de España y el museo está cerca del metro.", en: "Madrid is in the center of Spain and the museum is near the metro." },
          { tag: "ESTAR (States)", rule: "Use ESTAR for emotions, health, temporary conditions, marital status, results of actions (está roto/cerrado), and the progressive (estoy leyendo).", ex: "Hoy estoy muy contento, aunque la oficina está cerrada.", en: "Today I am very happy, although the office is closed." },
          { tag: "Estar Muerto", rule: "Even though death is permanent, Spanish treats 'muerto' (and 'vivo') as a state resulting from change → ALWAYS 'estar muerto / vivo'!", ex: "El personaje está vivo al final de la novela.", en: "The character is alive at the end of the novel." },
          { tag: "Adjective Shifts", rule: "Key meaning shifts: ser listo (clever) vs. estar listo (ready); ser aburrido (boring) vs. estar aburrido (bored); ser rico (wealthy) vs. estar rico (delicious).", ex: "El libro es aburrido, así que estoy aburrido; pero la sopa está muy rica.", en: "The book is boring so I'm bored; yet the soup is delicious." },
          { tag: "More Shifts", rule: "ser seguro (safe/certain) vs. estar seguro (to be sure); ser verde (green) vs. estar verde (unripe/inexperienced); ser malo (wicked/bad) vs. estar malo (sick/spoiled).", ex: "Este barrio es seguro y estoy seguro de que te gustará.", en: "This neighborhood is safe and I'm sure you'll like it." },
          { tag: "HAY (Existence)", rule: "'Hay' (invariable for singular & plural!) introduces UNSPECIFIED existence with un/una, numbers, mucho, pocos, or bare plural nouns.", ex: "Hay un café excelente y hay muchas librerías en esta calle.", en: "There is an excellent café and there are many bookstores on this street." },
          { tag: "ESTÁ (Specific)", rule: "NEVER follow 'hay' with el/la/los/las or possessives (mi/tu) — switch to está / están!", ex: "¿Dónde está la estación? — Está enfrente del hotel.", en: "Where is the station? — It is across from the hotel." },
          { tag: "Impersonal Ser", rule: "General judgments always take 'Es + adj.' (Es importante, Es fácil, Es necesario).", ex: "Es fundamental practicar todos los días en voz alta.", en: "It is essential to practice out loud every day." }
        ],
        headers: ["Adjective", "With SER (Trait / Essence)", "With ESTAR (State / Impression)"],
        rows: [
          ["listo / lista", "clever, smart", "ready, finished"],
          ["aburrido / a", "boring", "bored"],
          ["rico / a", "wealthy, rich", "tasty, delicious"],
          ["seguro / a", "safe, reliable", "sure, certain (estar seguro de)"],
          ["malo / a", "bad, wicked, poor quality", "ill, sick, spoiled (food)"],
          ["atento / a", "polite, thoughtful", "paying attention, alert"]
        ],
        traps: [
          "Never say 'La fiesta está en mi casa' — events take SER: 'La fiesta es en mi casa' (the house itself 'está en la calle Mayor').",
          "Never say 'Hay mi teléfono en la mesa' — definite/possessive nouns require 'está': 'Mi teléfono está en la mesa'.",
          "Never say 'Barcelona es en España' — even permanent geographical locations take ESTAR: 'Barcelona está en España'."
        ],
        checks: [
          { q: "Complete: 'La conferencia ___ en el auditorio, que ___ junto a la biblioteca.'", opts: ["está / es", "es / está", "está / está"], ans: "es / está", why: "An event's venue uses SER ('es'); a physical building's location uses ESTAR ('está')." },
          { q: "Translate: 'The pasta is delicious and I am ready to order.'", opts: ["La pasta es rica y soy listo.", "La pasta está rica y estoy listo.", "La pasta está rica y soy listo."], ans: "La pasta está rica y estoy listo.", why: "Food taste uses 'estar rico' and being ready uses 'estar listo'." }
        ]
      },
      {
        id: "es-present-gustar",
        level: "A1",
        category: "Verbs & Objects",
        title: "3. Present Tense, Stem-Changers, Gustar-Verbs & Personal A",
        summary: "Conjugate regular, boot stem-changing, and -go verbs, build backward gustar-constructions smoothly, and apply the personal 'a' accurately.",
        rules: [
          { tag: "3 Conjugations", rule: "-ar (-o, -as, -a, -amos, -áis, -an); -er (-o, -es, -e, -emos, -éis, -en); -ir (-o, -es, -e, -imos, -ís, -en).", ex: "Hablo español, como fruta y vivo cerca del centro.", en: "I speak Spanish, eat fruit, and live near downtown." },
          { tag: "Boot Stem-Changers", rule: "Stressed stems shift in yo/tú/él/ellos (NOT nosotros/vosotros): e→ie (pensar→pienso), o→ue (poder→puedo), e→i (pedir→pido), u→ue (jugar→juego).", ex: "Yo puedo ir hoy, pero nosotros podemos quedar mañana.", en: "I can go today, but we can meet tomorrow." },
          { tag: "Yo -go Verbs", rule: "Key verbs add -g- ONLY in the yo form: tener (tengo), venir (vengo), poner (pongo), salir (salgo), hacer (hago), decir (digo), traer (traigo), oír (oigo).", ex: "Salgo de casa a las ocho y pongo la radio en el coche.", en: "I leave home at eight and turn on the radio in the car." },
          { tag: "Tener Idioms", rule: "Spanish uses 'tener' (not estar/ser) for age, hunger, thirst, cold, heat, sleepiness, fear, hurry, luck, and being right.", ex: "Tengo veintidós años, tengo hambre y tienes toda la razón.", en: "I am 22 years old, I am hungry, and you are completely right." },
          { tag: "Gustar Logic", rule: "With gustar, encantar, interesar, importar, doler, faltar, parecer, the THING liked is the grammatical SUBJECT — match singular (gusta) vs. plural (gustan)!", ex: "Me gusta el café, pero me gustan mucho más los libros de historia.", en: "I like coffee, yet I like history books much more." },
          { tag: "Gustar + Infinitives", rule: "One or MORE infinitives after gustar ALWAYS keep the singular 3rd-person verb (gusta, NEVER gustan)!", ex: "Nos gusta viajar, leer y cocinar los fines de semana.", en: "We like traveling, reading, and cooking on weekends." },
          { tag: "A mí me / A ella le", rule: "Optional emphasis/clarifier 'a + person' NEVER replaces the mandatory indirect pronoun (me, te, le, nos, os, les).", ex: "A Ana le encanta la música clásica, y a nosotros nos interesa el cine.", en: "Ana loves classical music, and cinema interests us." },
          { tag: "Personal A", rule: "ALWAYS insert 'a' directly before a specific human (or beloved pet) direct object.", ex: "Llamo a mi madre cada domingo y conozco a todos mis vecinos.", en: "I call my mother every Sunday and know all my neighbors." },
          { tag: "No Personal A", rule: "OMIT personal 'a' after 'tener' (Tengo dos hermanos) and before unspecified/hypothetical people (Busco un traductor = any translator).", ex: "Tengo un primo en Bilbao; busco un médico bilingüe.", en: "I have a cousin in Bilbao; I'm looking for a bilingual doctor." },
          { tag: "Saber vs Conocer", rule: "Saber (sé) = facts, clauses, and learned skills (+ infinitive); Conocer (conozco) = people (+ personal a), places, and familiarity with things.", ex: "Sé hablar francés y conozco bien a tu profesor.", en: "I know how to speak French and I know your teacher well." }
        ],
        headers: ["Gustar-Type Verb", "Singular / Infinitive", "Plural Subject", "Meaning"],
        rows: [
          ["gustar / encantar", "Me gusta viajar.", "Me encantan las montañas.", "to like / to love"],
          ["doler (o→ue)", "Me duele la cabeza.", "Me duelen los pies.", "to hurt / ache"],
          ["importar / interesar", "No me importa esperar.", "Me interesan los datos.", "to matter / to interest"],
          ["faltar / hacer falta", "Nos falta tiempo.", "Me hacen falta dos libros.", "to lack / to need"],
          ["quedar", "Solo queda un billete.", "Nos quedan tres días.", "to remain / be left"],
          ["parecer", "Me parece una buena idea.", "Me parecen precios justos.", "to seem / think"]
        ],
        traps: [
          "Never say 'Yo gusto el café' or 'Me gustan leer y escribir' — say 'Me gusta el café' and 'Me gusta leer y escribir'.",
          "Never drop the indirect pronoun when using 'A mí': say 'A mí me interesa', NEVER 'A mí interesa'.",
          "Never add personal 'a' after 'tener': say 'Tengo dos hermanas', NOT 'Tengo a dos hermanas'."
        ],
        checks: [
          { q: "Complete: 'A mis amigos ___ nadar y correr por la mañana.'", opts: ["les gustan", "les gusta", "se gusta"], ans: "les gusta", why: "Even multiple infinitives take the singular 3rd-person form ('gusta')." },
          { q: "Choose the correct sentence:", opts: ["Visito mi abuela cada sábado.", "Visito a mi abuela cada sábado.", "Tengo a dos hermanos mayores."], ans: "Visito a mi abuela cada sábado.", why: "A specific person as direct object requires personal 'a' (except after 'tener')." }
        ]
      },
      {
        id: "es-pronouns-negation",
        level: "A2",
        category: "Pronouns & Negation",
        title: "4. Object Pronouns (RID, Le→Se, Attachment) & Double Negation",
        summary: "Combine reflexive, indirect, and direct object pronouns cleanly, attach them in the right positions, and build natural Spanish negatives.",
        rules: [
          { tag: "Direct Objects", rule: "me, te, lo/la, nos, os, los/las replace direct objects (what/whom directly receives the verb).", ex: "¿Compraste el pan? — Sí, lo compré en la esquina.", en: "Did you buy the bread? — Yes, I bought it on the corner." },
          { tag: "Indirect Objects", rule: "me, te, le, nos, os, les replace 'to/for whom' — frequently doubled even when the person is named!", ex: "Le envié el informe a la directora esta mañana.", en: "I sent the report to the director this morning." },
          { tag: "RID Order", rule: "When stacking two pronouns, ALWAYS follow Reflexive → Indirect → Direct (RID).", ex: "Me lo explicó dos veces; te las devuelvo mañana.", en: "He explained it to me twice; I'll return them to you tomorrow." },
          { tag: "Le / Les → Se", rule: "GOLDEN RULE: Whenever 'le' or 'les' meets 'lo/la/los/las', change le/les to 'se' (clarify with 'a él/ella/ellos' if ambiguous).", ex: "Se lo di a ellos ayer (NEVER 'le lo' or 'les lo'!).", en: "I gave it to them yesterday." },
          { tag: "Pre-Verb Placement", rule: "Place pronouns directly BEFORE any conjugated verb (including negative commands!).", ex: "No me lo digas todavía; ya te lo contaré luego.", en: "Don't tell me yet; I'll tell you later." },
          { tag: "Attachment & Accents", rule: "Attach pronouns to the END of affirmative commands (MANDATORY), infinitives, and gerunds (optional) — add a written accent if stress falls 3+ syllables from the end!", ex: "¡Dímelo ahora! / Estoy leyéndolo (= Lo estoy leyendo).", en: "Tell me it now! / I am reading it." },
          { tag: "Conmigo / Contigo", rule: "After prepositions use mí, ti, él, ella, sí — and ALWAYS fuse con + mí → conmigo, con + ti → contigo, con + sí → consigo!", ex: "¿Quieres venir conmigo al concierto? Para ti tengo una sorpresa.", en: "Do you want to come with me to the concert? For you I have a surprise." },
          { tag: "Double Negation", rule: "When a negative word (nada, nadie, nunca, jamás, tampoco, ningún) follows the verb, you MUST put 'no' before the verb!", ex: "No veo a nadie y no tengo nada pendiente hoy.", en: "I don't see anyone and I have nothing pending today." },
          { tag: "Pre-Verb Negative", rule: "When the negative word sits BEFORE the verb, OMIT 'no'!", ex: "Nadie llamó ayer y nunca llego tarde a clase.", en: "Nobody called yesterday and I never arrive late to class." },
          { tag: "Tampoco vs También", rule: "Translate 'me neither / not either' with 'tampoco' (never 'no también'!).", ex: "No me gusta el ruido. — A mí tampoco.", en: "I don't like noise. — Me neither." }
        ],
        headers: ["Person", "Direct (COD)", "Indirect (COI)", "Reflexive", "After Prep."],
        rows: [
          ["yo", "me", "me", "me", "mí (conmigo)"],
          ["tú", "te", "te", "te", "ti (contigo)"],
          ["él / ella / usted", "lo / la", "le (→ se)", "se", "él / ella / usted"],
          ["nosotros / as", "nos", "nos", "nos", "nosotros / as"],
          ["vosotros / as", "os", "os", "os", "vosotros / as"],
          ["ellos / ellas / ustedes", "los / las", "les (→ se)", "se", "ellos / ellas / ustedes"]
        ],
        traps: [
          "Never write 'le lo', 'les la', 'le los', or 'les las' — ALWAYS transform the indirect pronoun to 'se' ('se lo', 'se las').",
          "Never attach a pronoun to a NEGATIVE command ('No dímelo' is WRONG → 'No me lo digas').",
          "Never say 'con mí' or 'con ti' — always use 'conmigo' and 'contigo'."
        ],
        checks: [
          { q: "Replace both objects in 'Entregué las llaves a mis padres':", opts: ["Les las entregué.", "Se las entregué.", "Las les entregué."], ans: "Se las entregué.", why: "'Les' before 'las' always changes to 'se' → 'Se las entregué'." },
          { q: "Choose the correct negative sentence:", opts: ["No nunca como tarde.", "No veo nada en la pantalla.", "Veo nada en la pantalla."], ans: "No veo nada en la pantalla.", why: "A post-verbal negative ('nada') requires 'no' before the verb." }
        ]
      },
      {
        id: "es-past-contrast",
        level: "A2",
        category: "Past Tenses",
        title: "5. Pretérito Indefinido vs. Imperfecto",
        summary: "Narrate past stories cleanly by contrasting completed plot actions (Indefinido) with background descriptions and habits (Imperfecto), plus irregular preterite stems.",
        rules: [
          { tag: "Indefinido Regular", rule: "-ar: -é, -aste, -ó, -amos, -asteis, -aron; -er/-ir: -í, -iste, -ió, -imos, -isteis, -ieron (note accent on yo & él!).", ex: "Ayer hablé con Sara, comimos juntos y salí a las tres.", en: "Yesterday I spoke with Sara, we ate together, and I left at three." },
          { tag: "Imperfecto (Only 3 Irreg!)", rule: "-ar: -aba/-abas/-aba/-ábamos/-abais/-aban; -er/-ir: -ía/-ías/-ía/-íamos/-íais/-ían. ONLY 3 irregulars in all of Spanish: ser (era), ir (iba), ver (veía)!", ex: "De niño vivía cerca del mar e iba a la playa cada tarde.", en: "As a child I lived near the sea and used to go to the beach every afternoon." },
          { tag: "Plot vs Backdrop", rule: "Indefinido drives sequential, completed, bounded events; Imperfecto paints scenery, clock time, age, weather, emotions, and ongoing habits.", ex: "Eran las nueve, llovía fuerte y yo leía cuando sonó el timbre.", en: "It was nine, it was raining hard, and I was reading when the bell rang." },
          { tag: "No-Accent U/I/J Stems", rule: "Irregular preterites (tuv-, estuv-, pud-, pus-, sup-, hic-, vin-, quis-, dij-, traj-, conduj-) take -e, -iste, -o, -imos, -isteis, -ieron (-eron after j) with ZERO accents!", ex: "Tuve una reunión, hice el resumen y le dije la verdad.", en: "I had a meeting, made the summary, and told him the truth." },
          { tag: "Ser = Ir in Preterite", rule: "Ser and Ir share the exact same preterite: fui, fuiste, fue, fuimos, fuisteis, fueron — context tells them apart.", ex: "El viaje a Granada fue increíble; fuimos en tren de alta velocidad.", en: "The trip to Granada was incredible; we went by high-speed train." },
          { tag: "-CAR / -GAR / -ZAR", rule: "Spelling shift in YO preterite only: buscar→busqué, llegar→llegué, empezar→empecé.", ex: "Llegué temprano, busqué una mesa y empecé a estudiar.", en: "I arrived early, looked for a table, and began to study." },
          { tag: "Sandal Verbs (-ir)", rule: "-ir stem-changers shift e→i or o→u ONLY in 3rd person (él/ellos) preterite: pidió/pidieron, durmió/durmieron, sintió/sintieron.", ex: "Él pidió un té y ellos durmieron ocho horas seguidas.", en: "He ordered a tea and they slept eight hours straight." },
          { tag: "Meaning Shifts", rule: "Key verbs shift meaning by aspect: supe (found out) vs. sabía (knew); conocí (met) vs. conocía (knew); pude (managed to) vs. podía (was able); no quise (refused) vs. no quería (didn't want).", ex: "Ayer conocí a tu jefe y supe que habla alemán.", en: "Yesterday I met your boss and found out he speaks German." },
          { tag: "Bounded Spans", rule: "Even long time spans take Indefinido when viewed as a completed block (Viví en Doha veinte años).", ex: "Estudié piano durante cuatro años y luego cambié a la guitarra.", en: "I studied piano for four years and then switched to guitar." },
          { tag: "Iba a + Inf.", rule: "Imperfecto of ir + a + inf. expresses 'was going to do (unfulfilled past intention)'.", ex: "Iba a llamarte anoche, pero me quedé sin batería.", en: "I was going to call you last night, but my battery died." }
        ],
        headers: ["Aspect", "Pretérito Indefinido", "Pretérito Imperfecto"],
        rows: [
          ["Core role", "Completed actions, changes, plot sequence", "Background, age, time, weather, habits"],
          ["Time triggers", "ayer, anoche, el lunes, en 2024, de repente", "siempre, a menudo, antes, mientras, todos los días"],
          ["saber / conocer", "supe (found out) / conocí (met)", "sabía (knew) / conocía (was familiar with)"],
          ["poder / querer", "pude (managed) / no quise (refused)", "podía (was able) / no quería (didn't want)"],
          ["3rd-person -ir shift", "pidió/pidieron · durmió/durmieron", "pedía/pedían · dormía/dormían"]
        ],
        traps: [
          "Never put written accents on irregular preterite yo/él forms: write 'tuve / tuvo / hice / hizo / dije / dijo / fue' (NOT 'tuvé' or 'fué').",
          "After j-stems (decir, traer, conducir), drop the 'i' in 3rd plural: 'dijeron, trajeron, condujeron' (NEVER 'dijieron').",
          "Clock time and age in the past almost always take Imperfecto: 'Eran las diez y yo tenía veinte años'."
        ],
        checks: [
          { q: "Complete: 'Mientras nosotros ___ la cena, ___ la luz en todo el edificio.'", opts: ["preparamos / se iba", "preparábamos / se fue", "preparábamos / se iba"], ans: "preparábamos / se fue", why: "Ongoing background action (Imperfecto: preparábamos) interrupted by a sudden event (Indefinido: se fue)." },
          { q: "What does 'No quiso firmar el contrato' mean?", opts: ["He didn't want to (in general).", "He refused to sign the contract.", "He couldn't sign the contract."], ans: "He refused to sign the contract.", why: "Negative 'querer' in the Indefinido means 'refused to'." }
        ]
      },
      {
        id: "es-por-para",
        level: "A2",
        category: "Prepositions & Time",
        title: "6. Por vs. Para & Spanish Time Formulas",
        summary: "End por vs. para hesitation permanently with clear semantic rules and master hacer, desde hace, and llevar + gerundio time structures.",
        rules: [
          { tag: "PARA (Purpose)", rule: "PARA + infinitive = 'in order to' (goal/purpose).", ex: "Estudio español cada día para aprobar el DELE B2.", en: "I study Spanish every day in order to pass DELE B2." },
          { tag: "PARA (Recipient/Dest.)", rule: "Use PARA for the recipient of a gift/action, a final destination, or an employer ('work for').", ex: "Este paquete es para Marta; el tren sale para Sevilla.", en: "This package is for Marta; the train leaves for Seville." },
          { tag: "PARA (Deadline/Opin.)", rule: "Use PARA for strict deadlines ('by Friday'), personal opinions ('Para mí...'), and surprising comparisons ('Para ser niño...').", ex: "Necesito el borrador para el jueves; para mí, es la mejor opción.", en: "I need the draft by Thursday; in my opinion, it is the best option." },
          { tag: "POR (Cause/Reason)", rule: "Use POR for cause, motive, or reason ('because of / on account of / thanks for').", ex: "Gracias por tu ayuda; el vuelo se retrasó por la tormenta.", en: "Thanks for your help; the flight was delayed because of the storm." },
          { tag: "POR (Exchange/Means)", rule: "Use POR for prices/exchanges, communication/transport channels, and doing something on someone's behalf.", ex: "Pagué veinte euros por el libro y te lo mando por correo.", en: "I paid twenty euros for the book and am sending it by mail." },
          { tag: "POR (Through/Duration)", rule: "Use POR for movement through/along/around a place, approximate time/duration, and parts of the day (por la mañana).", ex: "Caminamos por el parque por dos horas por la tarde.", en: "We walked through the park for two hours in the afternoon." },
          { tag: "POR (Passive Agent)", rule: "In passive sentences, 'by + agent' is ALWAYS 'por' (never para!).", ex: "El puente fue diseñado por una arquitecta española.", en: "The bridge was designed by a Spanish architect." },
          { tag: "Hace + Time + Que", rule: "Ongoing duration: 'Hace + time + que + Present' (= Present + 'desde hace' + time). With Preterite = 'ago'!", ex: "Hace dos años que vivo aquí. / Llegué hace dos horas.", en: "I have lived here for two years. / I arrived two hours ago." },
          { tag: "Llevar + Gerundio", rule: "Native favorite for ongoing duration: 'Llevar + time + gerundio' (negation: 'llevar + time + sin + inf.').", ex: "Llevo seis meses estudiando alemán y llevo dos semanas sin faltar.", en: "I have been studying German for six months and haven't missed a day in two weeks." },
          { tag: "Por Idioms", rule: "Core fixed phrases: por fin, por supuesto, por favor, por ejemplo, por lo menos, por lo tanto, por si acaso, por suerte.", ex: "Por fin terminamos el informe; por suerte llegó a tiempo.", en: "At last we finished the report; luckily it arrived on time." }
        ],
        headers: ["Dimension", "Use POR", "Use PARA"],
        rows: [
          ["Cause vs Goal", "Reason / Motive (por la lluvia)", "Purpose (+ inf.: para aprender)"],
          ["Space", "Through / along / around (por el centro)", "Final destination (salir para Madrid)"],
          ["Time", "Duration / parts of day (por la noche)", "Deadline (para mañana a las cinco)"],
          ["People", "On behalf of / passive agent (por Ana)", "Recipient / employer (un regalo para Ana)"],
          ["Transaction", "Price / exchange (por diez euros)", "Comparison / opinion (para mí)"]
        ],
        traps: [
          "Never say 'Gracias para tu ayuda' — gratitude always refers to a cause/exchange, so ALWAYS 'Gracias por...'.",
          "Never mix 'desde hace' inside 'llevar': say 'Llevo tres años aquí', NOT 'Llevo desde hace tres años aquí'.",
          "Distinguish 'trabajo para una empresa' (employer) from 'trabajo por mi compañero' (covering his shift on his behalf)."
        ],
        checks: [
          { q: "Complete: 'El informe debe estar listo ___ el lunes, y gracias ___ revisarlo.'", opts: ["por / para", "para / por", "para / para"], ans: "para / por", why: "Deadlines take 'para'; gratitude/reason always takes 'por'." },
          { q: "Choose the natural Spanish way to say 'I have been living in Madrid for three years':", opts: ["Vivo en Madrid para tres años.", "Llevo tres años viviendo en Madrid.", "Estoy viviendo en Madrid por tres años."], ans: "Llevo tres años viviendo en Madrid.", why: "'Llevar + time + gerundio' (or 'Vivo... desde hace tres años') expresses ongoing duration." }
        ]
      },
      {
        id: "es-future-cond-imp",
        level: "B1",
        category: "Verbs & Moods",
        title: "7. Future, Conditional (Including Conjecture) & Imperatives",
        summary: "Master the 12 shared irregular Future/Conditional stems, use both tenses for native probability, and build all affirmative and negative commands.",
        rules: [
          { tag: "Future Regular", rule: "Attach -é, -ás, -á, -emos, -éis, -án directly to the ENTIRE infinitive (same endings for -ar, -er, -ir!).", ex: "Mañana hablaré con el cliente y terminaremos el plan.", en: "Tomorrow I will speak with the client and we will finish the plan." },
          { tag: "Conditional Regular", rule: "Attach -ía, -ías, -ía, -íamos, -íais, -ían to the ENTIRE infinitive.", ex: "Me gustaría vivir un año en Barcelona y aprender catalán.", en: "I would like to live a year in Barcelona and learn Catalan." },
          { tag: "12 Shared Irregulars", rule: "Future & Conditional share the EXACT SAME 12 irregular stems: cabr-, habr-, podr-, querr-, sabr-, pondr-, saldr-, tendr-, valdr-, vendr-, dir-, har-.", ex: "Tendremos tiempo, saldremos temprano y te diré todo.", en: "We will have time, leave early, and I'll tell you everything." },
          { tag: "Future Conjecture", rule: "Spanish uses Future Simple to wonder/guess about the PRESENT ('I wonder where... / must be...').", ex: "¿Dónde estará Luis ahora? Estará todavía en la oficina.", en: "Where could Luis be right now? He must still be at the office." },
          { tag: "Conditional Conjecture", rule: "Spanish uses Conditional to estimate or guess about the PAST ('it was probably / must have been').", ex: "Serían las diez de la noche cuando terminó el partido.", en: "It must have been around ten at night when the match ended." },
          { tag: "Tú Affirmative", rule: "Use the 3rd-person singular present (habla, come, escribe) — plus 8 iconic irregulars: ven, di, sal, haz, ten, ve, pon, sé!", ex: "Ven aquí, haz la maleta y pon el pasaporte encima.", en: "Come here, pack the suitcase, and put the passport on top." },
          { tag: "ALL Negative Commands", rule: "EVERY negative command (tú, usted, nosotros, vosotros, ustedes) uses the PRESENT SUBJUNCTIVE — pronouns stay BEFORE the verb!", ex: "No vengas tarde, no digas nada y no te preocupes.", en: "Don't come late, don't say anything, and don't worry." },
          { tag: "Usted / Ustedes Imp.", rule: "Both affirmative and negative Usted/Ustedes commands use the Present Subjunctive (Hable, Coma, Vaya, Diga).", ex: "Firme aquí, por favor, y no olvide su copia.", en: "Sign here, please, and don't forget your copy." },
          { tag: "Nosotros ('Let's')", rule: "Use 1st-plural Present Subjunctive (Hablemos, Empecemos) — EXCEPT affirmative 'ir': '¡Vamos!' (drop -s before -nos: '¡Sentémonos!').", ex: "Empecemos puntuales y sentémonos cerca de la ventana.", en: "Let's start on time and let's sit near the window." },
          { tag: "Vosotros Aff.", rule: "Replace the final -r of ANY infinitive with -d (hablad, comed, id) — zero irregulars! Drop -d before -os: '¡Sentaos!' (except '¡Idos!').", ex: "Escuchad con atención y abrid el libro en la página diez.", en: "Listen carefully and open the book to page ten." }
        ],
        headers: ["Infinitive", "Future / Cond. Stem", "Tú Aff. Imp.", "Tú Neg. Imp.", "Usted Imp."],
        rows: [
          ["hablar / comer", "hablar- / comer-", "habla / come", "no hables / no comas", "hable / coma"],
          ["hacer / decir", "har- / dir-", "haz / di", "no hagas / no digas", "haga / diga"],
          ["tener / venir", "tendr- / vendr-", "ten / ven", "no tengas / no vengas", "tenga / venga"],
          ["poner / salir", "pondr- / saldr-", "pon / sal", "no pongas / no salgas", "ponga / salga"],
          ["ir / ser", "ir- / ser-", "ve / sé", "no vayas / no seas", "vaya / sea"],
          ["poder / saber", "podr- / sabr-", "— / sabe", "— / no sepas", "— / sepa"]
        ],
        traps: [
          "Never use the affirmative tú form for a negative command ('No haz eso' or 'No ven' is ALWAYS wrong → 'No hagas eso', 'No vengas').",
          "Remember affirmative 'ir' for nosotros is '¡Vamos!', while negative is '¡No vayamos!'.",
          "When attaching pronouns to affirmative commands, add an accent mark: 'dime' (2 syl., no accent) → 'dímelo' (3 syl., accent on í)."
        ],
        checks: [
          { q: "Choose the correct negative tú command for 'Don't leave yet!':", opts: ["No sal todavía.", "No sales todavía.", "No salgas todavía."], ans: "No salgas todavía.", why: "All negative commands use the Present Subjunctive ('salgas')." },
          { q: "What does '¿Qué hora será?' naturally mean?", opts: ["What time will it be tomorrow?", "I wonder what time it is right now.", "What time was it yesterday?"], ans: "I wonder what time it is right now.", why: "Future Simple frequently expresses present conjecture or wondering in Spanish." }
        ]
      },
      {
        id: "es-subjunctive-basics",
        level: "B1",
        category: "Subjunctive Mood",
        title: "8. Present Subjunctive: Formation (DISHES) & Noun Clauses",
        summary: "Form the Present Subjunctive reliably from the yo-present stem, memorize the 6 DISHES irregulars, and master every WEIRDO noun-clause trigger.",
        rules: [
          { tag: "3-Step Formation", rule: "Take YO present indicative → drop -o → add OPPOSITE endings: -ar gets -e/-es/-e/-emos/-éis/-en; -er/-ir gets -a/-as/-a/-amos/-áis/-an!", ex: "tengo → tenga; hablo → hable; conozco → conozca; pido → pida.", en: "All yo-irregulars carry straight into all 6 subjunctive forms!" },
          { tag: "6 DISHES Irregulars", rule: "Only 6 verbs don't follow the yo-stem rule: Dar (dé), Ir (vaya), Ser (sea), Haber (haya), Estar (esté), Saber (sepa).", ex: "Espero que haya tiempo, que estés bien y que todo sea un éxito.", en: "I hope there is time, that you are well, and that everything is a success." },
          { tag: "Spell & Stem Shifts", rule: "-car/-gar/-zar shift in ALL 6 forms (busque, llegue, empiece); -ir stem-changers also shift in nosotros/vosotros (durmamos, sintamos, pidamos).", ex: "Es importante que lleguemos temprano y que durmamos bien.", en: "It is important that we arrive early and sleep well." },
          { tag: "2-Subject Requirement", rule: "Subjunctive noun clauses need TWO DIFFERENT subjects + 'que'. Same subject? Drop 'que' and use an INFINITIVE!", ex: "Quiero venir (same) vs. Quiero que vengas (different subjects).", en: "I want to come vs. I want you to come." },
          { tag: "Wishes & Advice", rule: "querer, esperar, preferir, desear, pedir, recomendar, aconsejar, sugerir, prohibir, exigir + que → ALWAYS Subjunctive.", ex: "Te recomiendo que escuches la radio española diez minutos al día.", en: "I recommend that you listen to Spanish radio ten minutes a day." },
          { tag: "Emotion & Reaction", rule: "alegrarse de, temer, sentir, lamentar, sorprender, encantar, molestar, dar miedo + que → Subjunctive (even for real facts!).", ex: "Me alegro mucho de que hayas conseguido esa beca.", en: "I am very glad that you got that scholarship." },
          { tag: "Impersonal Judgment", rule: "Es importante / necesario / posible / probable / mejor / una lástima / raro + que → Subjunctive (vs. Es verdad/cierto/evidente/obvio que → Indicative!).", ex: "Es evidente que trabaja duro, pero es posible que necesite ayuda.", en: "It is obvious he works hard, yet it is possible he needs help." },
          { tag: "Doubt vs Belief", rule: "dudar que, negar que, no creer que, no pensar que → Subjunctive; creer que, pensar que, estar seguro de que, no dudar que → Indicative!", ex: "Creo que tiene razón, pero no creo que venga hoy.", en: "I think he is right, but I don't think he's coming today." },
          { tag: "Ojalá (que)", rule: "'Ojalá (que)' ('hopefully / I wish') ALWAYS triggers the Subjunctive (Present for possible future, Imperfect for unlikely/contrary wishes).", ex: "¡Ojalá haga buen tiempo el sábado para la excursión!", en: "Hopefully the weather is nice on Saturday for the trip!" },
          { tag: "Quizás / Tal vez", rule: "Before the verb, 'quizás / tal vez / acaso' can take Subjunctive (more doubt) or Indicative; 'a lo mejor' ALWAYS takes Indicative!", ex: "Quizás lleguen tarde, pero a lo mejor llegan puntuales.", en: "Perhaps they'll arrive late, yet maybe they'll arrive on time." }
        ],
        headers: ["Trigger Category", "Triggers Subjunctive", "Keeps Indicative"],
        rows: [
          ["Will & Influence", "querer que, pedir que, recomendar que", "Same subject → Infinitive (Quiero ir)"],
          ["Emotion", "alegrarse de que, sentir que, temer que", "— (Emotion + que always takes Subj.)"],
          ["Certainty vs Doubt", "dudar que, no creer que, no pensar que", "creer que, pensar que, no dudar que"],
          ["Impersonal", "es posible / probable / necesario / mejor que", "es verdad / cierto / obvio / evidente que"],
          ["Probability Adverbs", "quizás, tal vez, puede que (always Subj.)", "a lo mejor, seguramente (always Ind.)"]
        ],
        traps: [
          "Unlike French ('espérer que' = Ind.), Spanish 'esperar que' ALWAYS takes the Subjunctive: 'Espero que tengas buen viaje'.",
          "'No dudar que' expresses certainty, so it takes Indicative: 'No dudo que es verdad'.",
          "'A lo mejor' NEVER takes Subjunctive ('A lo mejor venga' is WRONG → 'A lo mejor viene')."
        ],
        checks: [
          { q: "Complete: 'Es evidente que él ___ mucho, pero no creo que ___ hoy.'", opts: ["sabe / venga", "sepa / viene", "sabe / viene"], ans: "sabe / venga", why: "'Es evidente que' (certainty) takes Indicative ('sabe'); 'no creo que' (doubt) takes Subjunctive ('venga')." },
          { q: "Complete: 'Ojalá que todos ___ descansar bien este fin de semana.'", opts: ["pueden", "puedan", "podamos"], ans: "puedan", why: "'Ojalá' always triggers the Subjunctive; 'todos' takes 3rd-person plural 'puedan'." }
        ]
      },
      {
        id: "es-subjunctive-adv-rel",
        level: "B1",
        category: "Subjunctive Mood",
        title: "9. Subjunctive in Time, Adverbial (ESCAPA) & Relative Clauses",
        summary: "Know instantly when cuando, hasta que, para que, sin que, and relative 'que' clauses flip between Indicative (known/habitual) and Subjunctive (future/unknown).",
        rules: [
          { tag: "ESCAPA (Always Subj.)", rule: "ALWAYS Subjunctive after: En caso de que, Sin que, Con tal de que, Antes de que, Para que, A menos que (different subjects).", ex: "Te lo explico despacio para que no tengas dudas antes de que empiece el examen.", en: "I'm explaining slowly so you have no doubts before the exam begins." },
          { tag: "Same-Subject Drop", rule: "With same subject, drop 'que' and use infinitive after: para, sin, antes de, en caso de, con tal de!", ex: "Salió sin decir nada antes de terminar la reunión.", en: "He left without saying anything before finishing the meeting." },
          { tag: "Future Time = Subj.", rule: "CRITICAL RULE: 'cuando, hasta que, en cuanto, tan pronto como, así que, después de que' take SUBJUNCTIVE when referring to a FUTURE/pending action!", ex: "Llámame en cuanto llegues al aeropuerto y hablamos cuando tengas tiempo.", en: "Call me as soon as you arrive at the airport and we'll talk when you have time." },
          { tag: "Past/Habit Time = Ind.", rule: "Those EXACT SAME time conjunctions take INDICATIVE for completed past events or regular present habits!", ex: "Cuando llego a casa, preparo té. / Cuando llegué ayer, ya era tarde.", en: "When I get home, I make tea. / When I arrived yesterday, it was already late." },
          { tag: "Known Antecedent = Ind.", rule: "In relative clauses, use INDICATIVE when referring to a specific, known person or thing that definitely exists.", ex: "Conozco a un abogado que habla cuatro idiomas.", en: "I know a lawyer who speaks four languages." },
          { tag: "Unknown Antecedent = Subj.", rule: "Use SUBJUNCTIVE when seeking a hypothetical, unspecified, or wished-for noun ('any ... who').", ex: "Busco un piso que tenga buena luz y esté cerca del metro.", en: "I'm looking for an apartment that has good light and is near the metro." },
          { tag: "Negated Antecedent", rule: "Relative clauses after 'no hay nadie que, no conozco ningún... que, no hay nada que' ALWAYS take Subjunctive!", ex: "No hay ningún libro que explique este tema con tanta claridad.", en: "There is no book that explains this topic so clearly." },
          { tag: "Personal A Clue", rule: "Watch the double clue: 'Busco a un médico que habla inglés' (specific known doctor) vs. 'Busco un médico que hable inglés' (any English-speaking doctor).", ex: "Necesitamos un candidato que domine Excel y sepa francés.", en: "We need a candidate who masters Excel and knows French." },
          { tag: "Donde / Como / Quien", rule: "Known place/manner → Indicative; unspecified/future ('wherever/however/whoever') → Subjunctive.", ex: "Iremos adonde tú quieras y lo haremos como prefieras.", en: "We will go wherever you want and do it however you prefer." },
          { tag: "Aunque Split", rule: "'Aunque + Indicative' concedes a known fact; 'aunque + Subjunctive' introduces a hypothetical ('even if') or dismissed fact.", ex: "Aunque hace frío, salgo (fact) vs. Aunque haga frío mañana, saldré (hypothetical).", en: "Although it's cold I'm going out vs. Even if it's cold tomorrow I'll go out." }
        ],
        headers: ["Clause Type", "Indicative (Real / Known / Habit)", "Subjunctive (Future / Unknown / ESCAPA)"],
        rows: [
          ["Time (cuando / en cuanto / hasta que)", "Cuando tengo tiempo, leo. (habit)", "Cuando tenga tiempo, leeré. (future!)"],
          ["ESCAPA (para que / sin que / antes de que)", "— (Never Indicative)", "Habla claro para que te entiendan."],
          ["Relative (Specific vs Seeking)", "Tengo un coche que gasta poco.", "Busco un coche que gaste poco."],
          ["Negated Relative", "— (Never Indicative)", "No hay nadie aquí que sepa la clave."],
          ["Concession (aunque)", "Aunque llueve, caminamos.", "Aunque llueva mañana, caminaremos."]
        ],
        traps: [
          "Never use Future Simple after 'cuando' for future actions ('Cuando llegaré' is WRONG — Spanish uses Present Subjunctive: 'Cuando llegue', unlike French!).",
          "Always include 'que' when connecting two clauses with para/antes de/sin ('antes de que llegues', NOT 'antes que llegues' in formal exams).",
          "After 'no hay nadie que / nada que', always use Subjunctive ('No hay nada que podamos hacer')."
        ],
        checks: [
          { q: "Complete: 'Te enviaré el archivo en cuanto ___ la revisión.'", opts: ["termino", "terminaré", "termine"], ans: "termine", why: "Pending future actions after 'en cuanto' always require Present Subjunctive." },
          { q: "Complete: 'No conocemos ningún restaurante por aquí que ___ después de medianoche.'", opts: ["abre", "abra", "abrirá"], ans: "abra", why: "A negated antecedent ('ningún restaurante') always triggers Subjunctive." }
        ]
      },
      {
        id: "es-perfect-periphrasis",
        level: "B1",
        category: "Aspect & Periphrasis",
        title: "10. Compound Tenses & High-Yield Verbal Periphrases",
        summary: "Master Pretérito Perfecto, Pluscuamperfecto, and the 12 verbal periphrases (acabar de, volver a, dejar de, ponerse a, seguir + gerundio) that make Spanish sound genuinely native.",
        rules: [
          { tag: "Haber Only!", rule: "Unlike French and German, Spanish forms ALL compound tenses exclusively with 'haber' + invariable masculine singular past participle!", ex: "Ellas han llegado temprano y hemos visto toda la exposición.", en: "They arrived early and we saw the whole exhibition." },
          { tag: "11 Irregular Participles", rule: "Memorize: abierto, cubierto, dicho, escrito, hecho, muerto, puesto, resuelto, roto, visto, vuelto (and compounds: devuelto, descubierto, propuesto).", ex: "Hemos resuelto el error y te he devuelto el cuaderno.", en: "We have solved the error and I have returned the notebook to you." },
          { tag: "Perfecto vs Indefinido", rule: "In Spain, Pretérito Perfecto pairs with unfinished time frames (hoy, esta semana, este año, ya, todavía no); Indefinido pairs with finished past (ayer, anoche, en 2024).", ex: "Esta semana he entrenado tres veces; ayer corrí diez kilómetros.", en: "This week I have trained three times; yesterday I ran ten kilometers." },
          { tag: "Pluscuamperfecto", rule: "había + past participle = 'had already done' before another past moment.", ex: "Cuando llegué a la oficina, el equipo ya había cerrado la presentación.", en: "When I reached the office, the team had already finalized the presentation." },
          { tag: "Acabar de + Inf.", rule: "Present: 'have just done'; Imperfect ('acababa de'): 'had just done'.", ex: "Acabo de enviar la solicitud y acababa de recibir tu correo.", en: "I have just sent the application and had just received your email." },
          { tag: "Volver a + Inf.", rule: "The natural Spanish way to say 'to do something AGAIN' (far more idiomatic than 'otra vez'!).", ex: "Si no lo entiendes a la primera, vuelve a escuchar el audio.", en: "If you don't understand it the first time, listen to the audio again." },
          { tag: "Dejar de + Inf.", rule: "Means 'to stop / quit doing something' (compare: 'parar de' for brief pauses like rain).", ex: "Dejó de fumar hace cinco años y nunca volvió a empezar.", en: "He quit smoking five years ago and never started again." },
          { tag: "Ponerse a / Echarse a", rule: "'Ponerse a + inf.' = to start doing (deliberately); 'echarse a + inf.' = to burst out (reír, llorar, correr).", ex: "Nos pusimos a trabajar en silencio y al final se echó a reír.", en: "We got down to work in silence and at the end she burst out laughing." },
          { tag: "Seguir / Continuar + Ger.", rule: "Expresses 'to keep on / still be doing' (negation: 'seguir sin + inf.' = still haven't done).", ex: "Sigo practicando francés a diario, pero sigo sin visitar Lyon.", en: "I keep practicing French daily, yet I still haven't visited Lyon." },
          { tag: "Soler + Inf.", rule: "'Soler (o→ue) + inf.' expresses 'usually / tend to' (Present) or 'used to' (Imperfecto: solía).", ex: "Suelo levantarme a las seis y antes solía nadar los martes.", en: "I usually get up at six and previously used to swim on Tuesdays." }
        ],
        headers: ["Periphrasis", "Meaning", "Natural Example"],
        rows: [
          ["acabar de + inf.", "to have just done", "Acabamos de terminar la auditoría."],
          ["volver a + inf.", "to do again", "Volvió a leer el contrato con calma."],
          ["dejar de + inf.", "to quit / stop doing", "Nunca dejes de hacer preguntas."],
          ["ponerse a + inf.", "to begin / get down to", "Se puso a llover al salir del metro."],
          ["seguir + gerundio", "to keep on / still be doing", "Seguimos mejorando la plataforma."],
          ["llegar a + inf.", "to manage to / end up", "Llegó a hablar cuatro idiomas con soltura."]
        ],
        traps: [
          "Never agree the past participle after 'haber' ('Las cartas que he escritas' is ALWAYS wrong → 'Las cartas que he escrito').",
          "Never insert words between 'haber' and the participle ('He ya comido' is WRONG → 'Ya he comido').",
          "Never use 'acabar de' in the Preterite for 'just did' — use Present ('acabo de') for now and Imperfect ('acababa de') for 'had just'."
        ],
        checks: [
          { q: "Translate idiomatically: 'Read the paragraph again before answering.'", opts: ["Lee de nuevo otra vez el párrafo.", "Vuelve a leer el párrafo antes de responder.", "Regresa a leer el párrafo antes de responder."], ans: "Vuelve a leer el párrafo antes de responder.", why: "'Volver a + infinitive' is the standard idiomatic way to express repeating an action." },
          { q: "Complete: '¿Ya ___ las facturas que te envié?'", opts: ["has revisadas", "has revisado", "estás revisado"], ans: "has revisado", why: "Compound tenses always use 'haber' + invariable masculine singular participle." }
        ]
      },
      {
        id: "es-se-uses",
        level: "B2",
        category: "Pronouns & Voice",
        title: "11. Mastering All 7 Uses of 'Se' in Spanish",
        summary: "Decode every appearance of 'se' — from reflexive, reciprocal, and le→se to passive se, impersonal se, accidental se me, and aspectual consumption verbs.",
        rules: [
          { tag: "1. Reflexive Se", rule: "Subject performs the action on itself (lavarse, levantarse, ducharse, vestirse).", ex: "Elena se levanta a las seis y se prepara rápidamente.", en: "Elena gets up at six and gets ready quickly." },
          { tag: "2. Reciprocal Se", rule: "Plural subjects act on 'each other' (nos vemos, se abrazan, se escriben — add 'mutuamente / el uno al otro' if needed).", ex: "Nos conocemos desde la universidad y nos ayudamos siempre.", en: "We have known each other since university and always help one another." },
          { tag: "3. Spurious Se (le→se)", rule: "Replaces 'le/les' before 'lo/la/los/las' to prevent awkward double-L sounds.", ex: "¿Le diste el mensaje a Juan? — Sí, ya se lo di.", en: "Did you give Juan the message? — Yes, I already gave it to him." },
          { tag: "4. Pasiva Refleja", rule: "'Se + 3rd-person verb' AGREES in number with the passive noun subject (singular vs. plural!) — the #1 way Spanish avoids clunky passives.", ex: "Aquí se habla español. / En esta tienda se venden libros usados.", en: "Spanish is spoken here. / Used books are sold in this shop." },
          { tag: "5. Impersonal Se", rule: "'Se + 3rd-person SINGULAR verb ONLY' when there is no noun subject or with a human direct object preceded by 'a'!", ex: "Se vive muy bien en esta ciudad. / Se busca a los testigos.", en: "One lives very well in this city. / Witnesses are being sought." },
          { tag: "6. Accidental Se", rule: "'Se + IOP (me/te/le/nos/os/les) + verb' (verb agrees with the OBJECT!) frames accidents as unplanned ('escaped me').", ex: "Se me olvidaron las llaves y se le cayó el vaso.", en: "I forgot my keys (they slipped my mind) and he dropped the glass." },
          { tag: "7. Aspectual / Meaning", rule: "Adding 'se' shifts nuance to completion/consumption (comerse toda la pizza, beberse un café) or changes meaning (ir=go vs. irse=leave; dormir=sleep vs. dormirse=fall asleep; llevar=carry vs. llevarse=take away).", ex: "Se comió toda la tarta, se durmió en el sofá y luego se fue temprano.", en: "He ate up the whole cake, fell asleep on the couch, and then left early." },
          { tag: "Pronominal Emotions", rule: "Many change-of-emotion verbs are pronominal: alegrarse, preocuparse, enfadarse, aburrirse, ponerse nervioso, darse cuenta de.", ex: "No te preocupes si cometes un error; enseguida te darás cuenta.", en: "Don't worry if you make a mistake; you'll realize right away." },
          { tag: "Passive Se Agreement", rule: "Quick test: if you can ask 'WHAT is sold/spoken/built?', match the verb to that noun (se construyó un puente / se construyeron dos puentes).", ex: "Se necesitan voluntarios con experiencia para el festival.", en: "Volunteers with experience are needed for the festival." },
          { tag: "No Agent in Pasiva Ref.", rule: "In standard Spanish, avoid adding 'por + agent' to pasiva refleja — if you must name who did it, use active voice or 'ser + participle'.", ex: "El informe se publicó ayer (no agent) vs. El banco publicó el informe ayer.", en: "The report was published yesterday vs. The bank published the report yesterday." }
        ],
        headers: ["Type of 'Se'", "Verb Agreement", "Example"],
        rows: [
          ["Pasiva refleja", "Agrees with thing (sg/pl)", "Se alquila piso / Se alquilan pisos."],
          ["Impersonal se", "ALWAYS 3rd-person singular", "Aquí se trabaja con tranquilidad."],
          ["Accidental se + IOP", "Agrees with item dropped/forgotten", "Se me olvidó la cita / Se me olvidaron las gafas."],
          ["Spurious se (le→se)", "Agrees with speaker/subject", "Se lo expliqué ayer por teléfono."],
          ["Meaning shift", "Matches subject", "Dormir (sleep) vs. Dormirse (fall asleep); Ir vs. Irse."]
        ],
        traps: [
          "In Accidental Se, NEVER conjugate the verb for 'yo': say 'Se me olvidaron las llaves' (plural agrees with 'las llaves'), NOT 'Se me olvidé'.",
          "Distinguish 'Se venden coches' (pasiva refleja, plural noun) from 'Se ayuda a los estudiantes' (impersonal + personal 'a' → ALWAYS singular 'ayuda'!).",
          "Never say 'Me comí' with no quantity — aspectual 'comerse' needs a specific/bounded amount ('Me comí dos manzanas')."
        ],
        checks: [
          { q: "Translate idiomatically: 'I accidentally broke my glasses.'", opts: ["Rompí a mí las gafas.", "Se me rompieron las gafas.", "Se me rompió las gafas."], ans: "Se me rompieron las gafas.", why: "Accidental 'se me' conjugates the verb to agree with plural 'las gafas' ('rompieron')." },
          { q: "Choose the grammatically correct sign:", opts: ["Se vende frutas frescas.", "Se venden frutas frescas.", "Se venden a los turistas."], ans: "Se venden frutas frescas.", why: "Pasiva refleja agrees in number with its plural noun subject ('frutas frescas')." }
        ]
      },
      {
        id: "es-imp-subj-si",
        level: "B2",
        category: "Hypotheticals",
        title: "12. Imperfect & Pluperfect Subjunctive, Si-Clauses & Como Si",
        summary: "Form Imperfect and Pluperfect Subjunctive with zero exceptions, deploy all three si-clause patterns, and master 'como si' and polite 'quisiera'.",
        rules: [
          { tag: "Zero-Exception Stem", rule: "Take 3rd-person PLURAL preterite (hablaron, tuvieron, fueron, dijeron) → drop -ron → add -ra/-ras/-ra/-ramos/-rais/-ran (or -se/-ses/-se/-semos/-seis/-sen)!", ex: "tuvieron → tuviera; fueron → fuera; pidieron → pidiera; dijeron → dijera.", en: "Works on 100% of Spanish verbs with ZERO irregulars!" },
          { tag: "Nosotros Accent", rule: "ALWAYS put a written accent on the vowel right before -ramos / -semos (habláramos, tuviéramos, fuéramos, pidiéramos).", ex: "Ojalá tuviéramos más días libres para visitar el norte.", en: "I wish we had more free days to visit the north." },
          { tag: "Si Type 1 (Likely)", rule: "Si + Present Indicative → Present, Future, or Imperative (NEVER Present Subjunctive after 'si'!).", ex: "Si terminas pronto esta tarde, iremos juntos al cine.", en: "If you finish early this afternoon, we'll go to the movies together." },
          { tag: "Si Type 2 (Unreal Now)", rule: "Si + Imperfect Subjunctive → Conditional Simple (hypothetical/contrary-to-fact present or future).", ex: "Si viviera en Madrid, iría al Museo del Prado cada mes.", en: "If I lived in Madrid, I would go to the Prado Museum every month." },
          { tag: "Si Type 3 (Unreal Past)", rule: "Si + Pluperfect Subjunctive (hubiera + p.p.) → Conditional Perfect (habría + p.p.) or Pluperfect Subjunctive.", ex: "Si hubiéramos reservado antes, habríamos pagado la mitad.", en: "If we had booked earlier, we would have paid half." },
          { tag: "Mixed Si-Clause", rule: "Past cause with present result: Si + Pluperfect Subjunctive → Conditional Simple.", ex: "Si hubieras dormido mejor anoche, hoy no estarías tan cansado.", en: "If you had slept better last night, you wouldn't be so tired today." },
          { tag: "Como Si (Always Past Subj.)", rule: "'Como si' ('as if') ALWAYS governs Imperfect or Pluperfect Subjunctive — even when the main clause is Present!", ex: "Habla de finanzas como si llevara veinte años en el sector.", en: "He talks about finance as if he had twenty years in the industry." },
          { tag: "Past Trigger Sequence", rule: "When a WEIRDO trigger sits in the past (quería, pedí, dudaba, era importante) or Conditional (me gustaría), the subordinate clause shifts to Imperfect Subjunctive!", ex: "Me gustaría que vinieras; el jefe nos pidió que revisáramos los datos.", en: "I would like you to come; the boss asked us to review the data." },
          { tag: "Polite Softeners", rule: "Use 'quisiera' (I would like), 'pudiera' (could), and 'debiera' (ought to) for extra-polite formal requests.", ex: "Quisiera reservar una mesa tranquila para dos personas a las nueve.", en: "I would like to reserve a quiet table for two at nine." },
          { tag: "Ojalá + Past Subj.", rule: "'Ojalá + Imperfect Subj.' = present unlikely wish; 'Ojalá + Pluperfect Subj.' = past regret ('If only I had...').", ex: "¡Ojalá hubiera empezado a estudiar idiomas antes!", en: "If only I had started studying languages earlier!" }
        ],
        headers: ["Si-Clause Type", "Si-Clause", "Main Clause", "Example"],
        rows: [
          ["Type 1 (Real)", "Present Indicative", "Future / Present / Imp.", "Si estudias, aprobarás."],
          ["Type 2 (Unreal Now)", "Imperfect Subjunctive", "Conditional Simple", "Si tuviera tiempo, viajaría más."],
          ["Type 3 (Unreal Past)", "Pluperfect Subjunctive", "Cond. Perfect / Plup. Subj.", "Si hubiera ido, lo habría visto."],
          ["Mixed (Past → Now)", "Pluperfect Subjunctive", "Conditional Simple", "Si lo hubieras sabido, estarías aquí."],
          ["Como si (As if)", "como si + Imp. / Plup. Subj.", "Any tense", "Actúa como si no pasara nada."]
        ],
        traps: [
          "ABSOLUTE RULE: Never put Present Subjunctive or Conditional directly after hypothetical 'si' ('Si tenga tiempo' and 'Si tendría tiempo' are ALWAYS wrong!).",
          "Never forget the accent on the nosotros Imperfect Subjunctive form: 'habláramos', 'supiéramos', 'estuviéramos'.",
          "Never use Present Indicative after 'como si': say 'Me mira como si no me conociera' (NOT 'como si no me conoce')."
        ],
        checks: [
          { q: "Complete: 'Si yo ___ su número, la ___ ahora mismo.'", opts: ["tendría / llamara", "tuviera / llamaría", "tenga / llamaré"], ans: "tuviera / llamaría", why: "Type 2 hypothetical si-clauses take Imperfect Subjunctive ('tuviera') + Conditional ('llamaría')." },
          { q: "Complete: 'Gasta dinero como si ___ millonario.'", opts: ["es", "sea", "fuera"], ans: "fuera", why: "'Como si' always governs the Imperfect or Pluperfect Subjunctive ('fuera')." }
        ]
      },
      {
        id: "es-relatives-neuter-lo",
        level: "B2",
        category: "Clauses & Precision",
        title: "13. Relative Pronouns (Que, Quien, El Cual, Cuyo) & Neuter Lo",
        summary: "Link complex clauses precisely with prepositional relatives and possessive cuyo, and unlock Spanish's uniquely expressive neuter 'lo' phrases.",
        rules: [
          { tag: "Que (Default)", rule: "Workhorse relative for people and things as subject or object — NEVER omitted in Spanish!", ex: "El informe que redactamos ayer ya está en manos del comité.", en: "The report (that) we drafted yesterday is already in the committee's hands." },
          { tag: "Prep + El/La Que", rule: "After prepositions (en, con, de, a, para, sin, sobre), use 'el/la/los/las que' (or formal 'el/la cual') matching the noun's gender & number!", ex: "La ciudad en la que crecí y los proyectos con los que colaboro.", en: "The city in which I grew up and the projects with which I collaborate." },
          { tag: "Quien / Quienes", rule: "Use 'quien(es)' ONLY for people: (1) after prepositions (la colega con quien trabajo), (2) non-restrictive clauses between commas, or (3) 'he/she who' with no antecedent.", ex: "Quien practica todos los días nota el progreso en pocas semanas.", en: "Whoever practices every day notices progress in a few weeks." },
          { tag: "El / La Cual", rule: "Mandatory/preferred after multi-syllable or compound prepositions (durante, mediante, según, cerca de, a través de) and to disambiguate distant antecedents.", ex: "El puente cerca del cual vivimos fue restaurado el año pasado.", en: "The bridge near which we live was restored last year." },
          { tag: "Cuyo ('Whose')", rule: "'cuyo / cuya / cuyos / cuyas' agrees in gender & number with the OWNED noun right after it — NEVER with the owner!", ex: "La escritora cuyos libros leo y el autor cuya novela ganó el premio.", en: "The female writer whose books I read and the male author whose novel won the prize." },
          { tag: "Lo Que / Lo Cual", rule: "'Lo que' = 'what / that which' (no noun antecedent); 'lo cual' (or 'lo que' after comma) refers back to an ENTIRE preceding clause.", ex: "Lo que más valoro es la claridad. Llegaron puntuales, lo cual me sorprendió.", en: "What I value most is clarity. They arrived on time, which surprised me." },
          { tag: "Lo + Masc. Sg. Adj.", rule: "'lo + masculine singular adjective' turns qualities into abstract nouns ('the important thing', 'the best part').", ex: "Lo difícil no es empezar, sino mantener la constancia.", en: "The hard part isn't starting, but keeping consistency." },
          { tag: "Lo + Adj./Adv. + Que", rule: "Expresses degree ('how + adj./adv.'); the adjective MUST agree with the noun it describes!", ex: "No imaginas lo rápida que fue la respuesta y lo bien que salió todo.", en: "You can't imagine how fast the reply was and how well everything went." },
          { tag: "Lo de + Noun/Inf.", rule: "Versatile conversational shorthand meaning 'the matter / story / business about...'.", ex: "Ya hemos resuelto lo de la factura y lo de los billetes.", en: "We have already sorted out the invoice matter and the ticket issue." },
          { tag: "Donde / Adonde", rule: "Use 'donde' for static places ('where') and 'adonde / a donde' for movement toward a destination.", ex: "El pueblo adonde vamos este verano está rodeado de montañas.", en: "The village where we're going this summer is surrounded by mountains." }
        ],
        headers: ["Relative", "Refers To", "Key Grammar Rule", "Example"],
        rows: [
          ["que", "People & things", "Never omitted; default after short preps for things", "El libro que buscas está aquí."],
          ["quien / quienes", "People ONLY", "After preps, in comma clauses, or 'whoever'", "La persona con quien hablé."],
          ["el / la / los / las que", "People & things", "Agrees with antecedent; standard after preps", "La sala en la que estudiamos."],
          ["el / la / los / las cual(es)", "People & things", "Formal; required after compound preps (cerca de)", "El parque cerca del cual vivo."],
          ["cuyo / a / os / as", "Possession ('whose')", "Agrees with the FOLLOWING possessed noun", "Un país cuya cultura admiro."],
          ["lo que / lo cual", "Whole idea / clause", "Neuter (no gender); 'what / which'", "No escuchó, lo cual complicó todo."]
        ],
        traps: [
          "Never say 'la autora cuya libro' — 'cuyo' agrees with 'libro' (masculine singular): 'la autora cuyo libro'.",
          "Never say 'la mujer que hablé con' — Spanish NEVER strands prepositions at the end! Say 'la mujer con quien / con la que hablé'.",
          "In 'lo + adj. + que', remember agreement: 'Me sorprende lo caras que están las viviendas' (NOT 'lo caro')."
        ],
        checks: [
          { q: "Complete: 'Entrevistamos al director ___ películas han ganado tres premios.'", opts: ["cuyo", "cuyas", "de quien"], ans: "cuyas", why: "'Cuyo' agrees with the possessed noun right after it ('películas' = feminine plural → 'cuyas')." },
          { q: "Complete: 'Me impresiona ___ ___ que aprendes idiomas nuevos.'", opts: ["lo / rápido", "el / rápido", "lo / rápidas"], ans: "lo / rápido", why: "'Lo + adverb + que' expresses degree ('how fast'); adverbs stay invariable ('rápido')." }
        ]
      },
      {
        id: "es-passive-participles",
        level: "B2",
        category: "Voice & Participles",
        title: "14. Ser vs. Estar + Participle, Quedar States & Absolute Clauses",
        summary: "Separate action passives (ser) from resulting states (estar/quedar/resultar) and build concise B2/C1 participle clauses.",
        rules: [
          { tag: "Action Passive (Ser)", rule: "'Ser (any tense) + past participle (agrees in gender & number!) + por + agent' describes the ACTION happening.", ex: "Las propuestas fueron evaluadas por un jurado independiente.", en: "The proposals were evaluated by an independent jury." },
          { tag: "State Result (Estar)", rule: "'Estar + past participle (agrees!)' describes the RESULTING STATE after an action has already taken place (no 'por + agent'!).", ex: "El contrato ya está firmado y todas las puertas están cerradas.", en: "The contract is already signed and all the doors are closed." },
          { tag: "Key Contrast", rule: "'La ventana fue rota por el viento' (action of breaking) vs. 'La ventana está rota' (currently broken state).", ex: "La biblioteca fue inaugurada en 1995 y hoy está abierta hasta las diez.", en: "The library was inaugurated in 1995 and today is open until ten." },
          { tag: "Native Preference", rule: "In everyday Spanish, prefer Pasiva Refleja ('Se firmó el acuerdo') or 3rd-plural active ('Me robaron la bici') over heavy 'ser' passives.", ex: "En esta fábrica se producen componentes solares de alta eficiencia.", en: "High-efficiency solar components are produced in this factory." },
          { tag: "Quedar + Participle", rule: "'Quedar(se) + participle' highlights the lasting end-state resulting from an action or event.", ex: "Tras la reunión quedaron resueltas todas las dudas técnicas.", en: "After the meeting all technical doubts were left resolved." },
          { tag: "Resultar + Participle", rule: "'Resultar + participle' is formal press Spanish for 'to turn out / end up being' (often with injuries or outcomes).", ex: "Nadie resultó herido y la campaña resultó premiada.", en: "Nobody was injured and the campaign ended up winning an award." },
          { tag: "Llevar + Participle", rule: "'Llevar + participle (agrees with direct object!)' expresses accumulated completed progress so far.", ex: "Ya llevo leídos cuatro capítulos y llevo estudiadas cien tarjetas.", en: "I already have four chapters read and a hundred cards studied so far." },
          { tag: "Tener + Participle", rule: "'Tener + participle (agrees with object!)' emphasizes a completed, prepared state in hand.", ex: "Ya tengo preparadas todas las diapositivas para el lunes.", en: "I already have all the slides prepared for Monday." },
          { tag: "Absolute Participle", rule: "Start a formal B2/C1 sentence with 'Participle (agrees!) + Noun' meaning 'Once X was done...'.", ex: "Terminada la auditoría, el equipo presentó sus conclusiones.", en: "Once the audit was finished, the team presented its conclusions." },
          { tag: "Dual Participles", rule: "A few verbs have regular participles for 'haber' and irregular adjectival ones: freír (he freído / patatas fritas), imprimir (impreso), proveer (provisto), despertar (despierto).", ex: "El documento está impreso y el niño ya está despierto.", en: "The document is printed and the child is already awake." }
        ],
        headers: ["Auxiliary + Participle", "Agreement?", "Exact Nuance", "Example"],
        rows: [
          ["haber + p.p.", "NO (invariable -o)", "Active compound tense", "Hemos cerrado las cuentas."],
          ["ser + p.p. (+ por)", "YES (gender/number)", "Action passive (event)", "Las cuentas fueron cerradas por el equipo."],
          ["estar + p.p.", "YES (gender/number)", "Resulting state (now)", "Las cuentas ya están cerradas."],
          ["quedar + p.p.", "YES (gender/number)", "End-state outcome", "Las dudas quedaron aclaradas."],
          ["llevar + p.p.", "YES (with object)", "Accumulated progress", "Llevo hechas treinta páginas."]
        ],
        traps: [
          "Never confuse 'haber' (invariable participle) with 'tener/llevar' (participle AGREES with the object: 'Llevo escritas diez cartas').",
          "Never use 'estar + participle' with 'por + agent' for an event ('La novela está escrita por Cervantes en 1605' is WRONG → 'fue escrita').",
          "Remember 'abrir → abierto' and 'escribir → escrito' agree in gender/number as adjectives: 'las ventanas abiertas'."
        ],
        checks: [
          { q: "Complete: 'El museo ___ construido en 1997, pero hoy ___ cerrado por reformas.'", opts: ["estuvo / es", "fue / está", "fue / es"], ans: "fue / está", why: "The historical action takes 'ser' ('fue'); the current state takes 'estar' ('está')." },
          { q: "Complete: 'Esta semana ya llevo ___ más de doscientas palabras nuevas.'", opts: ["repasado", "repasadas", "repasados"], ans: "repasadas", why: "'Llevar + participle' agrees with the feminine plural direct object ('palabras')." }
        ]
      },
      {
        id: "es-discourse-concession",
        level: "C1",
        category: "Discourse & Logic",
        title: "15. C1 Discourse Connectors, Sino vs. Pero & Strong Concession",
        summary: "Write persuasive DELE B2/C1/C2 essays with exact contrast, cause, consequence, and concession markers that command indicative vs. subjunctive cleanly.",
        rules: [
          { tag: "Pero vs Sino", rule: "Use 'pero' to add contrast; use 'sino' ('but rather') AFTER a negation to directly replace the negated element — add 'que' before a conjugated verb ('sino que')!", ex: "No vive en Lima, sino en Cuzco. No solo trabaja, sino que también investiga.", en: "He doesn't live in Lima, but rather in Cusco. He not only works, but also does research." },
          { tag: "Cause Connectors", rule: "porque (neutral), ya que / puesto que (known/formal cause), dado que (given that), como (ALWAYS opens the sentence!), debido a / a causa de (+ noun).", ex: "Como los datos eran concluyentes, aprobamos la inversión de inmediato.", en: "Since the data was conclusive, we approved the investment immediately." },
          { tag: "Consequence", rule: "por lo tanto, por consiguiente, así que, de modo que, en consecuencia, de ahí que (+ SUBJUNCTIVE!).", ex: "La demanda creció con fuerza; de ahí que hayamos ampliado la planta.", en: "Demand grew strongly; hence we expanded the plant." },
          { tag: "Contrast / Counter", rule: "sin embargo, no obstante, en cambio (direct comparison), por el contrario, mientras que (whereas), ahora bien (now then / however).", ex: "El coche resulta cómodo; en cambio, el tren ahorra tiempo y emisiones.", en: "The car is comfortable; on the other hand, the train saves time and emissions." },
          { tag: "A pesar de (que)", rule: "'a pesar de + noun/infinitive' OR 'a pesar de que + Indicative (fact) / Subjunctive (hypothetical)'.", ex: "A pesar de los obstáculos, cumplió el plazo; a pesar de que llueva, saldremos.", en: "Despite the obstacles he met the deadline; even if it rains we'll go out." },
          { tag: "Por más / mucho que", rule: "'Por más / mucho que + Subjunctive' (future/hypothetical) or Indicative (repeated fact) = 'no matter how much'.", ex: "Por mucho que insistas, no cambiaré los criterios de evaluación.", en: "No matter how much you insist, I won't change the grading criteria." },
          { tag: "Por + Adj. + Que", rule: "'Por + adjective/adverb + que + SUBJUNCTIVE' = 'however + adj.' ('Por difícil que parezca...').", ex: "Por compleja que sea la norma, un buen ejemplo la aclara al instante.", en: "However complex the rule may be, a good example clarifies it instantly." },
          { tag: "Aun Cuando / Si Bien", rule: "'Si bien + Indicative' ('while it is true that...') is prime C1 academic prose; 'aun cuando' behaves like formal 'aunque'.", ex: "Si bien el presupuesto es limitado, el impacto social será notable.", en: "While it is true that the budget is limited, the social impact will be notable." },
          { tag: "Structuring Essay", rule: "Opening: en primer lugar, ante todo; Adding: asimismo, además, es más; Clarifying: es decir, conviene señalar que; Closing: en definitiva, en síntesis.", ex: "Asimismo, conviene señalar que la medida reduce los costes operativos.", en: "Likewise, it is worth pointing out that the measure lowers operating costs." },
          { tag: "No Sea Que", rule: "'No sea que + Subjunctive' = 'lest / just in case something bad happens' (C1/C2 idiomatic polish).", ex: "Guarda una copia en la nube, no sea que falle el disco duro.", en: "Save a copy in the cloud, lest the hard drive fail." }
        ],
        headers: ["Logic", "+ Noun / Infinitive", "+ Indicative Clause", "+ Subjunctive Clause"],
        rows: [
          ["Cause", "debido a, a causa de, gracias a", "porque, ya que, puesto que, como", "no porque (not because)"],
          ["Consequence", "—", "por lo tanto, por consiguiente, así que", "de ahí que (always Subj.!)"],
          ["Concession", "a pesar de, pese a", "si bien, aunque (fact), a pesar de que (fact)", "aunque (hyp.), por + adj. + que, aun cuando"],
          ["Contrast", "a diferencia de, frente a", "sin embargo, no obstante, en cambio, sino que", "—"],
          ["Condition", "de + inf. (De saberlo...)", "si + pres., siempre y cuando (no -> Subj.)", "con tal de que, siempre que, a menos que"]
        ],
        traps: [
          "Never forget 'que' when 'sino' precedes a conjugated verb: 'No solo lee, sino que escribe' (NOT 'sino escribe').",
          "'De ahí que' ALWAYS triggers the Subjunctive ('de ahí que sea necesario', NOT 'de ahí que es necesario').",
          "'Si bien' ALWAYS takes the Indicative, even though it expresses concession ('Si bien es caro, dura décadas')."
        ],
        checks: [
          { q: "Complete: 'El candidato no solo habla inglés, ___ domina el alemán y el francés.'", opts: ["pero", "sino", "sino que"], ans: "sino que", why: "Before a conjugated verb ('domina'), 'sino' must expand to 'sino que'." },
          { q: "Complete: 'Los datos eran incompletos; de ahí que ___ repetir la prueba.'", opts: ["debemos", "debamos", "deberemos"], ans: "debamos", why: "'De ahí que' always governs the Subjunctive mood." }
        ]
      },
      {
        id: "es-c2-mastery",
        level: "C2",
        category: "Style & Mastery",
        title: "16. Estilo Indirecto, Reduplicatives, Deber (de) & Dequeísmo",
        summary: "Perfect DELE C2 precision: tense backshifting in reported speech, reduplicative subjunctives, subtle modal contrasts, and error-free que vs. de que.",
        rules: [
          { tag: "Backshift Map", rule: "After a past reporting verb (dijo, explicó, preguntó que...): Present → Imperfecto; Indefinido/Perfecto → Pluscuamperfecto; Future → Conditional; Pres. Subj. → Imp. Subj.", ex: "Me aseguró que enviaría el informe y que ya había hablado con el equipo.", en: "He assured me he would send the report and had already spoken with the team." },
          { tag: "Indirect Commands", rule: "Direct imperatives convert to 'que + Imperfect Subjunctive' in past reported speech!", ex: "«Llévalo mañana» → Me dijo que lo llevara al día siguiente.", en: "'Bring it tomorrow' → He told me to bring it the next day." },
          { tag: "No Backshift", rule: "After Present/Perfect reporting verbs (Dice que... / Ha dicho que...), keep original tenses unchanged; universal truths may also stay Present.", ex: "Ha dicho que vendrá mañana en cuanto termine la clase.", en: "She has said she will come tomorrow as soon as she finishes class." },
          { tag: "Reduplicative Subj.", rule: "Subjunctive + lo que + Subjunctive expresses absolute concession ('no matter what / whatever'): pase lo que pase, diga lo que diga, cueste lo que cueste, sea como sea.", ex: "Pase lo que pase, entregaremos el proyecto con la máxima calidad.", en: "Come what may, we will deliver the project at top quality." },
          { tag: "Deber vs Deber de", rule: "'Deber + infinitive' = obligation ('must / ought to'); 'deber de + infinitive' = strong deduction/probability ('must be / probably').", ex: "Debes descansar hoy; además, debe de haber mucho tráfico a esta hora.", en: "You must rest today; besides, there must be heavy traffic at this hour." },
          { tag: "Dequeísmo Error", rule: "NEVER insert an ungrammatical 'de' before 'que' after verbs that take a direct object: pensar que, creer que, decir que, opinar que, resultar que, parecer que!", ex: "Creo que es una gran idea (NEVER 'Creo de que...').", en: "I think it is a great idea." },
          { tag: "Queísmo Error", rule: "DO NOT drop a required 'de' before 'que' when the verb/noun/adj. genuinely governs 'de': darse cuenta de que, acordarse de que, estar seguro de que, a pesar de que, el hecho de que!", ex: "Me di cuenta de que faltaba una firma y estoy seguro de que llegará hoy.", en: "I realized a signature was missing and I am sure it will arrive today." },
          { tag: "The 'ESO' Test", rule: "Instant test for de que vs. que: replace the whole clause with 'ESO'! If you say 'Creo ESO' → use 'que'; if you say 'Me alegro DE ESO' → use 'de que'!", ex: "Estoy convencido DE ESO → Estoy convencido de que funcionará.", en: "I am convinced OF THAT → I am convinced that it will work." },
          { tag: "Cleft Emphasis", rule: "Highlight focus with 'ser + lo que / quien / donde / cuando' (matching tense of main verb!).", ex: "Fue en Salamanca donde aprendió a redactar con tanta precisión.", en: "It was in Salamanca where he learned to write with such precision." },
          { tag: "El Hecho de Que", rule: "'El hecho de que' ('the fact that') opens C2 analytical sentences — takes Subjunctive when evaluating/foregrounding, Indicative when strictly asserting new info.", ex: "El hecho de que domines tres lenguas te diferencia de inmediato.", en: "The fact that you master three languages sets you apart immediately." }
        ],
        headers: ["Structure / Test", "Correct C2 Usage", "Common Error to Eliminate"],
        rows: [
          ["Estilo indirecto (Imp.)", "Me pidió que revisara los números.", "Me pidió que reviso los números."],
          ["Deber vs Deber de", "Debe de estar lloviendo (probability).", "Confusing obligation with deduction."],
          ["Dequeísmo (ESO test)", "Pienso que vendrá (Pienso ESO).", "Pienso de que vendrá."],
          ["Queísmo (DE ESO test)", "Se dio cuenta de que era tarde.", "Se dio cuenta que era tarde."],
          ["Reduplicative Subj.", "Digan lo que digan, seguiremos.", "Dicen lo que dicen, seguiremos."]
        ],
        traps: [
          "Use the 'ESO' test every time you hesitate between 'que' and 'de que': 'Me alegro DE ESO' → 'de que'; 'Opino ESO' → 'que'.",
          "Remember 'entonces' and time shifts in past reported speech: hoy→ese día, ayer→el día anterior, mañana→al día siguiente.",
          "In reduplicatives, BOTH verbs must be in the Subjunctive: 'vaya adonde vaya', 'haga lo que haga', 'sea quien sea'."
        ],
        checks: [
          { q: "Apply the 'ESO' test and pick the strictly correct C2 sentence:", opts: ["Opino de que debemos ampliar el plazo.", "Estoy seguro que aprobarás sin problemas.", "Me di cuenta de que el total no cuadraba."], ans: "Me di cuenta de que el total no cuadraba.", why: "'Darse cuenta de algo' requires 'de que'; 'opinar' rejects 'de', and 'estar seguro de' requires 'de'." },
          { q: "Convert to past reported speech: Ana me dijo: «Tráeme el informe mañana».", opts: ["Ana me dijo que le traiga el informe mañana.", "Ana me dijo que le trajera el informe al día siguiente.", "Ana me dijo que le trajo el informe al día siguiente."], ans: "Ana me dijo que le trajera el informe al día siguiente.", why: "Imperatives backshift to Imperfect Subjunctive ('trajera'), and 'mañana' becomes 'al día siguiente'." }
        ]
      }
    ]
  };
})();
