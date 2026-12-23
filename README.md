# Kartattack

Jeu de course de karts façon années N64, jouable dans le navigateur (Three.js, un seul fichier `index.html`).

Six pilotes, dérapage avec turbo, objets, coups de batte, 3 tours. De 1 à 4 joueurs sur le même écran.

## Jouer

- En ligne (ordinateur ou téléphone en paysage) : https://kriksylks-blip.github.io/Kartattack/
- En local : `python -m http.server 8765` dans ce dossier, puis http://localhost:8765

## Modes

L'accueil propose la **course** (3 tours contre les pilotes de l'ordinateur, de 1 à 4 joueurs en écran partagé) et le **contre-la-montre** (seul sur la piste, record gardé dans le navigateur) ; on y règle aussi la méchanceté des ordinateurs. Ensuite chacun choisit son pilote.

Pour jouer à plusieurs, chaque joueur rejoint l'écran de choix avec sa touche : clavier gauche `Espace` (il pilote avec Z Q S D, saute avec Espace, objet E, batte F), clavier droit `Entrée` (flèches, saut Maj droite, objet Entrée, batte Ctrl droit ou `:`), chaque manette `A`. Il se déplace sur les pilotes puis valide ; quand tout le monde a validé, on valide encore pour partir. Échap revient en arrière ; en course, Échap met en pause et Entrée ramène à l'accueil. Sur téléphone, un toucher sur un mode puis un toucher sur un pilote lance la course (« ◀ Retour » en haut à gauche).

`?play=1` dans l'adresse saute l'accueil (course en solo directe).

## Commandes (solo)

| Action | Clavier | Manette | Téléphone |
|---|---|---|---|
| Accélérer | ↑ / W | A / RT | automatique |
| Freiner, reculer | ↓ / S | B / LT | FREIN |
| Tourner | ← → / A D | stick gauche | ◀ ▶ |
| Saut + dérapage | Espace / Maj | RB / X | DÉRAPAGE |
| Objet | E | LB / Y | OBJET |
| Gant vers l'arrière | ↓ + E | B + LB | FREIN + OBJET |
| Coup de batte (garder pour charger) | F / Q | Y | BATTE |
| Pause | Échap | Start | II |
| Son / musique | M / N | | |

Le circuit a du relief : trois bosses après le départ, une longue montée jusqu'à un sommet où l'on décolle, une descente technique vers le village, le plateau du tunnel, puis un ravin à franchir d'un saut à la sortie du tunnel (en dessous d'environ 100 km/h on tombe dans le torrent et on repart sur l'autre bord) et la plongée vers le passage à niveau. En descente on prend de la vitesse, en montée on en perd.

Appuie sur Espace (ou Maj) en tournant : le kart saute et part en dérapage. Il continue tant que tu gardes la direction (ou la touche) ; lâche pour le turbo. Plus tu le tiens, plus le turbo est fort : bleu après ~1 s, orange après ~2 s, déclenché au relâchement.

Les pilotes : Roux le renard et cinq petits voyous, Bolt le robot, Kiki la lapine, Rex le bébé dragon, Nova le chat et Zip le raton laveur, tous en sprites 8 angles dessinés dans Google Flow.

Les coups : la batte de baseball balaie le kart d'à côté (« BONK ! ») ; garde la touche pour la charger (elle tremble et rougeoie) : chargée à fond, c'est un « HOME RUN ! » au ralenti avec sifflet à coulisse, les objets envoient l'adversaire en salto, noirci de suie, en perdant une roue et des boulons. Les gros chocs déclenchent une case d'impact façon manga et des onomatopées (BOUM, PAF, BIM, VLAN, CRAC…). Au turbo, la caméra décroche, l'angle de vue s'ouvre et des traits de vitesse arrivent des bords de l'écran ; au gros freinage la caméra plonge vers l'avant.

## Course

- Objets selon la place : devant, plutôt de quoi se défendre (flaque, gant, klaxon) ; derrière, de quoi remonter (turbo, méga-bond, lunette). En contre-la-montre, toujours un turbo.
- Les ordinateurs suivent une ligne de course, dérapent pour gagner un mini-turbo, vont chercher boîtes et pièces, évitent flaques et rochers. La difficulté règle leur vitesse et la fréquence de leurs dérapages.
- Temps au tour, meilleur tour, annonce du dernier tour, avertissement « mauvais sens ».
- Contre-la-montre : la meilleure course est enregistrée dans le navigateur et rejouée en fantôme, avec l'écart affiché quatre fois par tour.
- `H` affiche l'aide des commandes (elle apparaît aussi pendant la pause).

## Image et performances

- Trois niveaux de qualité : 2 (ordinateur), 1 (téléphone), 0 (sans ombres ni post-traitement). Le jeu baisse seul la résolution puis le niveau si l'appareil peine ; `?q=0`, `?q=1` ou `?q=2` force un niveau.
- Arbres, buissons et rochers modélisés dans Blender (`tools/blender/nature.py` → `assets/models/nature.glb`), dessinés en instances, avec une version simplifiée au loin.
- Le décor fixe est fusionné par matériau et par secteur au chargement (`bakeStatics`) ; un nouvel objet immobile s'ajoute avec `addStatic(objet)`.

## Suite possible

Course en ligne, nouveaux circuits.

## Sons

- Voix des pilotes : chacun crie quand il prend un coup, se moque quand il en met un, nargue en doublant, pleurniche quand on le double, hurle en tombant dans le ravin, fanfaronne ou pleure à l'arrivée. Répliques écrites pour chaque caractère, générées avec Kyutai Pocket TTS (voix du catalogue) puis passées à une hauteur et un effet propres à chacun (`tools/vox/` : `lines.json`, `gen_vox.py`, fichiers dans `assets/audio/vox/`).

- Moteur : boucle « racing car engine sound loops » de domasx2 (OpenGameArt, licence CC0), raccord de boucle retravaillé.
- Chocs : vrais enregistrements du pack « Impact Sounds » de Kenney (www.kenney.nl, licence CC0), dans `assets/audio/sfx/` (tôle, métal, coups de poing, bois de la batte, verre, cloche) ; le grave qui tape reste synthétisé dessous.
