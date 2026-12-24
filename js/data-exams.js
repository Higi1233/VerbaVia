/* VerbaVia v3.0 - Phase 5: 12 Hardened Canon Mock Exams (+0.5 CEFR, No Speaking) */
(function (global) {
  'use strict';

  const VV = (global.VV = global.VV || {});

  function q(id, type, prompt, options, answer, isTrap, trapTag, explanation) {
    return { id, type, prompt, options, answer, isTrap: Boolean(isTrap), trapTag, explanation };
  }

  VV.CANON_EXAMS = {
    /* ======================================================================
     * FRENCH: DELF A1 - B2 & DALF C1
     * ====================================================================== */
    fr: {
      A1: {
        id: 'fr-A1',
        lang: 'fr',
        level: 'A1',
        code: 'DELF A1',
        authority: 'France \u00c9ducation International',
        diplomaTitle: 'Dipl\u00f4me d\u2019\u00c9tudes en Langue Fran\u00e7aise \u2014 A1',
        hardeningLabel: '+0.5 CEFR (A1+ / A2-)',
        durationMin: 55,
        immersion: false,
        scoringMode: 'delf',
        maxPerSection: 25,
        minSectionScore: 5,
        minTotalPct: 50,
        listening: {
          title: 'Compr\u00e9hension de l\u2019oral',
          instructions: 'Listen carefully (max 2 plays per track). Watch for schedule revisions, exceptions, and negations.',
          speechRate: 0.92,
          maxPlays: 2,
          tracks: [
            {
              id: 'fr-a1-l1',
              title: 'Document 1 \u2014 Message du club sportif',
              maxPlays: 2,
              transcript: 'Bonjour, ici le club sportif de Nantes. Votre cours de natation du mardi soir est d\u00e9plac\u00e9 au jeudi \u00e0 19h15 en raison de travaux dans le petit bassin. La piscine olympique reste ouverte le mercredi, mais uniquement pour les enfants de moins de douze ans. Apportez un bonnet obligatoire ; les serviettes ne sont plus pr\u00eat\u00e9es depuis janvier.',
              questions: [
                q('fr-a1-l1-q1', 'mcq', 'Quand a lieu votre cours de natation cette semaine ?',
                  ['Mardi soir', 'Mercredi apr\u00e8s-midi', 'Jeudi \u00e0 19h15', 'Vendredi matin'], 2, true,
                  'Schedule Revision', 'Tuesday is the original time; works moved the session to Thursday at 19:15.'),
                q('fr-a1-l1-q2', 'vf', 'Les adultes peuvent utiliser la piscine olympique mercredi.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 1, true,
                  'Restriction Trap', 'The Olympic pool is open Wednesday exclusively for children under 12 ("uniquement").'),
                q('fr-a1-l1-q3', 'mcq', 'Quel objet devez-vous obligatoirement apporter ?',
                  ['Une serviette pr\u00eat\u00e9e par le club', 'Un bonnet de bain', 'Un cadenas', 'Un certificat m\u00e9dical'], 1, true,
                  'Negation Shift', 'Towels are no longer lent ("ne sont plus pr\u00eat\u00e9es"); the swim cap ("bonnet") is mandatory.')
              ]
            },
            {
              id: 'fr-a1-l2',
              title: 'Document 2 \u2014 Annonce en gare',
              maxPlays: 2,
              transcript: 'Attention, le TGV 6214 \u00e0 destination de Lyon Part-Dieu, initialement pr\u00e9vu voie 8 \u00e0 14h20, partira finalement voie 14 avec vingt minutes de retard. Le wagon-bar situ\u00e9 en voiture 4 est ferm\u00e9 aujourd\u2019hui ; des distributeurs sont disponibles sur le quai avant le d\u00e9part.',
              questions: [
                q('fr-a1-l2-q1', 'mcq', '\u00c0 quelle heure le train va-t-il partir ?',
                  ['14h00', '14h20', '14h40', '15h00'], 2, true,
                  'Time Arithmetic', '14h20 plus 20 minutes delay equals 14h40.'),
                q('fr-a1-l2-q2', 'mcq', 'Quelle est la nouvelle voie de d\u00e9part ?',
                  ['Voie 4', 'Voie 8', 'Voie 14', 'Voie 20'], 2, true,
                  'Platform Revision', 'Track 8 was the initial track; "finalement voie 14" is the updated platform.'),
                q('fr-a1-l2-q3', 'vf', 'Les voyageurs peuvent acheter un caf\u00e9 en voiture 4 pendant le trajet.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 1, true,
                  'Service Closure', 'The bar car in Coach 4 is closed today; only platform vending machines work before departure.')
              ]
            }
          ]
        },
        reading: {
          title: 'Compr\u00e9hension des \u00e9crits',
          instructions: 'Read both notices carefully and identify hidden exclusions and conditions.',
          passages: [
            {
              id: 'fr-a1-r1',
              title: 'Document 1 \u2014 Annonce immobili\u00e8re',
              genre: 'Annonce',
              text: 'Studio meubl\u00e9 de 26 m2 \u00e0 5 minutes \u00e0 pied du m\u00e9tro R\u00e9publique. Loyer : 680 euros charges comprises, sauf l\u2019\u00e9lectricit\u00e9. Libre \u00e0 partir du 15 septembre. Animaux non accept\u00e9s. Visites uniquement le samedi matin sur rendez-vous par e-mail.',
              questions: [
                q('fr-a1-r1-q1', 'mcq', 'Qu\u2019est-ce qui N\u2019est PAS compris dans les 680 euros ?',
                  ['Les meubles', 'Les charges de l\u2019immeuble', 'L\u2019\u00e9lectricit\u00e9', 'Le chauffage collectif'], 2, true,
                  'Exception Word (sauf)', '"Charges comprises, sauf l\u2019\u00e9lectricit\u00e9" explicitly excludes electricity.'),
                q('fr-a1-r1-q2', 'vf', 'Le studio dispose d\u2019un balcon lumineux.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 2, true,
                  'Unstated Detail', 'No balcony is mentioned anywhere in the ad.'),
                q('fr-a1-r1-q3', 'match', 'Comment organiser une visite du studio ?',
                  ['Appeler le propri\u00e9taire vendredi', 'Se pr\u00e9senter sans rendez-vous samedi', 'Prendre rendez-vous par e-mail pour samedi matin', 'Envoyer un dossier par courrier'], 2, true,
                  'Channel + Time', 'Visits are strictly Saturday morning by email appointment.')
              ]
            },
            {
              id: 'fr-a1-r2',
              title: 'Document 2 \u2014 R\u00e8glement de la m\u00e9diath\u00e8que',
              genre: 'Notice',
              text: 'La m\u00e9diath\u00e8que municipale ferme exceptionnellement tous les lundis en ao\u00fbt. L\u2019inscription est gratuite pour les \u00e9tudiants sur pr\u00e9sentation d\u2019un justificatif ; les autres adultes paient 18 euros par an. Vous pouvez emprunter jusqu\u2019\u00e0 six livres pour trois semaines, mais les nouveaut\u00e9s doivent revenir sous dix jours.',
              questions: [
                q('fr-a1-r2-q1', 'mcq', 'Combien de temps peut-on garder un livre r\u00e9cent (nouveaut\u00e9) ?',
                  ['6 jours', '10 jours', '18 jours', '3 semaines'], 1, true,
                  'Sub-Rule Override', 'Standard loans last 3 weeks, but new releases ("nouveaut\u00e9s") must return within 10 days.'),
                q('fr-a1-r2-q2', 'cloze', 'L\u2019inscription est gratuite pour les \u00e9tudiants [___] pr\u00e9sentation d\u2019un justificatif.',
                  ['en', 'sur', 'chez', 'dans'], 1, true,
                  'Fixed Preposition', '"Sur pr\u00e9sentation de" is the fixed French administrative collocation.'),
                q('fr-a1-r2-q3', 'vf', 'Un adulte qui n\u2019est pas \u00e9tudiant paie 18 euros par mois.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 1, true,
                  'Unit Trap', 'The fee is 18 euros per YEAR ("par an"), not per month.')
              ]
            }
          ]
        },
        writing: {
          title: 'Production \u00e9crite',
          instructions: 'Write an informal email in French (60\u201390 words) covering every prompt bullet.',
          taskType: 'Courriel amical (A1+)',
          prompt: 'Vous venez d\u2019emm\u00e9nager dans une nouvelle ville. \u00c9crivez un e-mail \u00e0 votre ami(e) fran\u00e7ais(e) pour l\u2019inviter le week-end prochain. D\u00e9crivez bri\u00e8vement votre quartier, proposez deux activit\u00e9s pr\u00e9cises et demandez son heure d\u2019arriv\u00e9e \u00e0 la gare.',
          minWords: 60,
          maxWords: 90,
          checklist: [
            'Friendly greeting and explicit invitation for next weekend',
            'Short description of your new neighborhood or apartment',
            'Two concrete weekend activities',
            'Question asking arrival time at the station + sign-off'
          ],
          expectedConnectors: ['et', 'mais', 'aussi', 'ensuite', 'puis', 'parce que', 'car', 'donc'],
          grammarMarkers: ['je suis', 'j\u2019habite', 'il y a', 'nous pouvons', 'on peut', 'peux-tu', 'est-ce que', 'tu arrives'],
          modelAnswer: 'Salut Camille,\n\nComment vas-tu ? J\u2019habite maintenant \u00e0 Lyon et je t\u2019invite chez moi le week-end prochain ! Mon nouveau quartier est calme, mais il y a beaucoup de caf\u00e9s et un grand parc pr\u00e8s de mon appartement. Samedi matin, nous pouvons visiter le march\u00e9 local, puis nous irons au mus\u00e9e des Confluences. Le soir, je pr\u00e9pare un d\u00eener v\u00e9g\u00e9tarien.\n\n\u00c0 quelle heure arrives-tu \u00e0 la gare Part-Dieu vendredi soir ? Je viens te chercher sur le quai.\n\n\u00c0 tr\u00e8s vite,\nAlex'
        }
      },

      A2: {
        id: 'fr-A2',
        lang: 'fr',
        level: 'A2',
        code: 'DELF A2',
        authority: 'France \u00c9ducation International',
        diplomaTitle: 'Dipl\u00f4me d\u2019\u00c9tudes en Langue Fran\u00e7aise \u2014 A2',
        hardeningLabel: '+0.5 CEFR (A2+ / B1-)',
        durationMin: 65,
        immersion: false,
        scoringMode: 'delf',
        maxPerSection: 25,
        minSectionScore: 5,
        minTotalPct: 50,
        listening: {
          title: 'Compr\u00e9hension de l\u2019oral',
          instructions: 'Max 2 plays per track. Focus on contrasts (pourtant, sinon) and conditional outcomes.',
          speechRate: 0.96,
          maxPlays: 2,
          tracks: [
            {
              id: 'fr-a2-l1',
              title: 'Document 1 \u2014 Interview d\u2019un boulanger',
              maxPlays: 2,
              transcript: 'Depuis six mois, notre boulangerie ferme le mercredi en plus du dimanche. Au d\u00e9but, je craignais de perdre des clients fid\u00e8les, pourtant notre chiffre d\u2019affaires est rest\u00e9 stable car les gens ach\u00e8tent davantage le mardi. Le seul inconv\u00e9nient, c\u2019est la gestion des livraisons de farine qu\u2019il a fallu r\u00e9organiser avec le fournisseur.',
              questions: [
                q('fr-a2-l1-q1', 'mcq', 'Quel a \u00e9t\u00e9 l\u2019impact sur le chiffre d\u2019affaires ?',
                  ['Il a fortement baiss\u00e9', 'Il est rest\u00e9 stable', 'Il a doubl\u00e9', 'Le boulanger a ferm\u00e9 la boutique'], 1, true,
                  'Expectation vs Reality', 'He feared losing clients, YET ("pourtant") revenue stayed stable.'),
                q('fr-a2-l1-q2', 'mcq', 'Quelle difficult\u00e9 le boulanger mentionne-t-il ?',
                  ['Le m\u00e9contentement des clients', 'La hausse du loyer', 'La r\u00e9organisation des livraisons de farine', 'Le manque de personnel'], 2, true,
                  'Specific Drawback', '"Le seul inconv\u00e9nient" points directly to flour deliveries.'),
                q('fr-a2-l1-q3', 'vf', 'Les employ\u00e9s ont accept\u00e9 une baisse de salaire de 10 %.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 2, true,
                  'Unstated Inference', 'Wages are never discussed in the interview.')
              ]
            },
            {
              id: 'fr-a2-l2',
              title: 'Document 2 \u2014 Service client livraison',
              maxPlays: 2,
              transcript: 'Bonjour Madame Moreau, votre colis num\u00e9ro 489 est bien arriv\u00e9 dans notre entrep\u00f4t r\u00e9gional hier soir, mais l\u2019\u00e9tiquette d\u2019adresse \u00e9tait illisible. Nous ne livrons pas \u00e0 domicile sans confirmation : merci de valider votre code postal sur notre site avant 17 heures pour une livraison demain, sinon il sera d\u00e9pos\u00e9 en point relais vendredi.',
              questions: [
                q('fr-a2-l2-q1', 'mcq', 'Pourquoi le colis n\u2019est-il pas encore chez Madame Moreau ?',
                  ['Il a \u00e9t\u00e9 perdu en route', 'Elle \u00e9tait absente hier', 'L\u2019\u00e9tiquette d\u2019adresse \u00e9tait illisible', 'La route est barr\u00e9e'], 2, true,
                  'Root Cause', 'The parcel reached the regional hub, but the label could not be read.'),
                q('fr-a2-l2-q2', 'mcq', 'Que se passe-t-il si elle valide son code postal apr\u00e8s 17 heures ?',
                  ['Le colis est livr\u00e9 demain matin', 'Il est d\u00e9pos\u00e9 en point relais vendredi', 'Il retourne chez l\u2019exp\u00e9diteur', 'Elle doit payer 15 euros'], 1, true,
                  'Conditional Branch (sinon)', 'Confirming before 17h gives tomorrow home delivery; otherwise ("sinon") pickup point Friday.'),
                q('fr-a2-l2-q3', 'vf', 'Madame Moreau doit rappeler le service client par t\u00e9l\u00e9phone.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 1, true,
                  'Channel Swap', 'She must confirm online ("sur notre site"), not by phone.')
              ]
            }
          ]
        },
        reading: {
          title: 'Compr\u00e9hension des \u00e9crits',
          instructions: 'Analyze pricing tiers, exceptions, and lexical distinctions.',
          passages: [
            {
              id: 'fr-a2-r1',
              title: 'Document 1 \u2014 Brochure V\u00e9loCit\u00e9',
              genre: 'Brochure',
              text: 'Le forfait annuel V\u00e9loCit\u00e9 co\u00fbte 45 euros et offre les trente premi\u00e8res minutes gratuites sur chaque trajet en v\u00e9lo classique. Pour les v\u00e9los \u00e9lectriques, un suppl\u00e9ment d\u2019un euro s\u2019applique d\u00e8s la premi\u00e8re minute. En cas de retard au-del\u00e0 d\u2019une heure, le tarif double. L\u2019abonnement est rembours\u00e9 \u00e0 50 % par la plupart des employeurs sur pr\u00e9sentation de la facture.',
              questions: [
                q('fr-a2-r1-q1', 'mcq', 'Combien co\u00fbte un trajet de 20 minutes en v\u00e9lo \u00e9lectrique pour un abonn\u00e9 ?',
                  ['0 euro', '1 euro', '2 euros', '22,50 euros'], 1, true,
                  'Tier Distinction', 'Free 30 min applies only to classic bikes; e-bikes add 1 euro from minute 1.'),
                q('fr-a2-r1-q2', 'vf', 'Tous les trajets de moins de 30 minutes sont gratuits quel que soit le v\u00e9lo.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 1, true,
                  'Universal Quantifier', 'Electric bikes incur a 1-euro surcharge immediately.'),
                q('fr-a2-r1-q3', 'match', 'Quel document demander pour le remboursement de l\u2019employeur ?',
                  ['La carte d\u2019identit\u00e9', 'La facture d\u2019abonnement', 'Un justificatif de domicile', 'Le plan des stations'], 1, false,
                  'Detail Match', 'Reimbursement requires presenting the invoice ("la facture").')
              ]
            },
            {
              id: 'fr-a2-r2',
              title: 'Document 2 \u2014 Message entre coll\u00e8gues',
              genre: 'Courriel',
              text: 'Salut Thomas, d\u00e9sol\u00e9 de t\u2019\u00e9crire si tard. Je ne pourrai pas t\u2019aider \u00e0 d\u00e9m\u00e9nager samedi matin car ma s\u0153ur arrive de Bruxelles plus t\u00f4t que pr\u00e9vu. En revanche, je suis libre d\u00e8s 14h30 et je peux emprunter la camionnette de mon oncle si tu as encore des meubles lourds \u00e0 transporter. Tiens-moi au courant ce soir !',
              questions: [
                q('fr-a2-r2-q1', 'mcq', 'Quand l\u2019exp\u00e9diteur peut-il aider Thomas ?',
                  ['Samedi matin', 'Samedi \u00e0 partir de 14h30', 'Dimanche matin', 'Vendredi soir'], 1, true,
                  'Contrast Shift (En revanche)', 'Unavailable Saturday morning, available from 14:30 onward.'),
                q('fr-a2-r2-q2', 'cloze', 'Je peux [___] la camionnette de mon oncle pour transporter tes meubles.',
                  ['pr\u00eater', 'emprunter', 'rendre', 'vendre'], 1, true,
                  'Borrow vs Lend Trap', '"Emprunter" = to borrow from someone; "pr\u00eater" = to lend to someone.'),
                q('fr-a2-r2-q3', 'vf', 'La camionnette appartient \u00e0 l\u2019exp\u00e9diteur du message.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 1, true,
                  'Possession Attribution', 'The van belongs to his uncle ("de mon oncle").')
              ]
            }
          ]
        },
        writing: {
          title: 'Production \u00e9crite',
          instructions: 'Write a polite semi-formal reply (90\u2013130 words) declining an event and offering alternatives.',
          taskType: 'R\u00e9ponse semi-formelle (A2+)',
          prompt: 'Une association culturelle vous invite \u00e0 un atelier de cuisine samedi matin. Vous ne pouvez pas y assister. \u00c9crivez un message pour remercier l\u2019organisatrice, expliquer pr\u00e9cis\u00e9ment la raison de votre emp\u00eachement, proposer deux autres cr\u00e9neaux possibles et poser une question sur les prochaines activit\u00e9s.',
          minWords: 90,
          maxWords: 130,
          checklist: [
            'Polite greeting and thanks for the invitation',
            'Clear apology and specific reason for being unavailable Saturday morning',
            'Two concrete alternative dates or time slots',
            'Question about upcoming workshops + polite closing'
          ],
          expectedConnectors: ['cependant', 'pourtant', 'en revanche', 'car', 'parce que', 'donc', 'mais', 'aussi'],
          grammarMarkers: ['je suis d\u00e9sol', 'je ne pourrai pas', 'je voudrais', 'pourriez-vous', 'malheureusement', 'en revanche'],
          modelAnswer: 'Bonjour Madame Laurent,\n\nJe vous remercie vivement pour votre invitation \u00e0 l\u2019atelier de cuisine de samedi matin. Malheureusement, je ne pourrai pas y participer car je dois accompagner mes parents \u00e0 l\u2019a\u00e9roport tr\u00e8s t\u00f4t ce jour-l\u00e0.\n\nEn revanche, cette activit\u00e9 m\u2019int\u00e9resse beaucoup. Je suis disponible samedi prochain dans l\u2019apr\u00e8s-midi ou bien mercredi soir apr\u00e8s dix-huit heures. Pourriez-vous me dire si l\u2019association organise d\u2019autres ateliers culinaires le mois prochain ?\n\nEncore merci pour votre compr\u00e9hension et \u00e0 tr\u00e8s bient\u00f4t,\nCordialement,\nAlex'
        }
      },

      B1: {
        id: 'fr-B1',
        lang: 'fr',
        level: 'B1',
        code: 'DELF B1',
        authority: 'France \u00c9ducation International',
        diplomaTitle: 'Dipl\u00f4me d\u2019\u00c9tudes en Langue Fran\u00e7aise \u2014 B1',
        hardeningLabel: '+0.5 CEFR (B1+ / B2-)',
        durationMin: 85,
        immersion: true,
        scoringMode: 'delf',
        maxPerSection: 25,
        minSectionScore: 5,
        minTotalPct: 50,
        listening: {
          title: 'Compr\u00e9hension de l\u2019oral',
          instructions: '100 % immersion fran\u00e7aise. Deux \u00e9coutes maximum par document. Rep\u00e9rez les nuances, conditions et critiques implicites.',
          speechRate: 1.02,
          maxPlays: 2,
          tracks: [
            {
              id: 'fr-b1-l1',
              title: 'Document 1 \u2014 Chronique radio : le droit \u00e0 la d\u00e9connexion',
              maxPlays: 2,
              transcript: 'En France, la loi reconna\u00eet le droit \u00e0 la d\u00e9connexion depuis 2017, pourtant une enqu\u00eate r\u00e9cente montre que pr\u00e8s de la moiti\u00e9 des cadres consultent encore leurs courriels le dimanche. Selon la sociologue Claire Verdier, le probl\u00e8me ne vient pas uniquement des sup\u00e9rieurs hi\u00e9rarchiques : beaucoup de salari\u00e9s s\u2019auto-imposent cette disponibilit\u00e9 par peur d\u2019\u00eatre per\u00e7us comme moins impliqu\u00e9s. Des entreprises testent d\u00e9sormais la suspension automatique des serveurs apr\u00e8s vingt heures, mesure jug\u00e9e efficace mais parfois contraignante pour les \u00e9quipes internationales.',
              questions: [
                q('fr-b1-l1-q1', 'mcq', 'Selon Claire Verdier, quelle cause majeure explique les connexions du dimanche ?',
                  ['L\u2019absence de cadre l\u00e9gal en France', 'La pression que les salari\u00e9s s\u2019imposent par crainte d\u2019\u00eatre jug\u00e9s peu impliqu\u00e9s', 'Des primes de week-end tr\u00e8s \u00e9lev\u00e9es', 'Le manque de formation informatique'], 1, true,
                  'Single-Cause Trap', 'She stresses it is NOT only managers: employees self-impose availability out of fear of looking less committed.'),
                q('fr-b1-l1-q2', 'mcq', 'Quelle limite pr\u00e9sente la coupure automatique des serveurs apr\u00e8s 20h ?',
                  ['Elle est jug\u00e9e totalement inefficace', 'Elle g\u00eane les \u00e9quipes travaillant \u00e0 l\u2019international', 'Elle co\u00fbte trop cher aux PME', 'Elle est interdite par la loi de 2017'], 1, true,
                  'Trade-off Detail', 'Effective overall, "mais parfois contraignante pour les \u00e9quipes internationales".'),
                q('fr-b1-l1-q3', 'vf', 'Plus de 80 % des cadres ne lisent jamais leurs messages professionnels le week-end.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 1, true,
                  'Quantifier Flip', 'Nearly half ("pr\u00e8s de la moiti\u00e9") still check emails on Sundays, contradicting ">80% never check".')
              ]
            },
            {
              id: 'fr-b1-l2',
              title: 'Document 2 \u2014 D\u00e9bat local : pi\u00e9tonnisation du centre-ville',
              maxPlays: 2,
              transcript: 'Journaliste : Les commer\u00e7ants redoutent une chute de fr\u00e9quentation si les voitures sont interdites. Maire-adjointe : C\u2019est une inqui\u00e9tude compr\u00e9hensible, n\u00e9anmoins toutes les villes comparables observent une hausse des ventes apr\u00e8s dix-huit mois, \u00e0 condition d\u2019augmenter la fr\u00e9quence des tramways et de maintenir des cr\u00e9neaux matinaux pour les livraisons.',
              questions: [
                q('fr-b1-l2-q1', 'mcq', '\u00c0 quelle condition la pi\u00e9tonnisation stimule-t-elle les ventes ?',
                  ['En supprimant les imp\u00f4ts locaux', 'En renfor\u00e7ant les tramways et les cr\u00e9neaux de livraison matinaux', 'En construisant une autoroute p\u00e9riph\u00e9rique', 'En ouvrant les magasins la nuit'], 1, true,
                  'Conditional Clause', 'Introduced explicitly by "\u00e0 condition de...".'),
                q('fr-b1-l2-q2', 'vf', 'D\u2019apr\u00e8s la maire-adjointe, la hausse des ventes est imm\u00e9diate d\u00e8s le premier mois.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 1, true,
                  'Timeframe Distortion', 'Comparable cities observe sales growth after 18 months ("apr\u00e8s dix-huit mois").'),
                q('fr-b1-l2-q3', 'mcq', 'Quelle posture adopte la maire-adjointe face aux commer\u00e7ants ?',
                  ['Elle rejette leurs arguments sans les \u00e9couter', 'Elle valide leur inqui\u00e9tude tout en apportant des donn\u00e9es comparatives', 'Elle annonce l\u2019abandon du projet', 'Elle demande la fermeture des commerces'], 1, true,
                  'Speaker Tone', '"C\u2019est une inqui\u00e9tude compr\u00e9hensible, n\u00e9anmoins..." balances empathy with evidence.')
              ]
            }
          ]
        },
        reading: {
          title: 'Compr\u00e9hension des \u00e9crits',
          instructions: 'Lisez attentivement les deux extraits et d\u00e9jouez les pi\u00e8ges de nuance et de syntaxe.',
          passages: [
            {
              id: 'fr-b1-r1',
              title: 'Texte 1 \u2014 Vols int\u00e9rieurs et rail',
              genre: 'Article de presse',
              text: 'L\u2019interdiction de certains vols int\u00e9rieurs lorsqu\u2019une alternative ferroviaire de moins de deux heures trente existe a suscit\u00e9 un vif d\u00e9bat. Si ses partisans y voient un symbole fort de sobri\u00e9t\u00e9, plusieurs chercheurs rappellent que la mesure ne concerne que trois liaisons et r\u00e9duit les \u00e9missions a\u00e9riennes nationales de moins de 1 %. Ils soulignent que sans baisse du prix des billets de train, le report modal restera limit\u00e9.',
              questions: [
                q('fr-b1-r1-q1', 'mcq', 'Quelle critique principale formulent les chercheurs ?',
                  ['Les trains sont trop dangereux', 'L\u2019effet climatique reste marginal tant que le train demeure cher', 'La loi supprime tous les vols europ\u00e9ens', 'Les voyageurs refusent la vitesse'], 1, true,
                  'Synthesis Trap', 'Combines the <1% emissions drop with the missing rail fare reduction.'),
                q('fr-b1-r1-q2', 'vf', 'Les chercheurs proposent d\u2019interdire aussi les vols internationaux vers l\u2019Asie.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 2, true,
                  'Scope Creep', 'International flights are never mentioned.'),
                q('fr-b1-r1-q3', 'match', 'Que signifie l\u2019expression \u00ab le report modal \u00bb dans ce contexte ?',
                  ['Le report d\u2019une r\u00e9union', 'Le passage des voyageurs d\u2019un mode de transport \u00e0 un autre', 'L\u2019augmentation des taxes', 'Le retard des trains'], 1, true,
                  'Lexical Precision', 'Modal shift = moving passengers from planes to trains.')
              ]
            },
            {
              id: 'fr-b1-r2',
              title: 'Texte 2 \u2014 T\u00e9moignage sur le mentorat',
              genre: 'Forum professionnel',
              text: 'J\u2019ai rejoint le programme de mentorat de notre entreprise avec scepticisme, craignant une perte de temps suppl\u00e9mentaire. Quoique les deux premi\u00e8res s\u00e9ances aient paru trop formelles, les \u00e9changes avec un coll\u00e8gue d\u2019un autre service m\u2019ont permis de comprendre des enjeux financiers que j\u2019ignorais totalement.',
              questions: [
                q('fr-b1-r2-q1', 'mcq', 'Comment l\u2019opinion de l\u2019auteur a-t-elle \u00e9volu\u00e9 ?',
                  ['D\u2019enthousiaste \u00e0 d\u00e9\u00e7ue', 'De sceptique \u00e0 convaincue', 'Toujours hostile', 'Toujours indiff\u00e9rente'], 1, true,
                  'Attitude Shift', 'Started with skepticism, ended gaining valuable financial insight.'),
                q('fr-b1-r2-q2', 'cloze', '[___] les deux premi\u00e8res s\u00e9ances aient paru trop formelles, le bilan est tr\u00e8s positif.',
                  ['Malgr\u00e9', 'Quoique', 'Parce que', 'Pendant que'], 1, true,
                  'Subjonctif Trigger', '"Aient paru" is Subjonctif Pass\u00e9 -> requires "Quoique" (malgr\u00e9 takes a noun).'),
                q('fr-b1-r2-q3', 'vf', 'Le mentor appartenait exactement au m\u00eame service que l\u2019auteur.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 1, true,
                  'Detail Flip', 'The text states "un coll\u00e8gue d\u2019un autre service".')
              ]
            }
          ]
        },
        writing: {
          title: 'Production \u00e9crite',
          instructions: 'R\u00e9digez un essai structur\u00e9 de 160 \u00e0 200 mots en fran\u00e7ais exclusivement.',
          taskType: 'Essai argument\u00e9 (DELF B1+)',
          prompt: 'De plus en plus d\u2019entreprises imposent un retour au bureau au moins trois jours par semaine, alors que de nombreux salari\u00e9s r\u00e9clament le t\u00e9l\u00e9travail int\u00e9gral. Dans un article destin\u00e9 au forum de votre entreprise, exprimez votre point de vue de mani\u00e8re nuanc\u00e9e en pr\u00e9sentant les avantages, les limites et une proposition concr\u00e8te.',
          minWords: 160,
          maxWords: 200,
          checklist: [
            'Introduction contextualisant le d\u00e9bat t\u00e9l\u00e9travail / pr\u00e9sentiel',
            'Arguments illustr\u00e9s en faveur de la flexibilit\u00e9 et limites du distanciel total',
            'Connecteurs logiques vari\u00e9s (n\u00e9anmoins, en outre, quoique, par cons\u00e9quent)',
            'Conclusion avec proposition concr\u00e8te et \u00e9quilibr\u00e9e'
          ],
          expectedConnectors: ['tout d\u2019abord', 'en outre', 'n\u00e9anmoins', 'cependant', 'toutefois', 'par cons\u00e9quent', 'quoique', 'bien que', 'enfin'],
          grammarMarkers: ['bien qu', 'quoiqu', 'il faudrait', 'permettrait', 'il est essentiel que', 'dont', 'afin de'],
          modelAnswer: 'Le d\u00e9bat autour du retour obligatoire au bureau divise aujourd\u2019hui de nombreuses \u00e9quipes. Tout d\u2019abord, le t\u00e9l\u00e9travail pr\u00e9sente des atouts ind\u00e9niables : il r\u00e9duit le temps de trajet, favorise la concentration sur les t\u00e2ches analytiques et am\u00e9liore l\u2019\u00e9quilibre entre vie professionnelle et personnelle.\n\nN\u00e9anmoins, le travail int\u00e9gralement \u00e0 distance comporte des limites s\u00e9rieuses. En effet, il affaiblit les \u00e9changes informels et complique l\u2019int\u00e9gration des jeunes recrues, dont l\u2019apprentissage d\u00e9pend souvent de l\u2019observation quotidienne. Bien que les outils num\u00e9riques facilitent la coordination, ils ne remplacent pas enti\u00e8rement la coh\u00e9sion cr\u00e9\u00e9e en personne.\n\nPar cons\u00e9quent, plut\u00f4t que d\u2019imposer trois jours rigides \u00e0 tous, il faudrait adopter un mod\u00e8le hybride fond\u00e9 sur deux journ\u00e9es communes d\u00e9di\u00e9es aux ateliers collectifs, tout en laissant les trois autres jours flexibles afin de pr\u00e9server autonomie et efficacit\u00e9.'
        }
      },

      B2: {
        id: 'fr-B2',
        lang: 'fr',
        level: 'B2',
        code: 'DELF B2',
        authority: 'France \u00c9ducation International',
        diplomaTitle: 'Dipl\u00f4me d\u2019\u00c9tudes en Langue Fran\u00e7aise \u2014 B2',
        hardeningLabel: '+0.5 CEFR (B2+ / C1-)',
        durationMin: 105,
        immersion: true,
        scoringMode: 'delf',
        maxPerSection: 25,
        minSectionScore: 5,
        minTotalPct: 50,
        listening: {
          title: 'Compr\u00e9hension de l\u2019oral',
          instructions: 'Immersion totale. Document 1 : 2 \u00e9coutes max. Document 2 (format durci) : 1 seule \u00e9coute.',
          speechRate: 1.08,
          maxPlays: 2,
          tracks: [
            {
              id: 'fr-b2-l1',
              title: 'Document 1 \u2014 Enqu\u00eate : le recrutement algorithmique (2 \u00e9coutes)',
              maxPlays: 2,
              transcript: 'Les logiciels de pr\u00e9s\u00e9lection de CV promettent d\u2019\u00e9liminer les pr\u00e9jug\u00e9s humains et d\u2019acc\u00e9l\u00e9rer le recrutement. Or, un audit men\u00e9 sur douze grandes entreprises r\u00e9v\u00e8le un paradoxe : entra\u00een\u00e9s sur des archives historiques d\u00e9s\u00e9quilibr\u00e9es, ces algorithmes reproduisent, voire amplifient, les biais pass\u00e9s tout en leur donnant une apparence de neutralit\u00e9 math\u00e9matique. L\u2019enjeu n\u2019est donc pas d\u2019interdire l\u2019outil, mais d\u2019imposer une transparence des crit\u00e8res et un contr\u00f4le humain syst\u00e9matique.',
              questions: [
                q('fr-b2-l1-q1', 'mcq', 'Quel paradoxe l\u2019audit met-il en \u00e9vidence ?',
                  ['Les logiciels ralentissent le traitement des candidatures', 'Ils perp\u00e9tuent des biais historiques sous une apparence d\u2019objectivit\u00e9', 'Ils co\u00fbtent plus cher que des entretiens', 'Ils rejettent tous les CV courts'], 1, true,
                  'Paradox Identification', 'Trained on skewed archives, algorithms amplify past bias while appearing mathematically neutral.'),
                q('fr-b2-l1-q2', 'mcq', 'Quelle solution l\u2019extrait pr\u00e9conise-t-il ?',
                  ['Interdire tout logiciel de tri', 'Revenir au recrutement sans CV', 'Exiger la transparence des crit\u00e8res et une supervision humaine', 'Supprimer les archives internes'], 2, true,
                  'Extreme Distractor', 'Explicitly rejects a ban ("n\u2019est pas d\u2019interdire") in favor of transparency + human oversight.'),
                q('fr-b2-l1-q3', 'vf', 'L\u2019audit a \u00e9t\u00e9 command\u00e9 par le minist\u00e8re du Travail.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 2, true,
                  'Unstated Sponsor', 'Only the sample size (12 large firms) is mentioned, not the sponsor.')
              ]
            },
            {
              id: 'fr-b2-l2',
              title: 'Document 2 \u2014 Chronique : sobri\u00e9t\u00e9 num\u00e9rique (1 SEULE \u00c9COUTE)',
              maxPlays: 1,
              transcript: 'On r\u00e9p\u00e8te volontiers que la d\u00e9mat\u00e9rialisation sauve des for\u00eats. C\u2019est oublier l\u2019\u00e9nergie colossale qu\u2019exigent les centres de donn\u00e9es et l\u2019obsolescence pr\u00e9matur\u00e9e des terminaux, responsable de pr\u00e8s des trois quarts de l\u2019empreinte \u00e9cologique du secteur. Plut\u00f4t que de culpabiliser l\u2019utilisateur sur la suppression de ses courriels, l\u2019action la plus efficace consiste \u00e0 allonger la dur\u00e9e de vie des appareils.',
              questions: [
                q('fr-b2-l2-q1', 'mcq', 'Quelle est la source principale de l\u2019empreinte \u00e9cologique du num\u00e9rique ici ?',
                  ['Les courriels non supprim\u00e9s', 'Le renouvellement pr\u00e9matur\u00e9 des appareils (terminaux)', 'L\u2019impression de documents', 'Le Wi-Fi domestique'], 1, true,
                  'Attribution Trap', 'Premature hardware obsolescence accounts for nearly three-quarters of the footprint.'),
                q('fr-b2-l2-q2', 'mcq', 'Que critique implicitement l\u2019intervenant ?',
                  ['Les campagnes culpabilisantes centr\u00e9es sur des gestes mineurs', 'La r\u00e9paration des smartphones', 'Les for\u00eats g\u00e9r\u00e9es durablement', 'Les fournisseurs d\u2019acc\u00e8s'], 0, true,
                  'Implicit Critique', '"Plut\u00f4t que de culpabiliser l\u2019utilisateur sur la suppression de ses courriels..."'),
                q('fr-b2-l2-q3', 'vf', 'Supprimer ses courriels r\u00e9duit l\u2019empreinte du secteur de 75 %.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 1, true,
                  'Number Misattribution', '75% (three-quarters) refers to hardware lifecycle, NOT deleting emails.')
              ]
            }
          ]
        },
        reading: {
          title: 'Compr\u00e9hension des \u00e9crits',
          instructions: 'Analysez la th\u00e8se, les contre-effets et la pr\u00e9cision lexicale des deux textes argumentatifs.',
          passages: [
            {
              id: 'fr-b2-r1',
              title: 'Texte 1 \u2014 Ville compacte et qualit\u00e9 de vie',
              genre: 'Tribune',
              text: 'Face \u00e0 l\u2019artificialisation des sols, les urbanistes pr\u00f4nent la ville compacte, moins \u00e9nergivore gr\u00e2ce aux r\u00e9seaux collectifs. Toutefois, la densit\u00e9 subie, d\u00e9pourvue d\u2019espaces verts et de mixit\u00e9 fonctionnelle, alimente le rejet des habitants et favorise l\u2019\u00e9talement p\u00e9riurbain qu\u2019elle entendait combattre. La r\u00e9ussite repose moins sur le nombre d\u2019habitants au kilom\u00e8tre carr\u00e9 que sur la qualit\u00e9 architecturale et l\u2019acc\u00e8s aux services de proximit\u00e9.',
              questions: [
                q('fr-b2-r1-q1', 'mcq', 'Quel effet pervers produit une densit\u00e9 mal am\u00e9nag\u00e9e ?',
                  ['Elle supprime les transports collectifs', 'Elle encourage l\u2019exode vers la p\u00e9riph\u00e9rie', 'Elle diminue le prix des terrains agricoles', 'Elle emp\u00eache toute construction neuve'], 1, true,
                  'Boomerang Effect', 'Poorly planned density fuels sprawl ("l\u2019\u00e9talement p\u00e9riurbain") that it sought to fight.'),
                q('fr-b2-r1-q2', 'mcq', 'Quelle est la th\u00e8se centrale du texte ?',
                  ['La ville compacte est un \u00e9chec total', 'La qualit\u00e9 urbaine prime sur la seule densit\u00e9 d\u00e9mographique', 'Il faut supprimer les parcs pour loger plus de monde', 'Les maisons individuelles consomment moins d\u2019\u00e9nergie'], 1, true,
                  'Main Thesis', '"repose moins sur le nombre d\u2019habitants... que sur la qualit\u00e9 architecturale..."'),
                q('fr-b2-r1-q3', 'vf', 'Selon l\u2019auteur, toute forme de densit\u00e9 provoque syst\u00e9matiquement le rejet des citadins.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 1, true,
                  'Overgeneralization', 'Only "la densit\u00e9 subie" lacking parks and services triggers rejection.')
              ]
            },
            {
              id: 'fr-b2-r2',
              title: 'Texte 2 \u2014 Formation continue et automatisation',
              genre: 'Analyse \u00e9conomique',
              text: 'Alors que la dur\u00e9e de vie d\u2019une comp\u00e9tence technique se r\u00e9duit, la formation continue reste paradoxalement accapar\u00e9e par les salari\u00e9s les plus dipl\u00f4m\u00e9s. Faute d\u2019accompagnement personnalis\u00e9, les dispositifs de financement individuel peinent \u00e0 toucher ceux dont l\u2019emploi est le plus expos\u00e9 \u00e0 l\u2019automatisation.',
              questions: [
                q('fr-b2-r2-q1', 'mcq', 'Quel public reste \u00e0 l\u2019\u00e9cart des financements actuels ?',
                  ['Les cadres dipl\u00f4m\u00e9s', 'Les salari\u00e9s moins qualifi\u00e9s les plus menac\u00e9s par l\u2019automatisation', 'Les formateurs ind\u00e9pendants', 'Les \u00e9tudiants en master'], 1, true,
                  'Implicit Group', 'Graduates capture training while automation-exposed workers are missed.'),
                q('fr-b2-r2-q2', 'cloze', '[___] d\u2019accompagnement personnalis\u00e9, les dispositifs peinent \u00e0 atteindre leur cible.',
                  ['Gr\u00e2ce', 'Faute', 'Quoique', 'Malgr\u00e9 que'], 1, true,
                  'Prepositional Precision', '"Faute de + noun (no article)" = for lack of.'),
                q('fr-b2-r2-q3', 'match', 'Dans le texte, \u00ab accapar\u00e9e par \u00bb signifie :',
                  ['Rejet\u00e9e par', 'Capt\u00e9e majoritairement par', 'Supprim\u00e9e par', 'Critiqu\u00e9e par'], 1, true,
                  'Lexical Nuance', '"Accaparer" = to monopolize / capture disproportionately.')
              ]
            }
          ]
        },
        writing: {
          title: 'Production \u00e9crite',
          instructions: 'R\u00e9digez une lettre formelle argument\u00e9e (250\u2013300 mots) en respectant les codes de la correspondance administrative.',
          taskType: 'Lettre formelle argument\u00e9e (DELF B2+)',
          prompt: 'La mairie de votre ville envisage de fermer l\u2019annexe historique de la biblioth\u00e8que de quartier pour la transformer en espace de coworking priv\u00e9 payant. En tant que repr\u00e9sentant(e) d\u2019une association d\u2019habitants, \u00e9crivez une lettre formelle au maire pour contester ce projet, en exposant des arguments sociaux et culturels structur\u00e9s ainsi qu\u2019une solution de compromis viable.',
          minWords: 250,
          maxWords: 300,
          checklist: [
            'Formules d\u2019appel et de politesse administratives rigoureuses',
            'Expos\u00e9 clair du constat et des enjeux sociaux/culturels',
            'R\u00e9futation nuanc\u00e9e de l\u2019argument budg\u00e9taire + proposition de compromis',
            'Emploi du subjonctif, de la concession et d\u2019un lexique soutenu (enjeu, p\u00e9rennit\u00e9, clivage)'
          ],
          expectedConnectors: ['toutefois', 'n\u00e9anmoins', 'en outre', 'faute de', 'par le biais de', 'en revanche', 'par cons\u00e9quent', 'bien que', 'or'],
          grammarMarkers: ['bien que', 'afin que', 'il conviendrait', 'je vous prie d\u2019agr\u00e9er', 'remet en question', 'dont', 'l\u2019enjeu'],
          modelAnswer: 'Monsieur le Maire,\n\nC\u2019est avec une vive pr\u00e9occupation que notre association d\u2019habitants a pris connaissance du projet visant \u00e0 remplacer l\u2019annexe historique de la biblioth\u00e8que municipale par un espace de coworking priv\u00e9. Si nous comprenons les contraintes budg\u00e9taires qui p\u00e8sent sur la commune, cette orientation soul\u00e8ve un enjeu social majeur.\n\nEn premier lieu, cette annexe demeure l\u2019un des rares lieux gratuits et interg\u00e9n\u00e9rationnels du quartier. Les lyc\u00e9ens y pr\u00e9parent leurs examens dans le calme, tandis que les personnes \u00e2g\u00e9es y trouvent un acc\u00e8s accompagn\u00e9 aux services num\u00e9riques. Faute d\u2019un tel espace ouvert \u00e0 tous, la privatisation accentuerait le clivage entre les actifs pouvant financer un abonnement et les publics plus vuln\u00e9rables.\n\nEn outre, bien que l\u2019attractivit\u00e9 \u00e9conomique constitue un objectif l\u00e9gitime, rien n\u2019impose d\u2019opposer dynamisme professionnel et acc\u00e8s \u00e0 la culture. Une solution de compromis para\u00eet tout \u00e0 fait r\u00e9alisable : il conviendrait de r\u00e9am\u00e9nager le premier \u00e9tage en salles de travail r\u00e9servables \u00e0 tarif mod\u00e9r\u00e9 pour les ind\u00e9pendants, tout en pr\u00e9servant au rez-de-chauss\u00e9e la gratuit\u00e9 du fonds documentaire et des ateliers citoyens. Ce mod\u00e8le hybride assurerait la p\u00e9rennit\u00e9 financi\u00e8re du b\u00e2timent sans sacrifier sa vocation publique.\n\nNous sollicitons ainsi une rencontre afin que les riverains puissent contribuer \u00e0 cette r\u00e9flexion avant le vote du conseil municipal.\n\nDans l\u2019attente de votre r\u00e9ponse, je vous prie d\u2019agr\u00e9er, Monsieur le Maire, l\u2019expression de ma haute consid\u00e9ration.\nAlex, pour le collectif des riverains'
        }
      },

      C1: {
        id: 'fr-C1',
        lang: 'fr',
        level: 'C1',
        code: 'DALF C1',
        authority: 'France \u00c9ducation International',
        diplomaTitle: 'Dipl\u00f4me Approfondi de Langue Fran\u00e7aise \u2014 C1',
        hardeningLabel: '+0.5 CEFR (C1+ / C2-)',
        durationMin: 130,
        immersion: true,
        scoringMode: 'delf',
        maxPerSection: 25,
        minSectionScore: 5,
        minTotalPct: 50,
        listening: {
          title: 'Compr\u00e9hension de l\u2019oral (Format DALF)',
          instructions: 'Exigence DALF C1 durcie : 1 SEULE \u00c9COUTE autoris\u00e9e sur les deux documents acad\u00e9miques (d\u00e9bit rapide).',
          speechRate: 1.14,
          maxPlays: 1,
          tracks: [
            {
              id: 'fr-c1-l1',
              title: 'Document 1 \u2014 Conf\u00e9rence : \u00e9conomie de l\u2019attention (1 \u00c9COUTE)',
              maxPlays: 1,
              transcript: 'Parler d\u2019\u00e9conomie de l\u2019attention laisse entendre que notre vigilance serait un capital homog\u00e8ne que l\u2019on pourrait simplement mieux r\u00e9partir. Or, les neurosciences d\u00e9montrent que la fragmentation r\u00e9p\u00e9t\u00e9e par les micro-notifications n\u2019ampute pas seulement le temps disponible : elle alt\u00e8re la capacit\u00e9 m\u00eame d\u2019approfondissement, cr\u00e9ant ce que certains chercheurs nomment un r\u00e9sidu attentionnel. S\u2019affranchir de cette captation exige donc moins une discipline h\u00e9ro\u00efque individuelle qu\u2019une refonte juridique des interfaces con\u00e7ues pour maximiser le temps d\u2019\u00e9cran.',
              questions: [
                q('fr-c1-l1-q1', 'mcq', 'Pourquoi la conf\u00e9renci\u00e8re juge-t-elle la m\u00e9taphore du \u00ab capital \u00bb r\u00e9ductrice ?',
                  ['Parce que l\u2019attention n\u2019a aucune valeur \u00e9conomique', 'Parce que la fragmentation alt\u00e8re la qualit\u00e9 cognitive et non seulement la quantit\u00e9 de temps', 'Parce que les notifications am\u00e9liorent la m\u00e9moire courte', 'Parce que les neurosciences rejettent la notion de temps'], 1, true,
                  'Conceptual Precision', 'Distinguishes quantitative time allocation from qualitative cognitive degradation ("r\u00e9sidu attentionnel").'),
                q('fr-c1-l1-q2', 'mcq', 'Quel levier d\u2019action privil\u00e9gie-t-elle en conclusion ?',
                  ['La seule volont\u00e9 individuelle des usagers', 'Des formations de gestion du temps', 'Une r\u00e9gulation juridique de la conception des interfaces', 'La suppression d\u2019Internet au travail'], 2, true,
                  'Comparative Structure (moins... que)', '"moins une discipline individuelle qu\u2019une refonte juridique des interfaces".'),
                q('fr-c1-l1-q3', 'vf', 'Le r\u00e9sidu attentionnel s\u2019efface instantan\u00e9ment d\u00e8s qu\u2019on ferme la notification.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 1, true,
                  'Implied Meaning', 'Calling it a "residue" that impairs deep thought directly contradicts instant disappearance.')
              ]
            },
            {
              id: 'fr-c1-l2',
              title: 'Document 2 \u2014 Table ronde : au-del\u00e0 du PIB (1 \u00c9COUTE)',
              maxPlays: 1,
              transcript: 'L\u2019indicateur du PIB a \u00e9t\u00e9 con\u00e7u au vingti\u00e8me si\u00e8cle pour mesurer la production marchande, nullement le bien-\u00eatre collectif. Son maintien comme boussole exclusive conduit \u00e0 une aporie : une catastrophe climatique qui g\u00e9n\u00e8re des travaux de reconstruction gonfle statistiquement la croissance. N\u00e9anmoins, remplacer le PIB par une myriade d\u2019indices composites risque d\u2019obscurcir le d\u00e9bat d\u00e9mocratique si leur pond\u00e9ration reste opaque.',
              questions: [
                q('fr-c1-l2-q1', 'mcq', 'Quelle fonction rh\u00e9torique remplit l\u2019exemple de la catastrophe climatique ?',
                  ['Montrer que la croissance finance la pr\u00e9vention', 'Illustrer l\u2019aporie d\u2019un indicateur qui comptabilise positivement la destruction reconstruite', 'D\u00e9montrer que les statistiques sont toujours fausses', 'Critiquer le secteur du b\u00e2timent'], 1, true,
                  'Rhetorical Function', 'Demonstrates the logical impasse ("aporie") of treating disaster reconstruction as pure welfare gain.'),
                q('fr-c1-l2-q2', 'mcq', 'Quelle r\u00e9serve l\u2019intervenant \u00e9met-il sur les indices alternatifs ?',
                  ['Ils ignorent la production industrielle', 'Une pond\u00e9ration opaque peut nuire \u00e0 la transparence d\u00e9mocratique', 'Ils sont ill\u00e9gaux en Europe', 'Ils varient chaque semaine'], 1, true,
                  'Concessive Caveat', '"N\u00e9anmoins... risque d\u2019obscurcir le d\u00e9bat d\u00e9mocratique si leur pond\u00e9ration reste opaque."'),
                q('fr-c1-l2-q3', 'vf', 'L\u2019intervenant propose de confier les nouveaux indices aux banques centrales.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 2, true,
                  'Unstated Proposal', 'Central banks are never mentioned.')
              ]
            }
          ]
        },
        reading: {
          title: 'Compr\u00e9hension des \u00e9crits (Sciences humaines)',
          instructions: 'D\u00e9codez les m\u00e9taphores, les implicites et la syntaxe soutenue.',
          passages: [
            {
              id: 'fr-c1-r1',
              title: 'Texte 1 \u2014 Patrimoine et mus\u00e9ification urbaine',
              genre: 'Essai d\u2019urbanisme',
              text: 'La patrimonialisation \u00e0 outrance trahit parfois une angoisse du pr\u00e9sent plus qu\u2019un amour v\u00e9ritable du pass\u00e9. En figeant des quartiers entiers sous cloche mus\u00e9ale, les municipalit\u00e9s chassent paradoxalement les artisans et les usages populaires qui leur conf\u00e9raient leur vitalit\u00e9 intrins\u00e8que. Pr\u00e9server sans mus\u00e9ifier suppose d\u2019accepter que la ville demeure un palimpseste vivant, o\u00f9 l\u2019architecture contemporaine dialogue avec l\u2019h\u00e9ritage au lieu de le pasticher.',
              questions: [
                q('fr-c1-r1-q1', 'mcq', 'Que d\u00e9signe la m\u00e9taphore du \u00ab palimpseste vivant \u00bb ?',
                  ['Un centre historique r\u00e9serv\u00e9 aux touristes', 'Un espace en r\u00e9\u00e9criture continue articulant strates anciennes et cr\u00e9ations contemporaines', 'Une copie int\u00e9grale du pass\u00e9', 'L\u2019effacement total des monuments'], 1, true,
                  'Metaphor Decoding', 'A palimpsest carries older writing beneath new layers \u2014 dialogue rather than freezing.'),
                q('fr-c1-r1-q2', 'mcq', 'Que stigmatise l\u2019auteur \u00e0 travers le verbe \u00ab pasticher \u00bb ?',
                  ['L\u2019imitation artificielle et st\u00e9rile d\u2019un style ancien', 'La r\u00e9novation \u00e9nerg\u00e9tique', 'L\u2019installation d\u2019artisans', 'La gratuit\u00e9 des mus\u00e9es'], 0, true,
                  'Connotation Trap', '"Pasticher" contrasts negatively with authentic architectural "dialogue".'),
                q('fr-c1-r1-q3', 'vf', 'L\u2019auteur recommande de d\u00e9molir les quartiers historiques pour favoriser l\u2019artisanat.',
                  ['Vrai', 'Faux', 'Non mentionn\u00e9'], 1, true,
                  'False Dichotomy', 'He advocates "pr\u00e9server sans mus\u00e9ifier", not demolition.')
              ]
            },
            {
              id: 'fr-c1-r2',
              title: 'Texte 2 \u2014 Traduction neuronale et diversit\u00e9 idiomatique',
              genre: 'Dossier linguistique',
              text: 'Si les traducteurs neuronaux excellent dans les corpus techniques standardis\u00e9s, ils tendent \u00e0 lisser les asp\u00e9rit\u00e9s stylistiques et les sous-entendus culturels qui apparaissent en filigrane dans un texte litt\u00e9raire. En outre, l\u2019homog\u00e9n\u00e9isation lexicale induite par des mod\u00e8les statistiques appauvrit la diversit\u00e9 idiomatique, \u00e0 moins qu\u2019un traducteur humain n\u2019exerce un regard critique constant.',
              questions: [
                q('fr-c1-r2-q1', 'mcq', 'Quel risque linguistique majeur le texte souligne-t-il ?',
                  ['La lenteur des logiciels neuronaux', 'L\u2019uniformisation lexicale et la perte de nuances stylistiques', 'La disparition des notices techniques', 'L\u2019exc\u00e8s d\u2019expressions r\u00e9gionales'], 1, true,
                  'Core Risk', 'Smoothing stylistic edges + statistical lexical homogenization impoverish idiomatic diversity.'),
                q('fr-c1-r2-q2', 'cloze', 'La diversit\u00e9 idiomatique s\u2019appauvrira, [___] un traducteur humain n\u2019exerce un regard critique.',
                  ['apr\u00e8s qu\u2019', '\u00e0 moins qu\u2019', 'bien qu\u2019', 'tandis qu\u2019'], 1, true,
                  'C1 Expletive Ne + Subjonctif', '"\u00e0 moins que + ne expl\u00e9tif + subjonctif" expresses the sole condition preventing impoverishment.'),
                q('fr-c1-r2-q3', 'match', 'Que signifie \u00ab apparaissent en filigrane \u00bb ?',
                  ['Sont supprim\u00e9s par l\u2019\u00e9diteur', 'Transparaissent implicitement entre les lignes', 'Figurent dans le titre principal', 'Sont traduits mot \u00e0 mot'], 1, true,
                  'C1 Idiom', 'Literally "as a watermark" \u2014 subtly implied beneath the surface.')
              ]
            }
          ]
        },
        writing: {
          title: 'Production \u00e9crite (Essai argument\u00e9 DALF C1)',
          instructions: 'R\u00e9digez une r\u00e9flexion probl\u00e9matis\u00e9e de 280 \u00e0 360 mots en mobilisant un registre acad\u00e9mique soutenu.',
          taskType: 'Essai argument\u00e9 C1+',
          prompt: '\u00ab L\u2019efficacit\u00e9 algorithmique et l\u2019automatisation nous lib\u00e8rent-elles du travail r\u00e9p\u00e9titif, ou \u00e9rodent-elles insidieusement notre capacit\u00e9 de jugement autonome ? \u00bb R\u00e9digez un essai argument\u00e9 structur\u00e9 (probl\u00e9matique, th\u00e8se nuanc\u00e9e, antith\u00e8se, d\u00e9passement) destin\u00e9 \u00e0 une revue de sciences humaines.',
          minWords: 280,
          maxWords: 360,
          checklist: [
            'Probl\u00e9matisation d\u00e9passant la dichotomie simpliste progr\u00e8s/d\u00e9clin',
            'Plan dialectique fluide (apport technique / risques d\u2019\u00e9rosion cognitive / d\u00e9passement)',
            'Connecteurs C1 (\u00e0 l\u2019aune de, force est de constater, en filigrane, \u00e0 moins que)',
            'Exemples pr\u00e9cis et conclusion ouvrant sur la gouvernance ou la formation'
          ],
          expectedConnectors: ['or', 'n\u00e9anmoins', 'toutefois', 'en outre', 'd\u00e8s lors', 'force est de constater', '\u00e0 l\u2019aune de', 'par cons\u00e9quent', 'en somme'],
          grammarMarkers: ['sous-tend', 's\u2019affranchir', 'dichotomie', 'il convient de', 'bien qu', '\u00e0 moins qu', 'en filigrane', 'paradigme'],
          modelAnswer: '\u00c0 l\u2019aune de l\u2019essor fulgurant des syst\u00e8mes automatis\u00e9s, le d\u00e9bat public tend \u00e0 s\u2019enfermer dans une dichotomie st\u00e9rile entre promesse d\u2019\u00e9mancipation et crainte d\u2019une d\u00e9possession cognitive. Or, la question v\u00e9ritable n\u2019est pas de savoir si l\u2019algorithme surpasse l\u2019humain dans le calcul, mais dans quelle mesure la d\u00e9l\u00e9gation syst\u00e9matique transforme la nature m\u00eame de notre discernement.\n\nForce est de constater que l\u2019automatisation constitue un levier consid\u00e9rable lorsqu\u2019elle prend en charge des t\u00e2ches r\u00e9p\u00e9titives : tri de donn\u00e9es comptables, d\u00e9tection pr\u00e9coce d\u2019anomalies m\u00e9dicales ou traduction de notices standardis\u00e9es. En s\u2019affranchissant de cette charge m\u00e9canique, le professionnel peut th\u00e9oriquement consacrer davantage de ressources \u00e0 l\u2019analyse strat\u00e9gique et \u00e0 la cr\u00e9ation.\n\nToutefois, un risque plus subtil appara\u00eet en filigrane : la d\u00e9sapprentissage silencieux. Le jugement critique ne surgit pas ex nihilo ; il se forge pr\u00e9cis\u00e9ment par la confrontation r\u00e9p\u00e9t\u00e9e \u00e0 la mati\u00e8re brute, aux erreurs et aux nuances contextuelles. Lorsqu\u2019un mod\u00e8le statistique livre une synth\u00e8se d\u00e9j\u00e0 liss\u00e9e, l\u2019utilisateur perd progressivement les rep\u00e8res qui lui permettraient d\u2019en rep\u00e9rer les biais ou les angles morts. En outre, l\u2019apparente neutralit\u00e9 math\u00e9matique de l\u2019outil incite \u00e0 la paresse intellectuelle, \u00e0 moins qu\u2019une culture du doute ne soit activement entretenue.\n\nD\u00e8s lors, il convient de d\u00e9passer l\u2019opposition entre efficacit\u00e9 et autonomie en repensant la formation et la gouvernance technique. Pr\u00e9server le discernement humain suppose d\u2019imposer la transparence des crit\u00e8res qui sous-tendent les recommandations algorithmiques et de maintenir des espaces d\u2019apprentissage sans assistance. En somme, la machine ne lib\u00e8re v\u00e9ritablement l\u2019esprit que si l\u2019humain demeure capable d\u2019en contester le verdict.'
        }
      }
    },

    /* ======================================================================
     * GERMAN: GOETHE-ZERTIFIKAT A1 - B2 (Modular: >= 60/100 per module)
     * ====================================================================== */
    de: {
      A1: {
        id: 'de-A1',
        lang: 'de',
        level: 'A1',
        code: 'Goethe-Zertifikat A1',
        authority: 'Goethe-Institut',
        diplomaTitle: 'Goethe-Zertifikat A1: Start Deutsch 1',
        hardeningLabel: '+0.5 CEFR (A1+ / A2-)',
        durationMin: 55,
        immersion: false,
        scoringMode: 'goethe',
        maxPerSection: 100,
        minSectionScore: 60,
        minTotalPct: 60,
        listening: {
          title: 'H\u00f6ren',
          instructions: 'Max 2 plays per audio. Watch carefully for revised opening hours and exclusions.',
          speechRate: 0.92,
          maxPlays: 2,
          tracks: [
            {
              id: 'de-a1-l1',
              title: 'Teil 1 \u2014 Anrufbeantworter Arztpraxis',
              maxPlays: 2,
              transcript: 'Praxis Doktor Weber, guten Tag. Unsere Praxis ist am Mittwoch wegen einer Fortbildung erst ab 14 Uhr ge\u00f6ffnet. Am Freitag schlie\u00dfen wir bereits um 12 Uhr. F\u00fcr Rezepte brauchen Sie keinen Termin, bringen Sie aber bitte unbedingt Ihre Gesundheitskarte mit.',
              questions: [
                q('de-a1-l1-q1', 'mcq', 'Ab wann ist die Praxis am Mittwoch ge\u00f6ffnet?',
                  ['Ab 8 Uhr', 'Ab 12 Uhr', 'Erst ab 14 Uhr', 'Mittwochs ist geschlossen'], 2, true,
                  'Time Shift', '"erst ab 14 Uhr" = not until 2 PM due to training.'),
                q('de-a1-l1-q2', 'vf', 'F\u00fcr ein Rezept muss man vorher einen Termin machen.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 1, true,
                  'Negation (keinen)', '"F\u00fcr Rezepte brauchen Sie keinen Termin."'),
                q('de-a1-l1-q3', 'mcq', 'Was muss der Patient unbedingt mitbringen?',
                  ['Einen Ausweis', 'Bargeld', 'Die Gesundheitskarte', 'Alte Medikamente'], 2, false,
                  'Requirement', 'Bring the health insurance card ("Gesundheitskarte").')
              ]
            },
            {
              id: 'de-a1-l2',
              title: 'Teil 2 \u2014 Durchsage im Supermarkt',
              maxPlays: 2,
              transcript: 'Liebe Kundinnen und Kunden, heute gibt es frische \u00c4pfel aus der Region f\u00fcr nur 1,99 Euro pro Kilo. Das Angebot gilt aber nicht f\u00fcr Bio-\u00c4pfel. Au\u00dferdem schlie\u00dft unsere B\u00e4ckerei heute ausnahmsweise schon um 19 Uhr, der Supermarkt bleibt wie immer bis 20 Uhr ge\u00f6ffnet.',
              questions: [
                q('de-a1-l2-q1', 'vf', 'Bio-\u00c4pfel kosten heute auch 1,99 Euro pro Kilo.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 1, true,
                  'Exclusion Trap', '"Das Angebot gilt aber nicht f\u00fcr Bio-\u00c4pfel."'),
                q('de-a1-l2-q2', 'mcq', 'Bis wann kann man heute im Supermarkt einkaufen?',
                  ['Bis 18 Uhr', 'Bis 19 Uhr', 'Bis 20 Uhr', 'Bis 21 Uhr'], 2, true,
                  'Split Hours Trap', '19 Uhr is ONLY the bakery; the supermarket stays open until 20 Uhr.'),
                q('de-a1-l2-q3', 'vf', 'Morgen bleibt der Supermarkt wegen Umbau geschlossen.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 2, true,
                  'Unstated Info', 'Tomorrow is never mentioned in the announcement.')
              ]
            }
          ]
        },
        reading: {
          title: 'Lesen',
          instructions: 'Check hidden fees, schedules, and German word-order traps.',
          passages: [
            {
              id: 'de-a1-r1',
              title: 'Text 1 \u2014 Aushang Sprachschule',
              genre: 'Aushang',
              text: 'Intensivkurs Deutsch A2: Montag bis Donnerstag von 9:00 bis 12:30 Uhr. Kursgeb\u00fchr: 290 Euro pro Monat. Das Lehrbuch ist nicht im Preis enthalten und kostet 24 Euro. Anmeldung pers\u00f6nlich im B\u00fcro oder online bis zum 28. Mai.',
              questions: [
                q('de-a1-r1-q1', 'mcq', 'Wie viel zahlt man im ersten Monat inklusive Lehrbuch?',
                  ['266 Euro', '290 Euro', '314 Euro', '324 Euro'], 2, true,
                  'Fee Calculation', '290 EUR course + 24 EUR textbook (not included) = 314 EUR.'),
                q('de-a1-r1-q2', 'vf', 'Der Unterricht findet von Montag bis Freitag statt.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 1, true,
                  'Day Range Trap', 'Only Monday to Thursday ("Montag bis Donnerstag").'),
                q('de-a1-r1-q3', 'match', 'Wie kann man sich f\u00fcr den Kurs anmelden?',
                  ['Nur am Telefon', 'Pers\u00f6nlich im B\u00fcro oder online', 'Erst am ersten Kurstag', 'Nur per Brief'], 1, false,
                  'Channel Match', 'In person at the office or online by May 28.')
              ]
            },
            {
              id: 'de-a1-r2',
              title: 'Text 2 \u2014 Nachricht von Lena',
              genre: 'E-Mail',
              text: 'Hallo Jonas, mein Zug aus Hamburg hat leider 40 Minuten Versp\u00e4tung. Ich komme also nicht um 17:15 Uhr, sondern erst gegen 17:55 Uhr am Hauptbahnhof an. Warte bitte nicht am Gleis, es ist sehr kalt. Geh lieber schon ins Caf\u00e9 neben dem Ausgang Nord!',
              questions: [
                q('de-a1-r2-q1', 'mcq', 'Wann kommt Lena wahrscheinlich am Hauptbahnhof an?',
                  ['Um 17:15 Uhr', 'Um 17:40 Uhr', 'Gegen 17:55 Uhr', 'Um 18:15 Uhr'], 2, true,
                  'Revised Time', '17:15 is the original schedule; delayed arrival is ~17:55.'),
                q('de-a1-r2-q2', 'cloze', 'Leider [___] mein Zug heute 40 Minuten Versp\u00e4tung.',
                  ['hat', 'ist', 'haben', 'wird'], 0, true,
                  'V2 + Collocation', 'German uses "Versp\u00e4tung haben" + V2 inversion after "Leider".'),
                q('de-a1-r2-q3', 'vf', 'Jonas soll direkt am Gleis auf Lena warten.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 1, true,
                  'Negated Imperative', '"Warte bitte nicht am Gleis" \u2014 she tells him to go to the cafe instead.')
              ]
            }
          ]
        },
        writing: {
          title: 'Schreiben',
          instructions: 'Write a polite hotel inquiry email in German (50\u201380 words).',
          taskType: 'Formelle E-Mail (A1+)',
          prompt: 'Sie m\u00f6chten vom 12. bis 15. Oktober in M\u00fcnchen ein Einzelzimmer buchen. Schreiben Sie eine E-Mail an das Hotel Bergblick: nennen Sie das Datum und die Anzahl der N\u00e4chte, fragen Sie nach dem Preis inklusive Fr\u00fchst\u00fcck und fragen Sie, ob eine Anreise nach 21 Uhr m\u00f6glich ist.',
          minWords: 50,
          maxWords: 80,
          checklist: [
            'Formal greeting (Sehr geehrte Damen und Herren)',
            'Exact dates (12.\u201315. Oktober) and room type (Einzelzimmer)',
            'Question about price including breakfast',
            'Question about late check-in after 21:00 + formal closing'
          ],
          expectedConnectors: ['und', 'aber', 'oder', 'denn', 'deshalb', 'au\u00dferdem'],
          grammarMarkers: ['sehr geehrte', 'ich m\u00f6chte', 'k\u00f6nnen sie', 'mit freundlichen gr\u00fc\u00dfen', 'wie viel kostet'],
          modelAnswer: 'Sehr geehrte Damen und Herren,\n\nich m\u00f6chte vom 12. bis 15. Oktober (drei N\u00e4chte) ein Einzelzimmer in Ihrem Hotel buchen. Wie viel kostet das Zimmer pro Nacht inklusive Fr\u00fchst\u00fcck? Au\u00dferdem kommt mein Zug erst sp\u00e4t in M\u00fcnchen an. Ist eine Anreise nach 21 Uhr m\u00f6glich? Ich freue mich auf Ihre schnelle Antwort.\n\nMit freundlichen Gr\u00fc\u00dfen\nAlex'
        }
      },

      A2: {
        id: 'de-A2',
        lang: 'de',
        level: 'A2',
        code: 'Goethe-Zertifikat A2',
        authority: 'Goethe-Institut',
        diplomaTitle: 'Goethe-Zertifikat A2',
        hardeningLabel: '+0.5 CEFR (A2+ / B1-)',
        durationMin: 65,
        immersion: false,
        scoringMode: 'goethe',
        maxPerSection: 100,
        minSectionScore: 60,
        minTotalPct: 60,
        listening: {
          title: 'H\u00f6ren',
          instructions: 'Max 2 plays per audio. Pay attention to contrasts (allerdings, deshalb, obwohl).',
          speechRate: 0.97,
          maxPlays: 2,
          tracks: [
            {
              id: 'de-a2-l1',
              title: 'Teil 1 \u2014 Radiobeitrag: Reparatur-Caf\u00e9',
              maxPlays: 2,
              transcript: 'Jeden ersten Samstag im Monat \u00f6ffnet das Reparatur-Caf\u00e9 im Stadtteilzentrum. Ehrenamtliche Techniker helfen kostenlos bei defekten Kaffeemaschinen, Fahrr\u00e4dern oder Lampen. Ersatzteile m\u00fcssen die Besucher allerdings selbst bezahlen, und Fernseher werden aus Sicherheitsgr\u00fcnden nicht angenommen.',
              questions: [
                q('de-a2-l1-q1', 'mcq', 'Wof\u00fcr m\u00fcssen die Besucher bezahlen?',
                  ['F\u00fcr die Beratung', 'F\u00fcr ben\u00f6tigte Ersatzteile', 'F\u00fcr den Eintritt', 'F\u00fcr die Arbeitszeit'], 1, true,
                  'Cost Boundary', 'Labor is free ("kostenlos"), HOWEVER ("allerdings") spare parts must be paid for.'),
                q('de-a2-l1-q2', 'mcq', 'Welches Ger\u00e4t wird NICHT repariert?',
                  ['Eine Kaffeemaschine', 'Ein Fahrrad', 'Eine Lampe', 'Ein Fernseher'], 3, true,
                  'Safety Exclusion', 'TVs ("Fernseher") are rejected for safety reasons.'),
                q('de-a2-l1-q3', 'vf', 'Das Reparatur-Caf\u00e9 \u00f6ffnet jeden Samstag im Monat.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 1, true,
                  'Frequency Trap', 'Only on the FIRST Saturday of each month ("Jeden ersten Samstag").')
              ]
            },
            {
              id: 'de-a2-l2',
              title: 'Teil 2 \u2014 Gespr\u00e4ch unter Kollegen',
              maxPlays: 2,
              transcript: 'Kollegin: F\u00e4hrst du morgen mit dem Auto zur Konferenz nach K\u00f6ln? Kollege: Eigentlich wollte ich das, aber auf der Autobahn gibt es eine gro\u00dfe Baustelle. Deshalb nehme ich den ICE um 7:30 Uhr. Die Firma bezahlt das Ticket, obwohl die zweite Klasse schon fast voll ist.',
              questions: [
                q('de-a2-l2-q1', 'mcq', 'Welches Verkehrsmittel w\u00e4hlt der Kollege f\u00fcr morgen?',
                  ['Das eigene Auto', 'Den ICE-Zug', 'Einen Mietwagen', 'Das Flugzeug'], 1, true,
                  'Plan Change', '"Eigentlich wollte ich..." signals an abandoned plan; he takes the ICE.'),
                q('de-a2-l2-q2', 'mcq', 'Warum f\u00e4hrt er nicht mit dem Auto?',
                  ['Das Auto ist in der Werkstatt', 'Wegen einer gro\u00dfen Baustelle auf der Autobahn', 'Weil die Firma das Benzin nicht zahlt', 'Weil er keinen F\u00fchrerschein hat'], 1, false,
                  'Cause', 'Roadworks ("gro\u00dfe Baustelle") on the Autobahn forced the switch.'),
                q('de-a2-l2-q3', 'vf', 'Der Kollege hat ein Ticket f\u00fcr die erste Klasse reserviert.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 2, true,
                  'Unstated Inference', 'He mentions 2nd class is nearly full, not that he booked 1st class.')
              ]
            }
          ]
        },
        reading: {
          title: 'Lesen',
          instructions: 'Check conditional discounts, sub-rules, and subordinate-clause word order.',
          passages: [
            {
              id: 'de-a2-r1',
              title: 'Text 1 \u2014 Informationstafel Technikmuseum',
              genre: 'Information',
              text: 'Das Technikmuseum ist dienstags bis sonntags von 10 bis 18 Uhr ge\u00f6ffnet. Donnerstags haben wir bis 20 Uhr offen, und ab 17 Uhr zahlen alle Besucher nur den halben Eintrittspreis. Fotografieren ohne Blitz ist in der Dauerausstellung erlaubt, in der Sonderausstellung jedoch verboten.',
              questions: [
                q('de-a2-r1-q1', 'mcq', 'Wann zahlen alle Besucher nur den halben Preis?',
                  ['Jeden Tag ab 17 Uhr', 'Donnerstags ab 17 Uhr', 'Sonntags ab 10 Uhr', 'Nur am ersten Dienstag'], 1, true,
                  'Scoped Discount', 'The 50% discount from 17:00 applies specifically on Thursdays.'),
                q('de-a2-r1-q2', 'vf', 'In der Sonderausstellung darf man ohne Blitz fotografieren.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 1, true,
                  'Split Rule', 'No-flash photography is allowed ONLY in the permanent exhibit, forbidden in the special exhibit.'),
                q('de-a2-r1-q3', 'match', 'An welchem Wochentag ist das Museum geschlossen?',
                  ['Montag', 'Dienstag', 'Donnerstag', 'Sonntag'], 0, true,
                  'Implicit Closure', 'Open Tuesday through Sunday -> closed on Monday.')
              ]
            },
            {
              id: 'de-a2-r2',
              title: 'Text 2 \u2014 WG-Nachricht',
              genre: 'Nachricht',
              text: 'Hallo Lukas, ich ziehe Ende Juli f\u00fcr mein Praktikum nach Wien und vermiete mein Zimmer f\u00fcr drei Monate unter. Die Warmmiete betr\u00e4gt 520 Euro inklusive Internet. Mir ist wichtig, dass mein Nachmieter ordentlich ist, weil wir uns K\u00fcche und Bad zu dritt teilen.',
              questions: [
                q('de-a2-r2-q1', 'mcq', 'Wie viele Personen teilen sich K\u00fcche und Bad?',
                  ['Zwei', 'Drei', 'Vier', 'Eine'], 1, true,
                  'Idiom (zu dritt)', '"zu dritt" means a group of three people.'),
                q('de-a2-r2-q2', 'cloze', 'Ordnung ist mir wichtig, [___] wir uns das Bad zu dritt teilen.',
                  ['denn', 'weil', 'deshalb', 'aber'], 1, true,
                  'Verbletzt Trigger', 'The conjugated verb "teilen" stands at the very end -> requires subordinating "weil".'),
                q('de-a2-r2-q3', 'vf', 'Das Internet kostet zus\u00e4tzlich zu den 520 Euro.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 1, true,
                  'Inclusion Check', '520 EUR Warmmiete explicitly includes Internet ("inklusive Internet").')
              ]
            }
          ]
        },
        writing: {
          title: 'Schreiben',
          instructions: 'Write a polite message to your German teacher (80\u2013120 words).',
          taskType: 'Halbformelle E-Mail (A2+)',
          prompt: 'Sie konnten diese Woche zweimal nicht zum Deutschkurs kommen. Schreiben Sie eine E-Mail an Ihre Lehrerin Frau Schneider: entschuldigen Sie sich, nennen Sie den Grund f\u00fcr Ihr Fehlen, fragen Sie nach den Hausaufgaben und schlagen Sie einen kurzen Termin vor, um offene Fragen zu kl\u00e4ren.',
          minWords: 80,
          maxWords: 120,
          checklist: [
            'Polite greeting (Liebe Frau Schneider / Sehr geehrte Frau Schneider)',
            'Clear apology and specific reason for missing two sessions',
            'Request for the homework and covered textbook pages',
            'Concrete time proposal to ask questions + closing'
          ],
          expectedConnectors: ['weil', 'deshalb', 'obwohl', 'aber', 'au\u00dferdem', 'trotzdem', 'damit'],
          grammarMarkers: ['entschuldigen sie', 'leider konnte ich', 'k\u00f6nnten sie mir', 'weil ich', 'h\u00e4tten sie', 'viele gr\u00fc\u00dfe'],
          modelAnswer: 'Liebe Frau Schneider,\n\nes tut mir sehr leid, dass ich am Montag und Mittwoch nicht zum Deutschkurs kommen konnte. Ich hatte leider starkes Fieber und musste im Bett bleiben, deshalb habe ich beide Termine verpasst.\n\nHeute geht es mir schon viel besser, obwohl ich noch etwas m\u00fcde bin. K\u00f6nnten Sie mir bitte schreiben, welche Seiten wir im Lehrbuch bearbeitet haben und welche Hausaufgaben bis n\u00e4chste Woche wichtig sind? Au\u00dferdem h\u00e4tte ich eine Frage zur Grammatik. H\u00e4tten Sie am Montag zehn Minuten vor dem Unterricht Zeit f\u00fcr ein kurzes Gespr\u00e4ch?\n\nVielen Dank im Voraus und herzliche Gr\u00fc\u00dfe\nAlex'
        }
      },

      B1: {
        id: 'de-B1',
        lang: 'de',
        level: 'B1',
        code: 'Goethe-Zertifikat B1',
        authority: 'Goethe-Institut',
        diplomaTitle: 'Goethe-Zertifikat B1',
        hardeningLabel: '+0.5 CEFR (B1+ / B2-)',
        durationMin: 90,
        immersion: true,
        scoringMode: 'goethe',
        maxPerSection: 100,
        minSectionScore: 60,
        minTotalPct: 60,
        listening: {
          title: 'H\u00f6ren',
          instructions: '100 % Deutsch. Teil 1: max. 2x h\u00f6ren. Teil 2 (versch\u00e4rft): nur 1x h\u00f6ren.',
          speechRate: 1.03,
          maxPlays: 2,
          tracks: [
            {
              id: 'de-b1-l1',
              title: 'Teil 1 \u2014 Radiobeitrag: Autofreie Innenst\u00e4dte (2x)',
              maxPlays: 2,
              transcript: 'Viele St\u00e4dte testen verkehrsberuhigte Zonen, um L\u00e4rm und Abgase zu reduzieren. Kritiker bef\u00fcrchten zwar Umsatzeinbu\u00dfen f\u00fcr kleine Gesch\u00e4fte, doch Studien aus Wien und Kopenhagen zeigen, dass Fu\u00dfg\u00e4nger und Radfahrer zwar kleinere Mengen pro Einkauf mitnehmen, daf\u00fcr aber deutlich h\u00e4ufiger vorbeikommen. Entscheidend bleibt allerdings ein verl\u00e4sslicher Nahverkehr f\u00fcr Menschen mit eingeschr\u00e4nkter Mobilit\u00e4t.',
              questions: [
                q('de-b1-l1-q1', 'mcq', 'Warum bleiben die Ums\u00e4tze laut Studien meist stabil?',
                  ['Weil die Ladenmieten sinken', 'Weil Fu\u00dfg\u00e4nger und Radfahrer \u00f6fter einkaufen kommen', 'Weil Parkh\u00e4user kostenlos sind', 'Weil nur noch gro\u00dfe Ketten bleiben'], 1, true,
                  'Trade-off Logic (zwar... aber)', 'Smaller baskets per visit are offset by significantly higher visit frequency.'),
                q('de-b1-l1-q2', 'mcq', 'Welche Voraussetzung betont der Beitrag am Schluss?',
                  ['Kostenlose Leihr\u00e4der', 'Einen verl\u00e4sslichen Nahverkehr f\u00fcr mobilit\u00e4tseingeschr\u00e4nkte Menschen', 'L\u00e4ngere \u00d6ffnungszeiten am Sonntag', 'Ein Verbot f\u00fcr Lieferfahrzeuge'], 1, true,
                  'Key Condition', '"Entscheidend bleibt allerdings..." highlights accessible public transit.'),
                q('de-b1-l1-q3', 'vf', 'Radfahrer transportieren pro Einkauf gr\u00f6\u00dfere Mengen als Autofahrer.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 1, true,
                  'Comparison Flip', 'They buy smaller quantities per trip ("kleinere Mengen"), not larger.')
              ]
            },
            {
              id: 'de-b1-l2',
              title: 'Teil 2 \u2014 Interview: \u00dcberbr\u00fcckungsjahr (NUR 1x)',
              maxPlays: 1,
              transcript: 'Ein \u00dcberbr\u00fcckungsjahr nach der Schule schadet dem Lebenslauf keineswegs, solange es strukturiert genutzt wird. Wer ein Praktikum macht oder eine Sprache im Ausland lernt, beweist Selbstst\u00e4ndigkeit. Problematisch wird es erst, wenn Bewerber im Vorstellungsgespr\u00e4ch nicht erkl\u00e4ren k\u00f6nnen, welche Erfahrungen sie konkret gesammelt haben.',
              questions: [
                q('de-b1-l2-q1', 'mcq', 'Wann wirkt sich ein \u00dcberbr\u00fcckungsjahr negativ aus?',
                  ['Sobald man ins Ausland reist', 'Wenn Bewerber keine konkreten Lernerfahrungen benennen k\u00f6nnen', 'Wenn man kein Gehalt verdient', 'Wenn es l\u00e4nger als sechs Monate dauert'], 1, true,
                  'Conditional Risk', 'Only problematic when applicants cannot articulate concrete takeaways.'),
                q('de-b1-l2-q2', 'vf', 'Die Beraterin empfiehlt mindestens zwei Jahre Pause vor jedem Studium.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 2, true,
                  'Unstated Recommendation', 'A two-year recommendation is never made.'),
                q('de-b1-l2-q3', 'mcq', 'Welche Eigenschaft zeigt ein strukturiertes Jahr laut Interview?',
                  ['Perfekte Schulnoten', 'Selbstst\u00e4ndigkeit', 'Hohe Gehaltsforderungen', 'Fr\u00fche Spezialisierung'], 1, false,
                  'Direct Paraphrase', '"beweist Selbstst\u00e4ndigkeit" = demonstrates independence.')
              ]
            }
          ]
        },
        reading: {
          title: 'Lesen',
          instructions: 'Pr\u00fcfen Sie Meinung, Einschr\u00e4nkungen und Konnektoren genau.',
          passages: [
            {
              id: 'de-b1-r1',
              title: 'Text 1 \u2014 Lesermeinung: Digitale Schulb\u00fccher',
              genre: 'Forum',
              text: 'Bef\u00fcrworter digitaler Schulb\u00fccher loben das geringere Gewicht im Rucksack und interaktive \u00dcbungen. Ich bin jedoch der \u00dcberzeugung, dass gedruckte Texte f\u00fcr tiefes Lesen unverzichtbar bleiben. Untersuchungen zeigen, dass Sch\u00fcler am Bildschirm h\u00e4ufiger abgelenkt werden und sich komplexe Zusammenh\u00e4nge schlechter merken. Sinnvoll w\u00e4re deshalb eine Kombination beider Medien, statt Papier vollst\u00e4ndig abzuschaffen.',
              questions: [
                q('de-b1-r1-q1', 'mcq', 'Welche L\u00f6sung schl\u00e4gt die Verfasserin vor?',
                  ['Tablets im Unterricht verbieten', 'Gedruckte und digitale Medien sinnvoll verbinden', 'Alle Papierb\u00fccher abschaffen', 'Nur noch m\u00fcndlich pr\u00fcfen'], 1, true,
                  'Balanced Conclusion', '"eine Kombination beider Medien, statt Papier vollst\u00e4ndig abzuschaffen."'),
                q('de-b1-r1-q2', 'mcq', 'Welchen Nachteil des Bildschirms belegen die Studien?',
                  ['Hohe Anschaffungskosten', 'St\u00e4rkere Ablenkung und schlechteres Behalten komplexer Inhalte', 'Zu kleine Schrift', 'Schlechte Internetverbindung'], 1, false,
                  'Evidence Match', 'Higher distraction + weaker retention of complex relationships.'),
                q('de-b1-r1-q3', 'vf', 'Die Verfasserin leugnet, dass Tablets den Schulrucksack leichter machen.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 1, true,
                  'Concession Check', 'She acknowledges advocates praise the lower weight before adding her reservation.')
              ]
            },
            {
              id: 'de-b1-r2',
              title: 'Text 2 \u2014 Betriebsmitteilung zur Gleitzeit',
              genre: 'Mitteilung',
              text: 'Ab Oktober f\u00fchren wir Gleitzeit mit einer Kernarbeitszeit zwischen 10 und 15 Uhr ein. Au\u00dferhalb dieser Stunden k\u00f6nnen Mitarbeitende Beginn und Ende frei w\u00e4hlen, vorausgesetzt die w\u00f6chentliche Sollarbeitszeit wird eingehalten. \u00dcberstunden m\u00fcssen innerhalb von drei Monaten ausgeglichen werden.',
              questions: [
                q('de-b1-r2-q1', 'mcq', 'Wann m\u00fcssen alle Mitarbeitenden anwesend bzw. erreichbar sein?',
                  ['Von 8 bis 16 Uhr', 'Zwischen 10 und 15 Uhr', 'Nur am Vormittag', 'Zu beliebigen Zeiten ohne Kernzeit'], 1, true,
                  'Core Hours', '"Kernarbeitszeit zwischen 10 und 15 Uhr".'),
                q('de-b1-r2-q2', 'cloze', 'Das Modell bietet Flexibilit\u00e4t; [___] muss die w\u00f6chentliche Arbeitszeit eingehalten werden.',
                  ['allerdings', 'weil', 'obwohl', 'w\u00e4hrend'], 0, true,
                  'V2 Contrast Adverb', '"muss" sits directly after the gap -> requires adverb "allerdings" (not verb-final conjunction).'),
                q('de-b1-r2-q3', 'vf', 'Nicht abgebaute \u00dcberstunden werden automatisch doppelt bezahlt.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 2, true,
                  'Unstated Penalty', 'It says overtime must be compensated within 3 months, with no mention of double pay.')
              ]
            }
          ]
        },
        writing: {
          title: 'Schreiben',
          instructions: 'Verfassen Sie einen strukturierten Diskussionsbeitrag (130\u2013170 W\u00f6rter) komplett auf Deutsch.',
          taskType: 'Diskussionsbeitrag (Goethe B1+)',
          prompt: 'In einem Online-Forum wird diskutiert: \u00ab Sollten \u00f6ffentliche Verkehrsmittel in Gro\u00dfst\u00e4dten kostenlos sein? \u00bb Formulieren Sie Ihre Meinung, nennen Sie zwei Vorteile sowie ein Gegenargument und schlagen Sie eine realistische Finanzierung oder Alternative vor.',
          minWords: 130,
          maxWords: 170,
          checklist: [
            'Klare eigene Position in der Einleitung',
            'Zwei begr\u00fcndete Vorteile kostenloser Mobilit\u00e4t',
            'Ein sachliches Gegenargument (Kosten, Qualit\u00e4t oder \u00dcberfüllung)',
            'Realistische Alternative/Finanzierungsidee + Schluss'
          ],
          expectedConnectors: ['einerseits', 'andererseits', 'allerdings', 'deshalb', 'au\u00dferdem', 'obwohl', 'w\u00e4hrend', 'trotzdem'],
          grammarMarkers: ['ich bin der \u00fcberzeugung', 'dass', 'obwohl', 'w\u00e4re es sinnvoll', 'um ', 'zu ', 'in diesem zusammenhang'],
          modelAnswer: 'In diesem Zusammenhang m\u00f6chte ich mich klar f\u00fcr deutlich g\u00fcnstigere, aber nicht zwingend vollst\u00e4ndig kostenlose Verkehrsmittel aussprechen. Einerseits w\u00fcrde ein Nulltarif Menschen mit geringem Einkommen sp\u00fcrbar entlasten und mehr Pendler dazu bewegen, das Auto stehen zu lassen. Dadurch lie\u00dfen sich Staus und Abgase in den Innenst\u00e4dten merklich verringern.\n\nAndererseits darf man die hohen Betriebskosten nicht ignorieren. Wenn St\u00e4dte auf s\u00e4mtliche Einnahmen verzichten, fehlt oft Geld f\u00fcr neue Linien, p\u00fcnktliche Z\u00fcge und saubere Stationen. Gerade die Zuverl\u00e4ssigkeit ist jedoch entscheidend, damit Autofahrer tats\u00e4chlich umsteigen.\n\nDeshalb w\u00e4re es meines Erachtens sinnvoller, ein bezahlbares Monatsticket anzubieten und den Nahverkehr nur f\u00fcr Sch\u00fcler, Studierende und Rentner kostenlos zu gestalten. So bleiben sowohl soziale Gerechtigkeit als auch Investitionen in die Qualit\u00e4t gesichert.'
        }
      },

      B2: {
        id: 'de-B2',
        lang: 'de',
        level: 'B2',
        code: 'Goethe-Zertifikat B2',
        authority: 'Goethe-Institut',
        diplomaTitle: 'Goethe-Zertifikat B2',
        hardeningLabel: '+0.5 CEFR (B2+ / C1-)',
        durationMin: 110,
        immersion: true,
        scoringMode: 'goethe',
        maxPerSection: 100,
        minSectionScore: 60,
        minTotalPct: 60,
        listening: {
          title: 'H\u00f6ren (inkl. Teil 4 Einzelh\u00f6ren)',
          instructions: '100 % Deutsch. Teil 1: 2x h\u00f6ren. Teil 2 (Goethe B2 Teil-4-Format): NUR 1x h\u00f6ren!',
          speechRate: 1.10,
          maxPlays: 2,
          tracks: [
            {
              id: 'de-b2-l1',
              title: 'Teil 1 \u2014 Analyse: Vier-Tage-Woche (2x)',
              maxPlays: 2,
              transcript: 'Ein Pilotprojekt in 45 deutschen Betrieben hat gezeigt, dass Produktivit\u00e4t nicht zwangsl\u00e4ufig von der reinen Anwesenheitszeit abh\u00e4ngt. Durch gestraffte Besprechungen und st\u00f6rungsfreie Fokusphasen lie\u00dfen sich Ergebnisse stabil halten. Skeptiker weisen jedoch zu Recht darauf hin, dass sich dieses Modell in Schichtbetrieben oder der Pflege, wo physische Pr\u00e4senz unabdingbar ist, nicht ohne zus\u00e4tzliches Personal umsetzen l\u00e4sst.',
              questions: [
                q('de-b2-l1-q1', 'mcq', 'Wodurch konnten die Pilotbetriebe ihre Leistung halten?',
                  ['Durch niedrigere L\u00f6hne', 'Durch k\u00fcrzere Meetings und st\u00f6rungsfreie Fokusphasen', 'Durch Wochenenddienste', 'Durch Stellenabbau'], 1, true,
                  'Mechanism Detail', '"gestraffte Besprechungen und st\u00f6rungsfreie Fokusphasen".'),
                q('de-b2-l1-q2', 'mcq', 'Welchen Einwand erheben Skeptiker gegen eine allgemeine Einf\u00fchrung?',
                  ['Angestellte lehnen Freizeit ab', 'In Pr\u00e4senzberufen wie der Pflege w\u00e4re zus\u00e4tzliches Personal n\u00f6tig', 'Das Arbeitsrecht verbietet vier Tage', 'Die Kunden akzeptieren es nicht'], 1, true,
                  'Sector Constraint', 'Shift work and healthcare require physical presence and thus extra staff.'),
                q('de-b2-l1-q3', 'vf', 'Das Projekt beweist, dass die Vier-Tage-Woche in jeder Branche kostenneutral funktioniert.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 1, true,
                  'Overgeneralization', 'Contradicted by the shift/healthcare staffing constraint.')
              ]
            },
            {
              id: 'de-b2-l2',
              title: 'Teil 2 \u2014 Podiumsdiskussion: KI im Journalismus (NUR 1x)',
              maxPlays: 1,
              transcript: 'Moderator: Ersetzt k\u00fcnstliche Intelligenz bald ganze Redaktionen? Expertin: Routineberichte wie B\u00f6rsenkurse oder Spielergebnisse werden l\u00e4ngst automatisiert. Dennoch steht die Behauptung, Recherche werde \u00fcberfl\u00fcssig, im klaren Widerspruch zur Realit\u00e4t: Gerade weil synthetische Inhalte zunehmen, w\u00e4chst der Bedarf an unabh\u00e4ngiger Pr\u00fcfung vor Ort. Entscheidend ist, dass Medien den Einsatz von KI transparent kennzeichnen, um das Vertrauen der Leserschaft nicht zu beeintr\u00e4chtigen.',
              questions: [
                q('de-b2-l2-q1', 'mcq', 'Warum gewinnt menschliche Recherche laut der Expertin an Gewicht?',
                  ['Weil KI keine fehlerfreien S\u00e4tze bildet', 'Weil die Zunahme synthetischer Inhalte unabh\u00e4ngige Pr\u00fcfung n\u00f6tiger macht', 'Weil Zeitungen g\u00fcnstiger werden', 'Weil weniger Daten existieren'], 1, true,
                  'Causal Paradox', '"Gerade weil synthetische Inhalte zunehmen, w\u00e4chst der Bedarf an unabh\u00e4ngiger Pr\u00fcfung".'),
                q('de-b2-l2-q2', 'mcq', 'Was fordert sie, um das Vertrauen der Leser zu sch\u00fctzen?',
                  ['Ein vollst\u00e4ndiges KI-Verbot', 'Die transparente Kennzeichnung von KI-Einsatz', 'Staatliche Pr\u00fcfstellen', 'Den Verzicht auf Online-Artikel'], 1, false,
                  'Policy Proposal', '"transparent kennzeichnen, um das Vertrauen... nicht zu beeintr\u00e4chtigen."'),
                q('de-b2-l2-q3', 'vf', 'Laut der Expertin werden B\u00f6rsenkurse bislang noch nie automatisiert verfasst.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 1, true,
                  'Negation Flip', 'She states they have long been automated ("werden l\u00e4ngst automatisiert").')
              ]
            }
          ]
        },
        reading: {
          title: 'Lesen',
          instructions: 'Achten Sie auf implizite Kritik, Funktionsverbgef\u00fcge und korrelative Konnektoren.',
          passages: [
            {
              id: 'de-b2-r1',
              title: 'Text 1 \u2014 Kommentar: Fachkr\u00e4ftemangel',
              genre: 'Kommentar',
              text: 'Der viel beklagte Fachkr\u00e4ftemangel wird h\u00e4ufig allein als demografisches Schicksal dargestellt. Diese Diagnose greift jedoch zu kurz: Wer \u00e4ltere Bewerber systematisch aussortiert und innerbetriebliche Weiterbildung aus kurzfristigem Kostendenken streicht, versch\u00e4rft das Problem selbst. Zwar k\u00f6nnen Zuwanderung und Digitalisierung Entlastung schaffen, doch ohne verl\u00e4ssliche Rahmenbedingungen f\u00fcr lebenslanges Lernen bleiben die strukturellen L\u00fccken bestehen.',
              questions: [
                q('de-b2-r1-q1', 'mcq', 'Worin sieht der Kommentar eine Mitschuld der Unternehmen?',
                  ['Sie zahlen zu hohe Steuern', 'Sie schließen \u00e4ltere Bewerber aus und k\u00fcrzen Weiterbildung', 'Sie stellen zu viele Auszubildende ein', 'Sie lehnen Digitalisierung ab'], 1, true,
                  'Attribution of Responsibility', 'Points directly to filtering out older candidates and cutting internal training.'),
                q('de-b2-r1-q2', 'mcq', 'Was bedeutet \u00ab Diese Diagnose greift zu kurz \u00bb im Text?',
                  ['Sie ist zeitlich veraltet', 'Sie erfasst die Ursachen nur unvollst\u00e4ndig', 'Sie ist besonders pr\u00e4zise', 'Sie spart Kosten'], 1, true,
                  'Idiomatic Phrase', '"zu kurz greifen" = to fall short / be overly narrow.'),
                q('de-b2-r1-q3', 'vf', 'Der Autor h\u00e4lt Zuwanderung und Digitalisierung f\u00fcr v\u00f6llig wirkungslos.',
                  ['Richtig', 'Falsch', 'Nicht im Text'], 1, true,
                  'Concession Trap (Zwar... doch)', 'He grants they can relieve pressure ("Entlastung schaffen"), just not alone.')
              ]
            },
            {
              id: 'de-b2-r2',
              title: 'Text 2 \u2014 Verbraucherschutz: Recht auf Reparatur',
              genre: 'Analyse',
              text: 'Lange Zeit galt es als wirtschaftlicher, defekte Kleinger\u00e4te zu ersetzen statt zu reparieren, da verklebte Geh\u00e4use und \u00fcberteuerte Ersatzteile jeden Reparaturversuch unrentabel machten. Die neue EU-Richtlinie verpflichtet Hersteller nun zur Gew\u00e4hrleistung von Ersatzteilen \u00fcber zehn Jahre. Insofern ist die Regelung ein Fortschritt, als sie Nachhaltigkeit endlich rechtlich verankert; allerdings fehlen bislang verbindliche Preisobergrenzen f\u00fcr Komponenten.',
              questions: [
                q('de-b2-r2-q1', 'mcq', 'Welche L\u00fccke weist die EU-Richtlinie laut dem Text noch auf?',
                  ['Sie gilt nur f\u00fcr Smartphones', 'Es fehlen verbindliche Preisobergrenzen f\u00fcr Ersatzteile', 'Hersteller m\u00fcssen keine Teile liefern', 'Sie tritt erst in zehn Jahren in Kraft'], 1, true,
                  'Residual Gap', '"allerdings fehlen bislang verbindliche Preisobergrenzen f\u00fcr Komponenten."'),
                q('de-b2-r2-q2', 'cloze', 'Die Regelung ist [___] ein Fortschritt, als sie Nachhaltigkeit rechtlich verankert.',
                  ['demzufolge', 'insofern', 'obwohl', 'w\u00e4hrend'], 1, true,
                  'Correlative Pair', 'Formal B2 pair: "insofern ..., als ...".'),
                q('de-b2-r2-q3', 'match', 'Welche Wendung entspricht \u00ab rechtlich garantieren \u00bb im Text?',
                  ['Unrentabel machen', 'Zur Gew\u00e4hrleistung verpflichten', 'Verklebte Geh\u00e4use nutzen', 'Defekte Ger\u00e4te ersetzen'], 1, true,
                  'Nominal Style', '"Gew\u00e4hrleistung" = statutory guarantee/provision.')
              ]
            }
          ]
        },
        writing: {
          title: 'Schreiben (Stellungnahme)',
          instructions: 'Verfassen Sie eine sachliche, differenzierte Stellungnahme (200\u2013260 W\u00f6rter) auf B2+-Niveau.',
          taskType: 'Stellungnahme (Goethe B2+)',
          prompt: 'Verfassen Sie einen Forumsbeitrag zum Thema: \u00ab Sollen Arbeitgeber gesetzlich verpflichtet werden, Mitarbeitenden mindestens zwei Tage Homeoffice pro Woche zu garantieren? \u00bb \u00c4u\u00dfern Sie Ihre begr\u00fcndete Stellungnahme, erl\u00e4utern Sie Chancen f\u00fcr Produktivit\u00e4t und Vereinbarkeit, nennen Sie betriebliche Grenzen und schlagen Sie praktikable Rahmenbedingungen vor.',
          minWords: 200,
          maxWords: 260,
          checklist: [
            'Pr\u00e4zise These zur gesetzlichen Homeoffice-Pflicht',
            'Differenzierte Argumentation zu Vorteilen (Fokus, Pendelzeit, Fachkr\u00e4fte)',
            'Kritische Abw\u00e4gung betrieblicher Grenzen (Pr\u00e4senzberufe, Teamkultur)',
            'Gehobener B2-Stil (Nominalisierungen, insofern/demzufolge, Konjunktiv II)'
          ],
          expectedConnectors: ['zwar', 'jedoch', 'insofern', 'demzufolge', 'allerdings', 'dar\u00fcber hinaus', 'w\u00e4hrend', 'trotz'],
          grammarMarkers: ['im widerspruch', 'rahmenbedingungen', 'beeintr\u00e4chtigen', 'in anspruch', 'w\u00e4re es', 'insofern', 'dar\u00fcber hinaus'],
          modelAnswer: 'Die Debatte \u00fcber einen gesetzlichen Anspruch auf Homeoffice ber\u00fchrt grundlegende Fragen moderner Arbeitsorganisation. Zwar l\u00e4sst sich ein starres Recht auf zwei Tage Heimarbeit nicht auf jede Branche \u00fcbertragen, jedoch halte ich verbindliche Rahmenbedingungen f\u00fcr B\u00fcroberufe f\u00fcr zeitgem\u00e4\u00df.\n\nF\u00fcr feste Homeoffice-Tage spricht vor allem der messbare Gewinn an Lebensqualit\u00e4t und Fokus. Wer t\u00e4glich weniger Pendelzeit in Anspruch nehmen muss, gewinnt Raum f\u00fcr Familie und Erholung, was langfristig die Motivation steigert. Dar\u00fcber hinaus erh\u00f6hen flexible Modelle die Attraktivit\u00e4t von Unternehmen im Wettbewerb um qualifizierte Fachkr\u00e4fte und entlasten den st\u00e4dtischen Berufsverkehr.\n\nAllerdings stehen pauschale Quoten h\u00e4ufig im Widerspruch zu den Realit\u00e4ten in Produktion, Handel oder Pflege, wo physische Pr\u00e4senz unverzichtbar bleibt. Selbst in Wissensberufen kann eine dauerhafte Abwesenheit den informellen Austausch und die Einarbeitung neuer Kolleginnen und Kollegen beeintr\u00e4chtigen.\n\nDemzufolge w\u00e4re ein abgestuftes Modell sinnvoller als eine undifferenzierte Pflicht: Wo T\u00e4tigkeiten technisch ortsunabh\u00e4ngig m\u00f6glich sind, sollten Unternehmen Ablehnungen sachlich begr\u00fcnden m\u00fcssen, w\u00e4hrend gemeinsame Pr\u00e4senztage den Zusammenhalt im Team sichern. Insofern verbindet ein solcher Kompromiss Verbindlichkeit mit notwendiger betrieblicher Flexibilit\u00e4t.'
        }
      }
    },

    /* ======================================================================
     * SPANISH: DELE A1 - B1 (APTO requires >= 15/25 per section)
     * ====================================================================== */
    es: {
      A1: {
        id: 'es-A1',
        lang: 'es',
        level: 'A1',
        code: 'DELE A1',
        authority: 'Instituto Cervantes',
        diplomaTitle: 'Diploma de Espa\u00f1ol como Lengua Extranjera \u2014 A1',
        hardeningLabel: '+0.5 CEFR (A1+ / A2-)',
        durationMin: 55,
        immersion: false,
        scoringMode: 'dele',
        maxPerSection: 25,
        minSectionScore: 15,
        minTotalPct: 60,
        listening: {
          title: 'Comprensi\u00f3n auditiva',
          instructions: 'Max 2 plays per audio. Watch for holiday hours, free services, and required documents.',
          speechRate: 0.93,
          maxPlays: 2,
          tracks: [
            {
              id: 'es-a1-l1',
              title: 'Tarea 1 \u2014 Mensaje de la farmacia',
              maxPlays: 2,
              transcript: 'Buenos d\u00edas, llamo de la farmacia Central. El medicamento que pidi\u00f3 ayer ya est\u00e1 disponible, pero hoy cerramos a las dos de la tarde por fiesta local. Puede pasar ma\u00f1ana desde las nueve y media. Recuerde traer la receta del m\u00e9dico.',
              questions: [
                q('es-a1-l1-q1', 'mcq', '\u00bfHasta qu\u00e9 hora puede recoger el medicamento hoy?',
                  ['Hasta las 9:30', 'Hasta las 14:00', 'Hasta las 20:00', 'Hoy est\u00e1 cerrado todo el d\u00eda'], 1, true,
                  'Early Closing', '"hoy cerramos a las dos de la tarde" = 14:00.'),
                q('es-a1-l1-q2', 'vf', 'No hace falta llevar ning\u00fan documento para recoger el medicamento.',
                  ['Verdadero', 'Falso', 'No mencionado'], 1, true,
                  'Required Item', 'Must bring the doctor\u2019s prescription ("la receta del m\u00e9dico").'),
                q('es-a1-l1-q3', 'mcq', '\u00bfA qu\u00e9 hora abre la farmacia ma\u00f1ana?',
                  ['A las 9:00', 'A las 9:30', 'A las 10:00', 'A las 14:00'], 1, false,
                  'Time Detail', '"desde las nueve y media" = 9:30.')
              ]
            },
            {
              id: 'es-a1-l2',
              title: 'Tarea 2 \u2014 Aviso en el metro',
              maxPlays: 2,
              transcript: 'Atenci\u00f3n viajeros: por mantenimiento t\u00e9cnico, la l\u00ednea 3 no circula entre las estaciones Sol y Embajadores este fin de semana. Hay un autob\u00fas gratuito cada ocho minutos en la salida norte. Los billetes de metro sirven tambi\u00e9n para este autob\u00fas.',
              questions: [
                q('es-a1-l2-q1', 'mcq', '\u00bfCu\u00e1nto cuesta el autob\u00fas de sustituci\u00f3n?',
                  ['2 euros', 'Un billete especial', 'Es gratuito', 'Solo es para residentes'], 2, true,
                  'Cost Detail', 'Explicitly stated: "un autob\u00fas gratuito".'),
                q('es-a1-l2-q2', 'vf', 'Toda la red de metro est\u00e1 cerrada este fin de semana.',
                  ['Verdadero', 'Falso', 'No mencionado'], 1, true,
                  'Scope Trap', 'Only Line 3 between Sol and Embajadores is affected.'),
                q('es-a1-l2-q3', 'mcq', '\u00bfD\u00f3nde sale el autob\u00fas?',
                  ['En la salida sur', 'En la salida norte', 'En el aeropuerto', 'En el and\u00e9n 3'], 1, false,
                  'Location Match', '"en la salida norte".')
              ]
            }
          ]
        },
        reading: {
          title: 'Comprensi\u00f3n de lectura',
          instructions: 'Watch for price add-ons, weekday-only offers, and ser vs estar.',
          passages: [
            {
              id: 'es-a1-r1',
              title: 'Texto 1 \u2014 Cartel de restaurante',
              genre: 'Cartel',
              text: 'Men\u00fa del d\u00eda: 13,50 euros de lunes a viernes (primer plato, segundo plato, pan y bebida). El postre o el caf\u00e9 tienen un suplemento de 1,50 euros. Los fines de semana solo servimos carta. Cocina abierta de 13:00 a 16:00.',
              questions: [
                q('es-a1-r1-q1', 'mcq', '\u00bfCu\u00e1nto paga un cliente un martes por el men\u00fa del d\u00eda con caf\u00e9?',
                  ['13,50 euros', '14,50 euros', '15,00 euros', '16,50 euros'], 2, true,
                  'Price Math', '13.50 EUR menu + 1.50 EUR coffee surcharge = 15.00 EUR.'),
                q('es-a1-r1-q2', 'vf', 'El s\u00e1bado se puede pedir el men\u00fa del d\u00eda por 13,50 euros.',
                  ['Verdadero', 'Falso', 'No mencionado'], 1, true,
                  'Day Restriction', 'Weekends only serve a la carte ("solo servimos carta").'),
                q('es-a1-r1-q3', 'match', '\u00bfA qu\u00e9 hora est\u00e1 abierta la cocina?',
                  ['A las 11:30', 'A las 14:30', 'A las 17:00', 'A las 21:00'], 1, false,
                  'Opening Window', '14:30 falls inside the 13:00\u201316:00 window.')
              ]
            },
            {
              id: 'es-a1-r2',
              title: 'Texto 2 \u2014 Postal desde Valencia',
              genre: 'Mensaje',
              text: 'Hola Carlos, estoy en Valencia visitando a mi prima. Hace mucho sol, aunque por la noche refresca un poco. Ayer fuimos al mercado central y compr\u00e9 naranjas riqu\u00edsimas. Vuelvo a Madrid el domingo en el tren de las seis.',
              questions: [
                q('es-a1-r2-q1', 'mcq', '\u00bfCon qui\u00e9n est\u00e1 Marta en Valencia?',
                  ['Sola', 'Con Carlos', 'Con su prima', 'Con su jefe'], 2, false,
                  'Companion', '"visitando a mi prima".'),
                q('es-a1-r2-q2', 'cloze', 'El mercado central [___] cerca de la plaza del Ayuntamiento.',
                  ['es', 'est\u00e1', 'tiene', 'hay'], 1, true,
                  'Ser vs Estar Location', 'Physical locations of places/buildings ALWAYS use ESTAR.'),
                q('es-a1-r2-q3', 'vf', 'Marta regresa a Madrid el lunes en avi\u00f3n.',
                  ['Verdadero', 'Falso', 'No mencionado'], 1, true,
                  'Double Swap', 'She returns Sunday ("domingo") by train ("en el tren").')
              ]
            }
          ]
        },
        writing: {
          title: 'Expresi\u00f3n e interacci\u00f3n escritas',
          instructions: 'Write an informal email in Spanish (50\u201380 words).',
          taskType: 'Correo informal (A1+)',
          prompt: 'Escribe un correo electr\u00f3nico a tu amigo espa\u00f1ol Javier. Describe brevemente tu nuevo barrio, explica qu\u00e9 haces normalmente por la ma\u00f1ana, inv\u00edtalo a tomar un caf\u00e9 este s\u00e1bado y preg\u00fantale a qu\u00e9 hora puede quedar.',
          minWords: 50,
          maxWords: 80,
          checklist: [
            'Friendly greeting (Hola Javier)',
            'Short description of your neighborhood',
            'Brief mention of your morning routine',
            'Saturday coffee invitation + time question + sign-off'
          ],
          expectedConnectors: ['y', 'pero', 'tambi\u00e9n', 'porque', 'despu\u00e9s', 'adem\u00e1s'],
          grammarMarkers: ['vivo en', 'hay', 'est\u00e1', 'siempre', 'quieres', 'a qu\u00e9 hora', 'un abrazo'],
          modelAnswer: '\u00a1Hola Javier!\n\n\u00bfQu\u00e9 tal est\u00e1s? Ahora vivo en un barrio muy tranquilo cerca del parque. Hay una librer\u00eda peque\u00f1a y varias cafeter\u00edas en mi calle. Normalmente me levanto a las siete, desayuno fruta y estudio espa\u00f1ol antes de trabajar.\n\n\u00bfQuieres venir a tomar un caf\u00e9 conmigo este s\u00e1bado? \u00bfA qu\u00e9 hora puedes quedar?\n\nUn abrazo,\nAlex'
        }
      },

      A2: {
        id: 'es-A2',
        lang: 'es',
        level: 'A2',
        code: 'DELE A2',
        authority: 'Instituto Cervantes',
        diplomaTitle: 'Diploma de Espa\u00f1ol como Lengua Extranjera \u2014 A2',
        hardeningLabel: '+0.5 CEFR (A2+ / B1-)',
        durationMin: 65,
        immersion: false,
        scoringMode: 'dele',
        maxPerSection: 25,
        minSectionScore: 15,
        minTotalPct: 60,
        listening: {
          title: 'Comprensi\u00f3n auditiva',
          instructions: 'Max 2 plays per track. Watch for contract rules, exclusions, and deadlines.',
          speechRate: 0.98,
          maxPlays: 2,
          tracks: [
            {
              id: 'es-a2-l1',
              title: 'Tarea 1 \u2014 Programa de viajes: Granada',
              maxPlays: 2,
              transcript: 'Si planea visitar Granada en verano, reserve las entradas para la Alhambra con al menos dos meses de antelaci\u00f3n, ya que casi nunca quedan plazas en taquilla. Conviene elegir el turno de ma\u00f1ana para evitar el calor extremo de las cuatro de la tarde. La entrada nocturna ofrece un ambiente m\u00e1gico, pero no incluye los jardines del Generalife.',
              questions: [
                q('es-a2-l1-q1', 'mcq', '\u00bfQu\u00e9 limitaci\u00f3n tiene la visita nocturna?',
                  ['Hace demasiado calor', 'No incluye los jardines del Generalife', 'Cuesta el doble', 'Solo dura treinta minutos'], 1, true,
                  'Exclusion Contrast', '"pero no incluye los jardines del Generalife."'),
                q('es-a2-l1-q2', 'mcq', '\u00bfPor qu\u00e9 hay que reservar con dos meses de antelaci\u00f3n?',
                  ['Para obtener un descuento', 'Porque casi nunca quedan entradas en taquilla', 'Porque cierra en agosto', 'Porque es obligatorio llevar gu\u00eda'], 1, false,
                  'Cause (ya que)', 'Box-office tickets almost never remain available.'),
                q('es-a2-l1-q3', 'vf', 'Los ni\u00f1os menores de diez a\u00f1os entran gratis por la noche.',
                  ['Verdadero', 'Falso', 'No mencionado'], 2, true,
                  'Unstated Info', 'Child pricing is never mentioned.')
              ]
            },
            {
              id: 'es-a2-l2',
              title: 'Tarea 2 \u2014 Llamada a un gimnasio',
              maxPlays: 2,
              transcript: 'Cliente: Buenas tardes, quer\u00eda darme de baja antes de noviembre porque me mudo de ciudad. Recepcionista: Sin problema, se\u00f1or Ruiz, pero seg\u00fan el contrato debe avisar quince d\u00edas antes de fin de mes mediante el formulario web. Si lo env\u00eda hoy, 10 de octubre, no le cobraremos noviembre.',
              questions: [
                q('es-a2-l2-q1', 'mcq', '\u00bfC\u00f3mo debe tramitar la baja el se\u00f1or Ruiz?',
                  ['Solo por tel\u00e9fono', 'Mediante el formulario en la web', 'Enviando una carta postal', 'Acudiendo en noviembre'], 1, true,
                  'Channel Requirement', 'Phone notice is not enough; he must submit the web form.'),
                q('es-a2-l2-q2', 'vf', 'Si env\u00eda el formulario el 10 de octubre, le cobrar\u00e1n el mes de noviembre.',
                  ['Verdadero', 'Falso', 'No mencionado'], 1, true,
                  'Deadline Check', 'Oct 10 is more than 15 days before month-end -> "no le cobraremos noviembre".'),
                q('es-a2-l2-q3', 'mcq', '\u00bfCu\u00e1l es el motivo de la baja?',
                  ['El ruido en las salas', 'Una lesi\u00f3n deportiva', 'Un cambio de ciudad', 'El aumento de la cuota'], 2, false,
                  'Reason', '"porque me mudo de ciudad".')
              ]
            }
          ]
        },
        reading: {
          title: 'Comprensi\u00f3n de lectura',
          instructions: 'Identify mandatory requirements, exceptions, and por vs para.',
          passages: [
            {
              id: 'es-a2-r1',
              title: 'Texto 1 \u2014 Club de lectura del centro cultural',
              genre: 'Folleto',
              text: 'El Centro Cultural del Barrio organiza un club de lectura mensual en espa\u00f1ol. Las reuniones tienen lugar el \u00faltimo jueves de cada mes a las 19:00. La participaci\u00f3n es gratuita para socios de la biblioteca; los no socios abonan 5 euros por sesi\u00f3n. No es obligatorio haber terminado el libro completo, pero s\u00ed confirmar asistencia por correo.',
              questions: [
                q('es-a2-r1-q1', 'mcq', '\u00bfQu\u00e9 requisito es obligatorio para participar?',
                  ['Ser socio de la biblioteca', 'Haber terminado todo el libro', 'Confirmar asistencia por correo electr\u00f3nico', 'Pagar 5 euros aunque seas socio'], 2, true,
                  'Negation Contrast', 'Finishing the book is NOT required, "pero s\u00ed confirmar asistencia por correo".'),
                q('es-a2-r1-q2', 'vf', 'La actividad es gratuita para todas las personas.',
                  ['Verdadero', 'Falso', 'No mencionado'], 1, true,
                  'Membership Split', 'Non-members pay 5 euros per session.'),
                q('es-a2-r1-q3', 'match', '\u00bfCu\u00e1ndo se celebran las reuniones?',
                  ['Todos los jueves', 'El primer jueves del mes', 'El \u00faltimo jueves de cada mes', 'Los s\u00e1bados por la tarde'], 2, true,
                  'Frequency Precision', '"el \u00faltimo jueves de cada mes".')
              ]
            },
            {
              id: 'es-a2-r2',
              title: 'Texto 2 \u2014 Rese\u00f1a de un espacio de coworking',
              genre: 'Rese\u00f1a',
              text: 'Eleg\u00ed este espacio porque el alquiler de una oficina privada era imposible para mi presupuesto. La conexi\u00f3n es rapid\u00edsima y el caf\u00e9 est\u00e1 incluido. La \u00fanica queja es el ruido cerca de la entrada cuando entran grupos grandes, as\u00ed que aconsejo reservar mesa en la zona silenciosa del fondo.',
              questions: [
                q('es-a2-r2-q1', 'mcq', '\u00bfQu\u00e9 recomienda el autor a futuros usuarios?',
                  ['Llevar su propio caf\u00e9', 'Reservar mesa en la zona silenciosa del fondo', 'Alquilar una oficina privada', 'Ir solo por la tarde'], 1, false,
                  'Direct Advice', 'To avoid entrance noise, book a desk in the quiet zone at the back.'),
                q('es-a2-r2-q2', 'cloze', 'Reserv\u00e9 una mesa al fondo [___] concentrarme mejor.',
                  ['por', 'para', 'sin', 'desde'], 1, true,
                  'Por vs Para Purpose', 'Purpose / goal before an infinitive always takes PARA.'),
                q('es-a2-r2-q3', 'vf', 'El autor se queja de que el wifi falla con frecuencia.',
                  ['Verdadero', 'Falso', 'No mencionado'], 1, true,
                  'Opposite Detail', 'He praises the connection as "rapid\u00edsima".')
              ]
            }
          ]
        },
        writing: {
          title: 'Expresi\u00f3n e interacci\u00f3n escritas',
          instructions: 'Write a polite semi-formal email to a landlord (80\u2013120 words).',
          taskType: 'Correo semiformal (A2+)',
          prompt: 'La calefacci\u00f3n de tu piso alquilado no funciona desde hace tres d\u00edas. Escribe un correo electr\u00f3nico a tu casero (se\u00f1or G\u00f3mez): explica el problema y cu\u00e1ndo empez\u00f3, indica dos horarios en los que puedes recibir al t\u00e9cnico esta semana y pide una soluci\u00f3n r\u00e1pida.',
          minWords: 80,
          maxWords: 120,
          checklist: [
            'Polite greeting (Estimado se\u00f1or G\u00f3mez)',
            'Clear description of the heating failure + start date (3 days ago)',
            'Two concrete availability windows for a technician',
            'Polite request for prompt action + formal closing'
          ],
          expectedConnectors: ['aunque', 'porque', 'adem\u00e1s', 'por eso', 'as\u00ed que', 'sin embargo', 'pero'],
          grammarMarkers: ['estimado', 'desde hace', 'le escribo para', 'podr\u00eda', 'espero su respuesta', 'un cordial saludo'],
          modelAnswer: 'Estimado se\u00f1or G\u00f3mez:\n\nLe escribo para informarle de un problema en el piso. La calefacci\u00f3n no funciona desde hace tres d\u00edas y por la noche hace mucho fr\u00edo en el sal\u00f3n. He comprobado el termostato, pero los radiadores siguen fr\u00edos.\n\nPor eso, le agradecer\u00eda que avisara a un t\u00e9cnico lo antes posible. Esta semana puedo recibirlo el mi\u00e9rcoles por la ma\u00f1ana, entre las nueve y las doce, o bien el jueves despu\u00e9s de las cinco de la tarde.\n\nEspero su respuesta pronta para confirmar la visita.\n\nUn cordial saludo,\nAlex'
        }
      },

      B1: {
        id: 'es-B1',
        lang: 'es',
        level: 'B1',
        code: 'DELE B1',
        authority: 'Instituto Cervantes',
        diplomaTitle: 'Diploma de Espa\u00f1ol como Lengua Extranjera \u2014 B1',
        hardeningLabel: '+0.5 CEFR (B1+ / B2-)',
        durationMin: 90,
        immersion: true,
        scoringMode: 'dele',
        maxPerSection: 25,
        minSectionScore: 15,
        minTotalPct: 60,
        listening: {
          title: 'Comprensi\u00f3n auditiva',
          instructions: '100 % inmersi\u00f3n en espa\u00f1ol. Tarea 1: m\u00e1x. 2 audiciones. Tarea 2 (endurecida): 1 SOLA audici\u00f3n.',
          speechRate: 1.05,
          maxPlays: 2,
          tracks: [
            {
              id: 'es-b1-l1',
              title: 'Tarea 1 \u2014 Entrevista: turismo sostenible (2 audiciones)',
              maxPlays: 2,
              transcript: 'En los \u00faltimos a\u00f1os, varias ciudades espa\u00f1olas han debatido c\u00f3mo equilibrar los ingresos del turismo con la calidad de vida vecinal. Seg\u00fan la economista Elena Navarro, limitar los pisos tur\u00edsticos no basta si no se fomenta al mismo tiempo el transporte hacia zonas menos visitadas y se regula la estacionalidad. De lo contrario, los precios del alquiler siguen expulsando a los residentes habituales del centro.',
              questions: [
                q('es-b1-l1-q1', 'mcq', 'Seg\u00fan Elena Navarro, \u00bfpor qu\u00e9 no basta con limitar los pisos tur\u00edsticos?',
                  ['Porque el turismo no genera empleo', 'Porque tambi\u00e9n hay que diversificar destinos y gestionar la estacionalidad', 'Porque los turistas prefieren hoteles rurales', 'Porque las leyes ya han resuelto el alquiler'], 1, true,
                  'Multi-Factor Cause', 'She emphasizes combining rental limits with transport diversification and seasonality management.'),
                q('es-b1-l1-q2', 'mcq', '\u00bfQu\u00e9 consecuencia advierte si no se adoptan medidas conjuntas?',
                  ['El cierre de restaurantes', 'La expulsi\u00f3n de vecinos habituales por alquileres elevados', 'La falta de gu\u00edas locales', 'La ca\u00edda del transporte p\u00fablico'], 1, false,
                  'Consequence (De lo contrario)', 'Rising rents continue pushing local residents out of the center.'),
                q('es-b1-l1-q3', 'vf', 'La economista propone prohibir totalmente el turismo en los cascos hist\u00f3ricos.',
                  ['Verdadero', 'Falso', 'No mencionado'], 1, true,
                  'Extreme Distortion', 'She advocates balancing income and livability, never a total ban.')
              ]
            },
            {
              id: 'es-b1-l2',
              title: 'Tarea 2 \u2014 P\u00f3dcast: concentraci\u00f3n y m\u00f3viles (1 SOLA AUDICI\u00d3N)',
              maxPlays: 1,
              transcript: 'Muchos estudiantes creen que alternar entre los apuntes y las redes sociales les ayuda a descansar la mente. Sin embargo, los estudios demuestran que cada interrupci\u00f3n obliga al cerebro a invertir varios minutos en recuperar la concentraci\u00f3n profunda. Incluso tener el m\u00f3vil boca abajo sobre el escritorio reduce el rendimiento; la estrategia m\u00e1s eficaz es dejarlo en otra habitaci\u00f3n durante bloques de cuarenta y cinco minutos.',
              questions: [
                q('es-b1-l2-q1', 'mcq', '\u00bfQu\u00e9 ocurre cuando el m\u00f3vil est\u00e1 boca abajo sobre la mesa?',
                  ['No afecta al estudio si est\u00e1 en silencio', 'Reduce igualmente el rendimiento cognitivo', 'Ayuda a memorizar mejor', 'Aumenta la velocidad de lectura'], 1, true,
                  'Subtle Concession (Incluso)', 'Even face-down on the desk, the phone lowers performance.'),
                q('es-b1-l2-q2', 'mcq', '\u00bfQu\u00e9 estrategia recomienda el locutor?',
                  ['Revisar mensajes cada diez minutos', 'Dejar el tel\u00e9fono en otra habitaci\u00f3n durante bloques de 45 minutos', 'Estudiar solo con libros digitales', 'Apagar internet toda la semana'], 1, false,
                  'Concrete Recommendation', 'Place the phone in another room for 45-minute focus blocks.'),
                q('es-b1-l2-q3', 'vf', 'Los estudios citados se hicieron \u00fanicamente con alumnos de secundaria.',
                  ['Verdadero', 'Falso', 'No mencionado'], 2, true,
                  'Unstated Sample', 'It refers generally to "estudiantes", not exclusively high-schoolers.')
              ]
            }
          ]
        },
        reading: {
          title: 'Comprensi\u00f3n de lectura',
          instructions: 'Analice la postura del autor, los matices y el uso del subjuntivo en contexto.',
          passages: [
            {
              id: 'es-b1-r1',
              title: 'Texto 1 \u2014 Moda r\u00e1pida y consumo responsable',
              genre: 'Editorial',
              text: 'La moda ultrarr\u00e1pida ha abaratado el acceso a la ropa, pero a costa de un enorme impacto ambiental y de prendas dise\u00f1adas para durar apenas una temporada. Aunque cada vez m\u00e1s consumidores declaran preocuparse por la sostenibilidad, a la hora de pagar suele imponerse el precio m\u00e1s bajo. Para superar este desequilibrio, varias asociaciones plantean etiquetas obligatorias que indiquen la durabilidad real de cada prenda e incentivos fiscales para los talleres de reparaci\u00f3n.',
              questions: [
                q('es-b1-r1-q1', 'mcq', '\u00bfQu\u00e9 contradicci\u00f3n destaca el editorial?',
                  ['La ropa duradera es siempre m\u00e1s barata', 'Muchos consumidores valoran la sostenibilidad pero compran guiados por el precio m\u00e1s bajo', 'Las asociaciones rechazan el reciclaje', 'Las tiendas han dejado de vender ropa barata'], 1, true,
                  'Attitude-Behavior Gap', 'Stated environmental concern clashes with price-driven checkout behavior.'),
                q('es-b1-r1-q2', 'mcq', '\u00bfQu\u00e9 medidas proponen las asociaciones?',
                  ['Prohibir las tiendas internacionales', 'Etiquetas de durabilidad real e incentivos fiscales para talleres de reparaci\u00f3n', 'Subir los impuestos a los talleres', 'Cerrar el comercio electr\u00f3nico'], 1, false,
                  'Policy Proposal', 'Durability labeling + tax incentives for repair shops.'),
                q('es-b1-r1-q3', 'vf', 'El parlamento ya ha aprobado las etiquetas obligatorias este mes.',
                  ['Verdadero', 'Falso', 'No mencionado'], 2, true,
                  'Proposed vs Enacted', 'Associations are proposing ("plantean") them; approval is not mentioned.')
              ]
            },
            {
              id: 'es-b1-r2',
              title: 'Texto 2 \u2014 Bolet\u00edn interno: trabajo h\u00edbrido',
              genre: 'Circular',
              text: 'Tras un a\u00f1o de trabajo h\u00edbrido, la encuesta interna revela un alto grado de satisfacci\u00f3n en cuanto a conciliaci\u00f3n familiar. A pesar de ello, los nuevos empleados se\u00f1alan que les cuesta integrarse en la cultura del equipo cuando casi nadie coincide en la oficina. Por este motivo, fijaremos los martes y mi\u00e9rcoles como d\u00edas comunes de colaboraci\u00f3n presencial.',
              questions: [
                q('es-b1-r2-q1', 'mcq', '\u00bfQu\u00e9 dificultad principal expresan los empleados nuevos?',
                  ['Falta de equipamiento en casa', 'Problemas para integrarse cuando nadie coincide en la oficina', 'Exceso de d\u00edas presenciales', 'Horarios nocturnos obligatorios'], 1, true,
                  'Subgroup Pain Point', 'Overall satisfaction is high, yet new hires struggle with team integration.'),
                q('es-b1-r2-q2', 'cloze', 'Es importante que todos [___] los martes para facilitar la integraci\u00f3n.',
                  ['coincidimos', 'coincidamos', 'coincid\u00edamos', 'coincidiremos'], 1, true,
                  'Subjuntivo Trigger', '"Es importante que + subjuntivo" requires "coincidamos".'),
                q('es-b1-r2-q3', 'vf', 'La encuesta mostr\u00f3 que la plantilla rechaza por completo el trabajo h\u00edbrido.',
                  ['Verdadero', 'Falso', 'No mencionado'], 1, true,
                  'Sentiment Flip', 'High satisfaction with work-life balance directly contradicts rejection.')
              ]
            }
          ]
        },
        writing: {
          title: 'Expresi\u00f3n e interacci\u00f3n escritas',
          instructions: 'Redacte una propuesta formal bien estructurada de 150 a 190 palabras completamente en espa\u00f1ol.',
          taskType: 'Carta de propuesta formal (DELE B1+)',
          prompt: 'El ayuntamiento de su ciudad ha abierto un buz\u00f3n ciudadano para mejorar la movilidad urbana. Escriba una carta formal proponiendo medidas concretas para fomentar el uso de la bicicleta y reducir el tr\u00e1fico privado: exponga la situaci\u00f3n actual, plantee dos propuestas viables, mencione un posible obst\u00e1culo y cierre con una petici\u00f3n formal.',
          minWords: 150,
          maxWords: 190,
          checklist: [
            'Encabezamiento formal dirigido al ayuntamiento y diagn\u00f3stico breve del tr\u00e1fico',
            'Dos medidas concretas para fomentar la bicicleta (carriles seguros, aparcamientos)',
            'Reconocimiento de un obst\u00e1culo (seguridad o clima) con soluci\u00f3n',
            'Uso de conectores B1 (sin embargo, a pesar de, por consiguiente) y subjuntivo'
          ],
          expectedConnectors: ['en primer lugar', 'adem\u00e1s', 'sin embargo', 'a pesar de', 'por consiguiente', 'asimismo', 'aunque', 'en conclusi\u00f3n'],
          grammarMarkers: ['es fundamental que', 'propongo que', 'fomentar', 'a pesar de', 'sin embargo', 'atentamente', 'reto'],
          modelAnswer: 'Estimados responsables de Movilidad Urbana:\n\nMe dirijo a ustedes como vecino preocupado por el aumento del tr\u00e1fico y el ruido en nuestras avenidas principales. A pesar de que la ciudad cuenta con distancias c\u00f3modas para desplazarse en bicicleta, muchos ciudadanos siguen eligiendo el coche por falta de seguridad.\n\nEn primer lugar, propongo que se ampl\u00ede la red de carriles bici f\u00edsicamente separados de los autom\u00f3viles en los ejes que conectan los barrios con el centro. Adem\u00e1s, resulta indispensable instalar aparcamientos cerrados y vigilados cerca de las estaciones de metro y tren para evitar robos.\n\nSin embargo, soy consciente de que el presupuesto municipal supone un reto importante. Por consiguiente, sugiero aplicar estas mejoras de forma progresiva, empezando por las zonas escolares y universitarias. Es fundamental que fomentemos alternativas limpias si queremos garantizar un entorno saludable para todos.\n\nAgradeciendo de antemano su atenci\u00f3n, les saluda atentamente,\nAlex'
        }
      }
    }
  };
})(window);