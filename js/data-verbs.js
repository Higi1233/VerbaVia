/* VerbaVia v3.0 - Phase 4: 30 Multi-Tense Verbs & Conjugation Drill Studio */
(function (global) {
  'use strict';

  const VV = (global.VV = global.VV || {});

  VV.VERBS_DATA = {
    fr: {
      pronouns: ['je', 'tu', 'il/elle', 'nous', 'vous', 'ils/elles'],
      tenses: [
        { id: 'present', label: 'Pr\u00e9sent' },
        { id: 'passe_compose', label: 'Pass\u00e9 Compos\u00e9' },
        { id: 'imparfait', label: 'Imparfait' },
        { id: 'futur', label: 'Futur Simple' },
        { id: 'conditionnel', label: 'Conditionnel' },
        { id: 'subjonctif', label: 'Subjonctif Pr\u00e9sent' }
      ],
      verbs: [
        {
          id: 'fr-etre', inf: '\u00eatre', en: 'to be', level: 'A1',
          trap: 'Subjonctif drops -i- in nous/vous: soyons, soyez.',
          forms: {
            present: ['suis', 'es', 'est', 'sommes', '\u00eates', 'sont'],
            passe_compose: ['ai \u00e9t\u00e9', 'as \u00e9t\u00e9', 'a \u00e9t\u00e9', 'avons \u00e9t\u00e9', 'avez \u00e9t\u00e9', 'ont \u00e9t\u00e9'],
            imparfait: ['\u00e9tais', '\u00e9tais', '\u00e9tait', '\u00e9tions', '\u00e9tiez', '\u00e9taient'],
            futur: ['serai', 'seras', 'sera', 'serons', 'serez', 'seront'],
            conditionnel: ['serais', 'serais', 'serait', 'serions', 'seriez', 'seraient'],
            subjonctif: ['sois', 'sois', 'soit', 'soyons', 'soyez', 'soient']
          }
        },
        {
          id: 'fr-avoir', inf: 'avoir', en: 'to have', level: 'A1',
          trap: 'Subjonctif 3rd sg is "ait" (no -e) and 3rd pl is "aient".',
          forms: {
            present: ['ai', 'as', 'a', 'avons', 'avez', 'ont'],
            passe_compose: ['ai eu', 'as eu', 'a eu', 'avons eu', 'avez eu', 'ont eu'],
            imparfait: ['avais', 'avais', 'avait', 'avions', 'aviez', 'avaient'],
            futur: ['aurai', 'auras', 'aura', 'aurons', 'aurez', 'auront'],
            conditionnel: ['aurais', 'aurais', 'aurait', 'aurions', 'auriez', 'auraient'],
            subjonctif: ['aie', 'aies', 'ait', 'ayons', 'ayez', 'aient']
          }
        },
        {
          id: 'fr-aller', inf: 'aller', en: 'to go', level: 'A1',
          trap: 'Takes "\u00eatre" in Pass\u00e9 Compos\u00e9; Futur stem is ir-; Subjonctif stem is aill-/all-.',
          forms: {
            present: ['vais', 'vas', 'va', 'allons', 'allez', 'vont'],
            passe_compose: ['suis all\u00e9', 'es all\u00e9', 'est all\u00e9', 'sommes all\u00e9s', '\u00eates all\u00e9s', 'sont all\u00e9s'],
            imparfait: ['allais', 'allais', 'allait', 'allions', 'alliez', 'allaient'],
            futur: ['irai', 'iras', 'ira', 'irons', 'irez', 'iront'],
            conditionnel: ['irais', 'irais', 'irait', 'irions', 'iriez', 'iraient'],
            subjonctif: ['aille', 'ailles', 'aille', 'allions', 'alliez', 'aillent']
          }
        },
        {
          id: 'fr-faire', inf: 'faire', en: 'to do, to make', level: 'A1',
          trap: 'Present vous is "faites" (never "faisez"); Subjonctif uses fass- throughout.',
          forms: {
            present: ['fais', 'fais', 'fait', 'faisons', 'faites', 'font'],
            passe_compose: ['ai fait', 'as fait', 'a fait', 'avons fait', 'avez fait', 'ont fait'],
            imparfait: ['faisais', 'faisais', 'faisait', 'faisions', 'faisiez', 'faisaient'],
            futur: ['ferai', 'feras', 'fera', 'ferons', 'ferez', 'feront'],
            conditionnel: ['ferais', 'ferais', 'ferait', 'ferions', 'feriez', 'feraient'],
            subjonctif: ['fasse', 'fasses', 'fasse', 'fassions', 'fassiez', 'fassent']
          }
        },
        {
          id: 'fr-pouvoir', inf: 'pouvoir', en: 'to be able to, can', level: 'A2',
          trap: 'Double -rr- in Futur/Conditionnel (pourrai); Subjonctif stem is puiss-.',
          forms: {
            present: ['peux', 'peux', 'peut', 'pouvons', 'pouvez', 'peuvent'],
            passe_compose: ['ai pu', 'as pu', 'a pu', 'avons pu', 'avez pu', 'ont pu'],
            imparfait: ['pouvais', 'pouvais', 'pouvait', 'pouvions', 'pouviez', 'pouvaient'],
            futur: ['pourrai', 'pourras', 'pourra', 'pourrons', 'pourrez', 'pourront'],
            conditionnel: ['pourrais', 'pourrais', 'pourrait', 'pourrions', 'pourriez', 'pourraient'],
            subjonctif: ['puisse', 'puisses', 'puisse', 'puissions', 'puissiez', 'puissent']
          }
        },
        {
          id: 'fr-devoir', inf: 'devoir', en: 'must, to have to, to owe', level: 'A2',
          trap: 'Past participle "d\u00fb" takes a circumflex in masculine singular only.',
          forms: {
            present: ['dois', 'dois', 'doit', 'devons', 'devez', 'doivent'],
            passe_compose: ['ai d\u00fb', 'as d\u00fb', 'a d\u00fb', 'avons d\u00fb', 'avez d\u00fb', 'ont d\u00fb'],
            imparfait: ['devais', 'devais', 'devait', 'devions', 'deviez', 'devaient'],
            futur: ['devrai', 'devras', 'devra', 'devrons', 'devrez', 'devront'],
            conditionnel: ['devrais', 'devrais', 'devrait', 'devrions', 'devriez', 'devraient'],
            subjonctif: ['doive', 'doives', 'doive', 'devions', 'deviez', 'doivent']
          }
        },
        {
          id: 'fr-prendre', inf: 'prendre', en: 'to take', level: 'A2',
          trap: 'No -d- in plural present/subjonctif; doubles -n- in ils prennent / que je prenne.',
          forms: {
            present: ['prends', 'prends', 'prend', 'prenons', 'prenez', 'prennent'],
            passe_compose: ['ai pris', 'as pris', 'a pris', 'avons pris', 'avez pris', 'ont pris'],
            imparfait: ['prenais', 'prenais', 'prenait', 'prenions', 'preniez', 'prenaient'],
            futur: ['prendrai', 'prendras', 'prendra', 'prendrons', 'prendrez', 'prendront'],
            conditionnel: ['prendrais', 'prendrais', 'prendrait', 'prendrions', 'prendriez', 'prendraient'],
            subjonctif: ['prenne', 'prennes', 'prenne', 'prenions', 'preniez', 'prennent']
          }
        },
        {
          id: 'fr-savoir', inf: 'savoir', en: 'to know (fact/skill)', level: 'B1',
          trap: 'Futur stem is saur-; Subjonctif stem is sach- (que je sache).',
          forms: {
            present: ['sais', 'sais', 'sait', 'savons', 'savez', 'savent'],
            passe_compose: ['ai su', 'as su', 'a su', 'avons su', 'avez su', 'ont su'],
            imparfait: ['savais', 'savais', 'savait', 'savions', 'saviez', 'savaient'],
            futur: ['saurai', 'sauras', 'saura', 'saurons', 'saurez', 'sauront'],
            conditionnel: ['saurais', 'saurais', 'saurait', 'saurions', 'sauriez', 'sauraient'],
            subjonctif: ['sache', 'saches', 'sache', 'sachions', 'sachiez', 'sachent']
          }
        },
        {
          id: 'fr-venir', inf: 'venir', en: 'to come', level: 'B1',
          trap: 'Takes "\u00eatre" in Pass\u00e9 Compos\u00e9; Futur adds -d- (viendrai).',
          forms: {
            present: ['viens', 'viens', 'vient', 'venons', 'venez', 'viennent'],
            passe_compose: ['suis venu', 'es venu', 'est venu', 'sommes venus', '\u00eates venus', 'sont venus'],
            imparfait: ['venais', 'venais', 'venait', 'venions', 'veniez', 'venaient'],
            futur: ['viendrai', 'viendras', 'viendra', 'viendrons', 'viendrez', 'viendront'],
            conditionnel: ['viendrais', 'viendrais', 'viendrait', 'viendrions', 'viendriez', 'viendraient'],
            subjonctif: ['vienne', 'viennes', 'vienne', 'venions', 'veniez', 'viennent']
          }
        },
        {
          id: 'fr-valoir', inf: 'valoir', en: 'to be worth', level: 'B2',
          trap: 'DALF C1 trap: present je/tu use -x (vaux), Subjonctif splits vaille vs valions.',
          forms: {
            present: ['vaux', 'vaux', 'vaut', 'valons', 'valez', 'valent'],
            passe_compose: ['ai valu', 'as valu', 'a valu', 'avons valu', 'avez valu', 'ont valu'],
            imparfait: ['valais', 'valais', 'valait', 'valions', 'valiez', 'valaient'],
            futur: ['vaudrai', 'vaudras', 'vaudra', 'vaudrons', 'vaudrez', 'vaudront'],
            conditionnel: ['vaudrais', 'vaudrais', 'vaudrait', 'vaudrions', 'vaudriez', 'vaudraient'],
            subjonctif: ['vaille', 'vailles', 'vaille', 'valions', 'valiez', 'vaillent']
          }
        }
      ]
    },

    de: {
      pronouns: ['ich', 'du', 'er/sie/es', 'wir', 'ihr', 'sie/Sie'],
      tenses: [
        { id: 'praesens', label: 'Pr\u00e4sens' },
        { id: 'praeteritum', label: 'Pr\u00e4teritum' },
        { id: 'perfekt', label: 'Perfekt' },
        { id: 'futur1', label: 'Futur I' },
        { id: 'konjunktiv2', label: 'Konjunktiv II' }
      ],
      verbs: [
        {
          id: 'de-sein', inf: 'sein', en: 'to be', level: 'A1',
          trap: 'Perfekt uses sein + gewesen (bin gewesen), never haben.',
          forms: {
            praesens: ['bin', 'bist', 'ist', 'sind', 'seid', 'sind'],
            praeteritum: ['war', 'warst', 'war', 'waren', 'wart', 'waren'],
            perfekt: ['bin gewesen', 'bist gewesen', 'ist gewesen', 'sind gewesen', 'seid gewesen', 'sind gewesen'],
            futur1: ['werde sein', 'wirst sein', 'wird sein', 'werden sein', 'werdet sein', 'werden sein'],
            konjunktiv2: ['w\u00e4re', 'w\u00e4rst', 'w\u00e4re', 'w\u00e4ren', 'w\u00e4rt', 'w\u00e4ren']
          }
        },
        {
          id: 'de-haben', inf: 'haben', en: 'to have', level: 'A1',
          trap: 'Drops -b- in du hast / er hat; Konjunktiv II adds umlaut (h\u00e4tte).',
          forms: {
            praesens: ['habe', 'hast', 'hat', 'haben', 'habt', 'haben'],
            praeteritum: ['hatte', 'hattest', 'hatte', 'hatten', 'hattet', 'hatten'],
            perfekt: ['habe gehabt', 'hast gehabt', 'hat gehabt', 'haben gehabt', 'habt gehabt', 'haben gehabt'],
            futur1: ['werde haben', 'wirst haben', 'wird haben', 'werden haben', 'werdet haben', 'werden haben'],
            konjunktiv2: ['h\u00e4tte', 'h\u00e4ttest', 'h\u00e4tte', 'h\u00e4tten', 'h\u00e4ttet', 'h\u00e4tten']
          }
        },
        {
          id: 'de-werden', inf: 'werden', en: 'to become (future/passive aux)', level: 'A1',
          trap: '3rd sg is "wird" (no -t); Perfekt as full verb is "bin geworden".',
          forms: {
            praesens: ['werde', 'wirst', 'wird', 'werden', 'werdet', 'werden'],
            praeteritum: ['wurde', 'wurdest', 'wurde', 'wurden', 'wurdet', 'wurden'],
            perfekt: ['bin geworden', 'bist geworden', 'ist geworden', 'sind geworden', 'seid geworden', 'sind geworden'],
            futur1: ['werde werden', 'wirst werden', 'wird werden', 'werden werden', 'werdet werden', 'werden werden'],
            konjunktiv2: ['w\u00fcrde', 'w\u00fcrdest', 'w\u00fcrde', 'w\u00fcrden', 'w\u00fcrdet', 'w\u00fcrden']
          }
        },
        {
          id: 'de-koennen', inf: 'k\u00f6nnen', en: 'can, to be able to', level: 'A1',
          trap: 'Modal verb: ich/er have identical endingless forms (kann, konnte, k\u00f6nnte).',
          forms: {
            praesens: ['kann', 'kannst', 'kann', 'k\u00f6nnen', 'k\u00f6nnt', 'k\u00f6nnen'],
            praeteritum: ['konnte', 'konntest', 'konnte', 'konnten', 'konntet', 'konnten'],
            perfekt: ['habe gekonnt', 'hast gekonnt', 'hat gekonnt', 'haben gekonnt', 'habt gekonnt', 'haben gekonnt'],
            futur1: ['werde k\u00f6nnen', 'wirst k\u00f6nnen', 'wird k\u00f6nnen', 'werden k\u00f6nnen', 'werdet k\u00f6nnen', 'werden k\u00f6nnen'],
            konjunktiv2: ['k\u00f6nnte', 'k\u00f6nntest', 'k\u00f6nnte', 'k\u00f6nnten', 'k\u00f6nntet', 'k\u00f6nnten']
          }
        },
        {
          id: 'de-nehmen', inf: 'nehmen', en: 'to take', level: 'A2',
          trap: 'Stem shift e->i + double m: du nimmst, er nimmt (but ihr nehmt).',
          forms: {
            praesens: ['nehme', 'nimmst', 'nimmt', 'nehmen', 'nehmt', 'nehmen'],
            praeteritum: ['nahm', 'nahmst', 'nahm', 'nahmen', 'nahmt', 'nahmen'],
            perfekt: ['habe genommen', 'hast genommen', 'hat genommen', 'haben genommen', 'habt genommen', 'haben genommen'],
            futur1: ['werde nehmen', 'wirst nehmen', 'wird nehmen', 'werden nehmen', 'werdet nehmen', 'werden nehmen'],
            konjunktiv2: ['n\u00e4hme', 'n\u00e4hmest', 'n\u00e4hme', 'n\u00e4hmen', 'n\u00e4hmet', 'n\u00e4hmen']
          }
        },
        {
          id: 'de-fahren', inf: 'fahren', en: 'to drive, to travel', level: 'A2',
          trap: 'Umlaut in 2nd/3rd sg (f\u00e4hrst, f\u00e4hrt) and Perfekt motion takes "sein".',
          forms: {
            praesens: ['fahre', 'f\u00e4hrst', 'f\u00e4hrt', 'fahren', 'fahrt', 'fahren'],
            praeteritum: ['fuhr', 'fuhrst', 'fuhr', 'fuhren', 'fuhrt', 'fuhren'],
            perfekt: ['bin gefahren', 'bist gefahren', 'ist gefahren', 'sind gefahren', 'seid gefahren', 'sind gefahren'],
            futur1: ['werde fahren', 'wirst fahren', 'wird fahren', 'werden fahren', 'werdet fahren', 'werden fahren'],
            konjunktiv2: ['f\u00fchre', 'f\u00fchrest', 'f\u00fchre', 'f\u00fchren', 'f\u00fchret', 'f\u00fchren']
          }
        },
        {
          id: 'de-geben', inf: 'geben', en: 'to give', level: 'A2',
          trap: 'e->i vowel change in du gibst / er gibt (es gibt = there is/are).',
          forms: {
            praesens: ['gebe', 'gibst', 'gibt', 'geben', 'gebt', 'geben'],
            praeteritum: ['gab', 'gabst', 'gab', 'gaben', 'gabt', 'gaben'],
            perfekt: ['habe gegeben', 'hast gegeben', 'hat gegeben', 'haben gegeben', 'habt gegeben', 'haben gegeben'],
            futur1: ['werde geben', 'wirst geben', 'wird geben', 'werden geben', 'werdet geben', 'werden geben'],
            konjunktiv2: ['g\u00e4be', 'g\u00e4best', 'g\u00e4be', 'g\u00e4ben', 'g\u00e4bet', 'g\u00e4ben']
          }
        },
        {
          id: 'de-empfehlen', inf: 'empfehlen', en: 'to recommend', level: 'B1',
          trap: 'Inseparable emp- takes NO ge- in Perfekt (empfohlen); e->ie in du/er.',
          forms: {
            praesens: ['empfehle', 'empfiehlst', 'empfiehlt', 'empfehlen', 'empfehlt', 'empfehlen'],
            praeteritum: ['empfahl', 'empfahlst', 'empfahl', 'empfahlen', 'empfahlt', 'empfahlen'],
            perfekt: ['habe empfohlen', 'hast empfohlen', 'hat empfohlen', 'haben empfohlen', 'habt empfohlen', 'haben empfohlen'],
            futur1: ['werde empfehlen', 'wirst empfehlen', 'wird empfehlen', 'werden empfehlen', 'werdet empfehlen', 'werden empfehlen'],
            konjunktiv2: ['empf\u00f6hle', 'empf\u00f6hlest', 'empf\u00f6hle', 'empf\u00f6hlen', 'empf\u00f6hlet', 'empf\u00f6hlen']
          }
        },
        {
          id: 'de-vergessen', inf: 'vergessen', en: 'to forget', level: 'B1',
          trap: 'du and er/sie/es are identical ("vergisst"); Pr\u00e4teritum uses \u00df (verga\u00df).',
          forms: {
            praesens: ['vergesse', 'vergisst', 'vergisst', 'vergessen', 'vergesst', 'vergessen'],
            praeteritum: ['verga\u00df', 'verga\u00dfest', 'verga\u00df', 'verga\u00dfen', 'verga\u00dft', 'verga\u00dfen'],
            perfekt: ['habe vergessen', 'hast vergessen', 'hat vergessen', 'haben vergessen', 'habt vergessen', 'haben vergessen'],
            futur1: ['werde vergessen', 'wirst vergessen', 'wird vergessen', 'werden vergessen', 'werdet vergessen', 'werden vergessen'],
            konjunktiv2: ['verg\u00e4\u00dfe', 'verg\u00e4\u00dfest', 'verg\u00e4\u00dfe', 'verg\u00e4\u00dfen', 'verg\u00e4\u00dfet', 'verg\u00e4\u00dfen']
          }
        },
        {
          id: 'de-gelten', inf: 'gelten', en: 'to be valid, to apply', level: 'B2',
          trap: 'Goethe B2 staple: er gilt (no extra -t), Pr\u00e4teritum galt, Partizip II gegolten.',
          forms: {
            praesens: ['gelte', 'giltst', 'gilt', 'gelten', 'geltet', 'gelten'],
            praeteritum: ['galt', 'galtst', 'galt', 'galten', 'galtet', 'galten'],
            perfekt: ['habe gegolten', 'hast gegolten', 'hat gegolten', 'haben gegolten', 'habt gegolten', 'haben gegolten'],
            futur1: ['werde gelten', 'wirst gelten', 'wird gelten', 'werden gelten', 'werdet gelten', 'werden gelten'],
            konjunktiv2: ['g\u00e4lte', 'g\u00e4ltest', 'g\u00e4lte', 'g\u00e4lten', 'g\u00e4ltet', 'g\u00e4lten']
          }
        }
      ]
    },

    es: {
      pronouns: ['yo', 't\u00fa', '\u00e9l/ella', 'nosotros', 'vosotros', 'ellos/ellas'],
      tenses: [
        { id: 'presente', label: 'Presente' },
        { id: 'indefinido', label: 'Pret\u00e9rito Indefinido' },
        { id: 'imperfecto', label: 'Pret\u00e9rito Imperfecto' },
        { id: 'futuro', label: 'Futuro Simple' },
        { id: 'subjuntivo', label: 'Presente de Subjuntivo' }
      ],
      verbs: [
        {
          id: 'es-ser', inf: 'ser', en: 'to be (identity/essence)', level: 'A1',
          trap: 'Indefinido (fui, fue) is identical to "ir"; Imperfecto is irregular (era).',
          forms: {
            presente: ['soy', 'eres', 'es', 'somos', 'sois', 'son'],
            indefinido: ['fui', 'fuiste', 'fue', 'fuimos', 'fuisteis', 'fueron'],
            imperfecto: ['era', 'eras', 'era', '\u00e9ramos', 'erais', 'eran'],
            futuro: ['ser\u00e9', 'ser\u00e1s', 'ser\u00e1', 'seremos', 'ser\u00e9is', 'ser\u00e1n'],
            subjuntivo: ['sea', 'seas', 'sea', 'seamos', 'se\u00e1is', 'sean']
          }
        },
        {
          id: 'es-estar', inf: 'estar', en: 'to be (state/location)', level: 'A1',
          trap: 'Written accents on est\u00e1s/est\u00e1/est\u00e1n and Subjuntivo est\u00e9/est\u00e9s/est\u00e9n.',
          forms: {
            presente: ['estoy', 'est\u00e1s', 'est\u00e1', 'estamos', 'est\u00e1is', 'est\u00e1n'],
            indefinido: ['estuve', 'estuviste', 'estuvo', 'estuvimos', 'estuvisteis', 'estuvieron'],
            imperfecto: ['estaba', 'estabas', 'estaba', 'est\u00e1bamos', 'estabais', 'estaban'],
            futuro: ['estar\u00e9', 'estar\u00e1s', 'estar\u00e1', 'estaremos', 'estar\u00e9is', 'estar\u00e1n'],
            subjuntivo: ['est\u00e9', 'est\u00e9s', 'est\u00e9', 'estemos', 'est\u00e9is', 'est\u00e9n']
          }
        },
        {
          id: 'es-tener', inf: 'tener', en: 'to have', level: 'A1',
          trap: 'yo tengo -> Subjuntivo teng-; Indefinido tuv- (NO accents on tuve/tuvo).',
          forms: {
            presente: ['tengo', 'tienes', 'tiene', 'tenemos', 'ten\u00e9is', 'tienen'],
            indefinido: ['tuve', 'tuviste', 'tuvo', 'tuvimos', 'tuvisteis', 'tuvieron'],
            imperfecto: ['ten\u00eda', 'ten\u00edas', 'ten\u00eda', 'ten\u00edamos', 'ten\u00edais', 'ten\u00edan'],
            futuro: ['tendr\u00e9', 'tendr\u00e1s', 'tendr\u00e1', 'tendremos', 'tendr\u00e9is', 'tendr\u00e1n'],
            subjuntivo: ['tenga', 'tengas', 'tenga', 'tengamos', 'teng\u00e1is', 'tengan']
          }
        },
        {
          id: 'es-ir', inf: 'ir', en: 'to go', level: 'A1',
          trap: 'One of only three irregular Imperfectos (iba); Subjuntivo uses vay-.',
          forms: {
            presente: ['voy', 'vas', 'va', 'vamos', 'vais', 'van'],
            indefinido: ['fui', 'fuiste', 'fue', 'fuimos', 'fuisteis', 'fueron'],
            imperfecto: ['iba', 'ibas', 'iba', '\u00edbamos', 'ibais', 'iban'],
            futuro: ['ir\u00e9', 'ir\u00e1s', 'ir\u00e1', 'iremos', 'ir\u00e9is', 'ir\u00e1n'],
            subjuntivo: ['vaya', 'vayas', 'vaya', 'vayamos', 'vay\u00e1is', 'vayan']
          }
        },
        {
          id: 'es-hacer', inf: 'hacer', en: 'to do, to make', level: 'A1',
          trap: 'Indefinido 3rd sg changes c->z ("hizo"); Futuro drops -ce- (har\u00e9).',
          forms: {
            presente: ['hago', 'haces', 'hace', 'hacemos', 'hac\u00e9is', 'hacen'],
            indefinido: ['hice', 'hiciste', 'hizo', 'hicimos', 'hicisteis', 'hicieron'],
            imperfecto: ['hac\u00eda', 'hac\u00edas', 'hac\u00eda', 'hac\u00edamos', 'hac\u00edais', 'hac\u00edan'],
            futuro: ['har\u00e9', 'har\u00e1s', 'har\u00e1', 'haremos', 'har\u00e9is', 'har\u00e1n'],
            subjuntivo: ['haga', 'hagas', 'haga', 'hagamos', 'hag\u00e1is', 'hagan']
          }
        },
        {
          id: 'es-poder', inf: 'poder', en: 'can, to be able to', level: 'A2',
          trap: 'Indefinido stem pud- (pude = managed to); Futuro drops -e- (podr\u00e9).',
          forms: {
            presente: ['puedo', 'puedes', 'puede', 'podemos', 'pod\u00e9is', 'pueden'],
            indefinido: ['pude', 'pudiste', 'pudo', 'pudimos', 'pudisteis', 'pudieron'],
            imperfecto: ['pod\u00eda', 'pod\u00edas', 'pod\u00eda', 'pod\u00edamos', 'pod\u00edais', 'pod\u00edan'],
            futuro: ['podr\u00e9', 'podr\u00e1s', 'podr\u00e1', 'podremos', 'podr\u00e9is', 'podr\u00e1n'],
            subjuntivo: ['pueda', 'puedas', 'pueda', 'podamos', 'pod\u00e1is', 'puedan']
          }
        },
        {
          id: 'es-decir', inf: 'decir', en: 'to say, to tell', level: 'A2',
          trap: 'Indefinido 3rd pl drops -i- ("dijeron", NOT "dijieron"); Futuro is dir\u00e9.',
          forms: {
            presente: ['digo', 'dices', 'dice', 'decimos', 'dec\u00eds', 'dicen'],
            indefinido: ['dije', 'dijiste', 'dijo', 'dijimos', 'dijisteis', 'dijeron'],
            imperfecto: ['dec\u00eda', 'dec\u00edas', 'dec\u00eda', 'dec\u00edamos', 'dec\u00edais', 'dec\u00edan'],
            futuro: ['dir\u00e9', 'dir\u00e1s', 'dir\u00e1', 'diremos', 'dir\u00e9is', 'dir\u00e1n'],
            subjuntivo: ['diga', 'digas', 'diga', 'digamos', 'dig\u00e1is', 'digan']
          }
        },
        {
          id: 'es-poner', inf: 'poner', en: 'to put, to place', level: 'A2',
          trap: 'Indefinido stem pus- (puse/puso); Futuro inserts -d- (pondr\u00e9).',
          forms: {
            presente: ['pongo', 'pones', 'pone', 'ponemos', 'pon\u00e9is', 'ponen'],
            indefinido: ['puse', 'pusiste', 'puso', 'pusimos', 'pusisteis', 'pusieron'],
            imperfecto: ['pon\u00eda', 'pon\u00edas', 'pon\u00eda', 'pon\u00edamos', 'pon\u00edais', 'pon\u00edan'],
            futuro: ['pondr\u00e9', 'pondr\u00e1s', 'pondr\u00e1', 'pondremos', 'pondr\u00e9is', 'pondr\u00e1n'],
            subjuntivo: ['ponga', 'pongas', 'ponga', 'pongamos', 'pong\u00e1is', 'pongan']
          }
        },
        {
          id: 'es-saber', inf: 'saber', en: 'to know (fact/how to)', level: 'B1',
          trap: 'Present yo "s\u00e9" needs accent; Indefinido sup- means "found out"; Subjuntivo sep-.',
          forms: {
            presente: ['s\u00e9', 'sabes', 'sabe', 'sabemos', 'sab\u00e9is', 'saben'],
            indefinido: ['supe', 'supiste', 'supo', 'supimos', 'supisteis', 'supieron'],
            imperfecto: ['sab\u00eda', 'sab\u00edas', 'sab\u00eda', 'sab\u00edamos', 'sab\u00edais', 'sab\u00edan'],
            futuro: ['sabr\u00e9', 'sabr\u00e1s', 'sabr\u00e1', 'sabremos', 'sabr\u00e9is', 'sabr\u00e1n'],
            subjuntivo: ['sepa', 'sepas', 'sepa', 'sepamos', 'sep\u00e1is', 'sepan']
          }
        },
        {
          id: 'es-traer', inf: 'traer', en: 'to bring', level: 'B1',
          trap: 'DELE B1 trap: yo traigo -> Subjuntivo traiga; Indefinido traje / trajeron (no -i-).',
          forms: {
            presente: ['traigo', 'traes', 'trae', 'traemos', 'tra\u00e9is', 'traen'],
            indefinido: ['traje', 'trajiste', 'trajo', 'trajimos', 'trajisteis', 'trajeron'],
            imperfecto: ['tra\u00eda', 'tra\u00edas', 'tra\u00eda', 'tra\u00edamos', 'tra\u00edais', 'tra\u00edan'],
            futuro: ['traer\u00e9', 'traer\u00e1s', 'traer\u00e1', 'traeremos', 'traer\u00e9is', 'traer\u00e1n'],
            subjuntivo: ['traiga', 'traigas', 'traiga', 'traigamos', 'traig\u00e1is', 'traigan']
          }
        }
      ]
    }
  };

  /* ==========================================================================
   * VERB CONJUGATION DRILL STUDIO UI CONTROLLER (VV.verbsApp)
   * ========================================================================== */
  VV.verbsApp = {
    mode: 'typed', // 'typed' | 'mcq'
    selectedTense: 'all',
    selectedVerbId: 'all',
    current: null,
    answered: false,
    lastFeedback: null,
    showTable: false,
    sessionStreak: 0,
    sessionCorrect: 0,
    sessionTotal: 0,

    getPack(lang) {
      return VV.VERBS_DATA[lang || VV.getLang()] || VV.VERBS_DATA.fr;
    },

    shuffle(arr) {
      const a = arr.slice();
      for (let i = a.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        const tmp = a[i];
        a[i] = a[j];
        a[j] = tmp;
      }
      return a;
    },

    buildPrompt(forceVerbId, forceTenseId) {
      const lang = VV.getLang();
      const pack = this.getPack(lang);
      const verbs = forceVerbId
        ? pack.verbs.filter((v) => v.id === forceVerbId)
        : (this.selectedVerbId === 'all'
          ? pack.verbs
          : pack.verbs.filter((v) => v.id === this.selectedVerbId));
      const tenses = forceTenseId
        ? pack.tenses.filter((t) => t.id === forceTenseId)
        : (this.selectedTense === 'all'
          ? pack.tenses
          : pack.tenses.filter((t) => t.id === this.selectedTense));

      const verb = verbs[Math.floor(Math.random() * verbs.length)] || pack.verbs[0];
      const tense = tenses[Math.floor(Math.random() * tenses.length)] || pack.tenses[0];
      const pIdx = Math.floor(Math.random() * pack.pronouns.length);
      const pronoun = pack.pronouns[pIdx];
      const answer = verb.forms[tense.id][pIdx];

      // Build trap-calibrated MCQ distractors from the SAME verb (adjacent persons + other tenses)
      const distractorSet = new Set();
      const sameTenseOthers = this.shuffle(
        verb.forms[tense.id].filter((f, idx) => idx !== pIdx && f !== answer)
      );
      sameTenseOthers.slice(0, 2).forEach((f) => distractorSet.add(f));

      const otherTenses = this.shuffle(pack.tenses.filter((t) => t.id !== tense.id));
      otherTenses.forEach((ot) => {
        if (distractorSet.size < 3) {
          const samePersonOtherTense = verb.forms[ot.id][pIdx];
          if (samePersonOtherTense && samePersonOtherTense !== answer) {
            distractorSet.add(samePersonOtherTense);
          }
        }
      });
      otherTenses.forEach((ot) => {
        verb.forms[ot.id].forEach((f) => {
          if (distractorSet.size < 3 && f !== answer) distractorSet.add(f);
        });
      });

      const options = this.shuffle([answer, ...Array.from(distractorSet).slice(0, 3)]);

      this.current = {
        lang,
        verb,
        tense,
        pIdx,
        pronoun,
        answer,
        options,
        chosen: null,
        typedValue: ''
      };
      this.answered = false;
      this.lastFeedback = null;
      this.showTable = false;
    },

    formatSpokenPhrase(lang, pronoun, form, tenseId) {
      const p = pronoun.split('/')[0];
      if (lang === 'fr' && tenseId === 'subjonctif') {
        if (p === 'je' && /^[aeiouh\u00e0\u00e2\u00e9\u00e8\u00ea\u00ee\u00f4\u00f9]/i.test(form)) {
          return `que j'${form}`;
        }
        return `que ${p} ${form}`;
      }
      if (lang === 'fr' && p === 'je' && /^[aeiouh\u00e0\u00e2\u00e9\u00e8\u00ea\u00ee\u00f4\u00f9]/i.test(form)) {
        return `j'${form}`;
      }
      return `${p} ${form}`;
    },

    submitTyped(rawValue) {
      if (!this.current || this.answered) return;
      const val = String(rawValue || '').trim();
      if (!val) {
        VV.toast('Type a conjugated form first.', 'warn');
        return;
      }
      const res = VV.gradeTypedText(val, this.current.answer);
      this.current.typedValue = val;
      this.answered = true;
      this.sessionTotal += 1;

      const key = `${this.current.verb.id}:${this.current.tense.id}`;
      if (res.exact) {
        this.sessionCorrect += 1;
        this.sessionStreak += 1;
        this.lastFeedback = {
          kind: 'exact',
          title: 'Exact Match!',
          detail: `${this.formatSpokenPhrase(this.current.lang, this.current.pronoun, this.current.answer, this.current.tense.id)}`
        };
        VV.recordVerbAttempt(this.current.lang, key, true); if (VV.sfx) VV.sfx.play('correct');
      } else if (res.asciiMatch) {
        this.sessionStreak = 0;
        this.lastFeedback = {
          kind: 'accent',
          title: 'Accent / Umlaut Trap!',
          detail: `You wrote "${val}". Exact exam spelling: "${this.current.answer}".`
        };
        VV.recordVerbAttempt(this.current.lang, key, false); if (VV.sfx) VV.sfx.play('wrong');
      } else {
        this.sessionStreak = 0;
        this.lastFeedback = {
          kind: 'wrong',
          title: 'Incorrect Conjugation',
          detail: `Expected "${this.current.answer}" (you wrote "${val}").`
        };
        VV.recordVerbAttempt(this.current.lang, key, false); if (VV.sfx) VV.sfx.play('wrong');
      }
      this.render();
    },

    submitMcq(choice) {
      if (!this.current || this.answered) return;
      this.current.chosen = choice;
      this.answered = true;
      this.sessionTotal += 1;
      const ok = choice === this.current.answer;
      const key = `${this.current.verb.id}:${this.current.tense.id}`;

      if (ok) {
        this.sessionCorrect += 1;
        this.sessionStreak += 1;
        this.lastFeedback = {
          kind: 'exact',
          title: 'Trap Cleared!',
          detail: `${this.formatSpokenPhrase(this.current.lang, this.current.pronoun, this.current.answer, this.current.tense.id)}`
        };
      } else {
        this.sessionStreak = 0;
        this.lastFeedback = {
          kind: 'wrong',
          title: 'Fell for Distractor',
          detail: `Correct form: "${this.current.answer}" (you selected "${choice}").`
        };
      }
      VV.recordVerbAttempt(this.current.lang, key, ok); if (VV.sfx) VV.sfx.play(ok ? 'correct' : 'wrong');
      this.render();
    },

    insertDiacritic(ch) {
      const input = document.getElementById('verb-typed-input');
      if (!input || this.answered) return;
      const start = input.selectionStart || input.value.length;
      const end = input.selectionEnd || input.value.length;
      input.value = input.value.slice(0, start) + ch + input.value.slice(end);
      input.focus();
      input.setSelectionRange(start + ch.length, start + ch.length);
    },

    render() {
      const root = document.getElementById('view-verbs');
      if (!root) return;

      const lang = VV.getLang();
      const meta = VV.LANG_META[lang];
      const pack = this.getPack(lang);

      // Reset prompt if language changed or not initialized
      if (!this.current || this.current.lang !== lang) {
        this.selectedTense = 'all';
        this.selectedVerbId = 'all';
        this.buildPrompt();
      }

      const cur = this.current;
      const langStats = (VV.state && VV.state.verbStats && VV.state.verbStats.byLang[lang]) || { attempted: 0, correct: 0 };
      const accPct = langStats.attempted ? Math.round((langStats.correct / langStats.attempted) * 100) : 0;

      // Top missed verb+tense pairs for this language
      const missedEntries = Object.entries((VV.state && VV.state.verbStats && VV.state.verbStats.missed) || {})
        .filter(([k]) => k.startsWith(`${lang}-`))
        .sort((a, b) => b[1] - a[1])
        .slice(0, 4);

      const tenseOptionsHtml = ['<option value="all">All Tenses</option>']
        .concat(pack.tenses.map((t) => {
          const sel = this.selectedTense === t.id ? ' selected' : '';
          return `<option value="${t.id}"${sel}>${VV.escapeHtml(t.label)}</option>`;
        })).join('');

      const verbOptionsHtml = ['<option value="all">All 10 Verbs (Mixed)</option>']
        .concat(pack.verbs.map((v) => {
          const sel = this.selectedVerbId === v.id ? ' selected' : '';
          return `<option value="${v.id}"${sel}>${VV.escapeHtml(v.inf)} (${v.level}) - ${VV.escapeHtml(v.en)}</option>`;
        })).join('');

      const subjHint = (lang === 'fr' && cur.tense.id === 'subjonctif')
        ? '<span class="text-amber-500 font-semibold mr-1">que / qu\'</span>'
        : ((lang === 'es' && cur.tense.id === 'subjuntivo')
          ? '<span class="text-amber-500 font-semibold mr-1">(espero que)</span>'
          : '');

      // Interaction Panel (Typed vs MCQ)
      let interactionHtml = '';
      if (this.mode === 'typed') {
        const diacriticKeys = meta.diacritics.map((ch) =>
          `<button type="button" data-diacritic="${VV.escapeHtml(ch)}" class="diacritic-key border border-slate-300 dark:border-slate-700 bg-slate-100 dark:bg-slate-800 hover:bg-amber-500 hover:text-slate-950">${VV.escapeHtml(ch)}</button>`
        ).join('');

        interactionHtml = `
          <form id="verb-typed-form" class="space-y-3">
            <div class="flex flex-col sm:flex-row gap-2">
              <div class="flex-1 flex items-center rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 px-3 focus-within:border-amber-500">
                <span class="text-xs font-mono text-slate-500 dark:text-slate-400 mr-2 shrink-0">${subjHint}${VV.escapeHtml(cur.pronoun)}</span>
                <input id="verb-typed-input" type="text" autocomplete="off" spellcheck="false"
                  ${this.answered ? 'disabled' : ''}
                  value="${VV.escapeHtml(cur.typedValue)}"
                  placeholder="Type conjugated verb only..."
                  class="w-full py-3 bg-transparent text-base font-semibold outline-none" />
              </div>
              <button type="submit" ${this.answered ? 'disabled' : ''} class="px-5 py-3 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 hover:bg-amber-400 disabled:opacity-40 transition shrink-0">
                Check Answer
              </button>
            </div>
            <div class="flex flex-wrap items-center gap-1.5">
              <span class="text-[11px] text-slate-500 dark:text-slate-400 mr-1">Diacritics:</span>
              ${diacriticKeys}
            </div>
          </form>
        `;
      } else {
        const optionBtns = cur.options.map((opt, idx) => {
          let cls = 'border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900/70 hover:border-amber-500/70';
          if (this.answered) {
            if (opt === cur.answer) {
              cls = 'border-emerald-500 bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 font-bold';
            } else if (opt === cur.chosen) {
              cls = 'border-rose-500 bg-rose-500/15 text-rose-700 dark:text-rose-300';
            } else {
              cls = 'border-slate-200 dark:border-slate-800 opacity-50';
            }
          }
          return `
            <button type="button" data-mcq-opt="${VV.escapeHtml(opt)}" ${this.answered ? 'disabled' : ''}
              class="p-3.5 rounded-xl border text-left transition flex items-center justify-between gap-2 ${cls}">
              <span class="text-sm font-semibold">${VV.escapeHtml(opt)}</span>
              <span class="text-[10px] font-mono text-slate-400">${String.fromCharCode(65 + idx)}</span>
            </button>`;
        }).join('');

        interactionHtml = `
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            ${optionBtns}
          </div>
        `;
      }

      // Feedback Banner
      let feedbackHtml = '';
      if (this.answered && this.lastFeedback) {
        const styles = {
          exact: 'border-emerald-500/40 bg-emerald-500/10 text-emerald-800 dark:text-emerald-200',
          accent: 'border-amber-500/50 bg-amber-500/15 text-amber-800 dark:text-amber-200',
          wrong: 'border-rose-500/40 bg-rose-500/10 text-rose-800 dark:text-rose-200'
        };
        feedbackHtml = `
          <div class="rounded-xl border p-4 space-y-2 ${styles[this.lastFeedback.kind]}">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="text-sm font-bold">${VV.escapeHtml(this.lastFeedback.title)}</div>
              <button type="button" id="verb-btn-speak-ans" class="px-2.5 py-1 rounded-lg text-[11px] font-semibold bg-white/20 hover:bg-white/30 transition">
                Listen Answer
              </button>
            </div>
            <p class="text-xs">${VV.escapeHtml(this.lastFeedback.detail)}</p>
            <p class="text-[11px] opacity-90 pt-1 border-t border-current/15">
              <strong>Exam Trap Note:</strong> ${VV.escapeHtml(cur.verb.trap)}
            </p>
          </div>
        `;
      }

      // 6-Person Conjugation Table
      const tableRows = pack.pronouns.map((pr, idx) => {
        const form = cur.verb.forms[cur.tense.id][idx];
        const isTarget = idx === cur.pIdx;
        const phrase = this.formatSpokenPhrase(lang, pr, form, cur.tense.id);
        return `
          <tr class="border-t border-slate-200/70 dark:border-slate-800 ${isTarget ? 'bg-amber-500/10' : ''}">
            <td class="py-2 px-3 text-xs font-mono text-slate-500 dark:text-slate-400">${VV.escapeHtml(pr)}</td>
            <td class="py-2 px-3 text-sm font-semibold">${VV.escapeHtml(form)}</td>
            <td class="py-2 px-3 text-right">
              <button type="button" data-speak-phrase="${VV.escapeHtml(phrase)}" class="px-2 py-0.5 rounded text-[11px] border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">
                Play
              </button>
            </td>
          </tr>`;
      }).join('');

      const tablePanel = this.showTable ? `
        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card overflow-hidden">
          <div class="px-4 py-3 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
            <div class="text-xs font-bold">
              Full 6-Person Table: <span class="text-amber-500">${VV.escapeHtml(cur.verb.inf)}</span> · ${VV.escapeHtml(cur.tense.label)}
            </div>
            <span class="text-[11px] text-slate-500 dark:text-slate-400">${VV.escapeHtml(cur.verb.level)}</span>
          </div>
          <table class="w-full text-left">
            <tbody>${tableRows}</tbody>
          </table>
        </div>
      ` : '';

      const missedStrip = missedEntries.length ? `
        <div class="rounded-2xl border border-rose-500/25 bg-rose-500/5 p-4 flex flex-wrap items-center gap-2">
          <span class="text-[11px] font-bold uppercase tracking-wider text-rose-500 mr-1">Most Missed (${meta.code.toUpperCase()}):</span>
          ${missedEntries.map(([k, count]) => {
            const parts = k.split(':');
            const vObj = pack.verbs.find((v) => v.id === parts[0]);
            const tObj = pack.tenses.find((t) => t.id === parts[1]);
            if (!vObj || !tObj) return '';
            return `<button type="button" data-drill-weak="${VV.escapeHtml(k)}" class="px-2.5 py-1 rounded-lg text-xs font-semibold border border-rose-500/30 bg-white dark:bg-slate-900 hover:border-rose-500 transition">
              ${VV.escapeHtml(vObj.inf)} (${VV.escapeHtml(tObj.label)}) · ${count}x
            </button>`;
          }).join('')}
        </div>
      ` : '';

      root.innerHTML = `
        <div class="flex flex-wrap items-end justify-between gap-4">
          <div>
            <p class="text-xs font-mono uppercase tracking-widest text-amber-500">Verb Conjugation Studio</p>
            <h1 class="font-serif text-2xl sm:text-3xl font-bold">${VV.escapeHtml(meta.name)} (${VV.escapeHtml(meta.native)}) Irregular & Trap Drills</h1>
          </div>
          <div class="flex items-center gap-2 text-xs">
            <span class="px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card font-mono">
              Session: <strong>${this.sessionCorrect}/${this.sessionTotal}</strong>
            </span>
            <span class="px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card font-mono">
              Streak: <strong class="text-amber-500">${this.sessionStreak}</strong>
            </span>
            <span class="px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card font-mono">
              ${meta.code.toUpperCase()} Acc: <strong class="text-emerald-500">${accPct}%</strong>
            </span>
          </div>
        </div>

        <!-- Filter & Mode Bar -->
        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-4 flex flex-wrap items-center gap-3">
          <div class="inline-flex rounded-lg p-0.5 bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
            <button type="button" data-verb-mode="typed" class="px-3 py-1.5 rounded-md text-xs font-semibold transition ${this.mode === 'typed' ? 'bg-indigo-600 text-white' : 'text-slate-600 dark:text-slate-300'}">Typed Input</button>
            <button type="button" data-verb-mode="mcq" class="px-3 py-1.5 rounded-md text-xs font-semibold transition ${this.mode === 'mcq' ? 'bg-indigo-600 text-white' : 'text-slate-600 dark:text-slate-300'}">Trap-Calibrated MCQ</button>
          </div>
          <select id="verb-tense-select" class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700">
            ${tenseOptionsHtml}
          </select>
          <select id="verb-item-select" class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-50 dark:bg-slate-900 border border-slate-300 dark:border-slate-700">
            ${verbOptionsHtml}
          </select>
          <button type="button" id="verb-btn-new" class="ml-auto px-3.5 py-1.5 rounded-lg text-xs font-bold border border-amber-500/40 text-amber-600 dark:text-amber-400 hover:bg-amber-500/10 transition">
            Next Prompt →
          </button>
        </div>

        ${missedStrip}

        <!-- Active Drill Card -->
        <div class="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-editorial-card p-6 sm:p-8 shadow-sm space-y-6">
          <div class="flex flex-wrap items-start justify-between gap-3">
            <div class="space-y-1">
              <div class="flex flex-wrap items-center gap-2">
                <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-indigo-500/15 text-indigo-600 dark:text-indigo-300 border border-indigo-500/30">${VV.escapeHtml(cur.tense.label)}</span>
                <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-amber-500/15 text-amber-600 dark:text-amber-300 border border-amber-500/30">${VV.escapeHtml(cur.verb.level)}</span>
              </div>
              <div class="flex items-baseline gap-3 pt-1">
                <h2 class="font-serif text-3xl sm:text-4xl font-bold">${VV.escapeHtml(cur.verb.inf)}</h2>
                <span class="text-sm text-slate-500 dark:text-slate-400">${VV.escapeHtml(cur.verb.en)}</span>
              </div>
            </div>
            <button type="button" id="verb-btn-speak-inf" class="px-3 py-1.5 rounded-lg text-xs font-semibold border border-slate-300 dark:border-slate-700 hover:border-amber-500 transition">
              Pronounce Infinitive
            </button>
          </div>

          <div class="rounded-xl bg-slate-50 dark:bg-slate-950/80 border border-slate-200 dark:border-slate-800 px-4 py-3 flex items-center justify-between">
            <div class="text-sm">
              Conjugate for: ${subjHint}<strong class="text-base font-mono text-indigo-600 dark:text-indigo-400">${VV.escapeHtml(cur.pronoun)}</strong>
            </div>
            <button type="button" id="verb-btn-toggle-table" class="text-xs font-semibold text-amber-600 dark:text-amber-400 hover:underline">
              ${this.showTable ? 'Hide 6-Person Table' : 'Reveal 6-Person Table'}
            </button>
          </div>

          ${interactionHtml}
          ${feedbackHtml}

          <div class="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-200/70 dark:border-slate-800">
            <span class="text-[11px] text-slate-500 dark:text-slate-400">
              Tip: Press <kbd class="px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 font-mono">Enter</kbd> to submit or advance after answering.
            </span>
            ${this.answered ? '<button type="button" id="verb-btn-continue" class="px-4 py-2 rounded-xl text-xs font-bold bg-indigo-600 text-white hover:bg-indigo-500 transition">Next Conjugation →</button>' : ''}
          </div>
        </div>

        ${tablePanel}
      `;

      this.bindEvents();
      if (this.mode === 'typed' && !this.answered) {
        const inp = document.getElementById('verb-typed-input');
        if (inp) inp.focus();
      }
    },

    bindEvents() {
      document.querySelectorAll('[data-verb-mode]').forEach((btn) => {
        btn.onclick = () => {
          this.mode = btn.dataset.verbMode;
          this.buildPrompt();
          this.render();
        };
      });

      const tenseSel = document.getElementById('verb-tense-select');
      if (tenseSel) {
        tenseSel.onchange = () => {
          this.selectedTense = tenseSel.value;
          this.buildPrompt();
          this.render();
        };
      }

      const verbSel = document.getElementById('verb-item-select');
      if (verbSel) {
        verbSel.onchange = () => {
          this.selectedVerbId = verbSel.value;
          this.buildPrompt();
          this.render();
        };
      }

      const nextAction = () => {
        this.buildPrompt();
        this.render();
      };
      const btnNew = document.getElementById('verb-btn-new');
      if (btnNew) btnNew.onclick = nextAction;
      const btnCont = document.getElementById('verb-btn-continue');
      if (btnCont) btnCont.onclick = nextAction;

      const btnTable = document.getElementById('verb-btn-toggle-table');
      if (btnTable) {
        btnTable.onclick = () => {
          this.showTable = !this.showTable;
          this.render();
        };
      }

      const btnInf = document.getElementById('verb-btn-speak-inf');
      if (btnInf && this.current) {
        btnInf.onclick = () => VV.tts.speak(this.current.verb.inf, this.current.lang);
      }

      const btnAns = document.getElementById('verb-btn-speak-ans');
      if (btnAns && this.current) {
        btnAns.onclick = () => {
          const phrase = this.formatSpokenPhrase(
            this.current.lang,
            this.current.pronoun,
            this.current.answer,
            this.current.tense.id
          );
          VV.tts.speak(phrase, this.current.lang);
        };
      }

      document.querySelectorAll('[data-speak-phrase]').forEach((btn) => {
        btn.onclick = () => VV.tts.speak(btn.dataset.speakPhrase, VV.getLang());
      });

      document.querySelectorAll('[data-diacritic]').forEach((btn) => {
        btn.onclick = () => this.insertDiacritic(btn.dataset.diacritic);
      });

      const form = document.getElementById('verb-typed-form');
      if (form) {
        form.onsubmit = (e) => {
          e.preventDefault();
          const inp = document.getElementById('verb-typed-input');
          this.submitTyped(inp ? inp.value : '');
        };
      }

      document.querySelectorAll('[data-mcq-opt]').forEach((btn) => {
        btn.onclick = () => this.submitMcq(btn.dataset.mcqOpt);
      });

      document.querySelectorAll('[data-drill-weak]').forEach((btn) => {
        btn.onclick = () => {
          const parts = btn.dataset.drillWeak.split(':');
          this.selectedVerbId = parts[0];
          this.selectedTense = parts[1];
          this.buildPrompt(parts[0], parts[1]);
          this.render();
        };
      });
    }
  };

  if (typeof VV.on === 'function') {
    VV.on('langChange', () => {
      const view = document.getElementById('view-verbs');
      if (view && !view.classList.contains('hidden')) {
        VV.verbsApp.render();
      }
    });
  }
})(window);