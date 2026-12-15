# Kartattack

Jeu de course de karts façon années N64, jouable dans le navigateur (Three.js, un seul fichier `index.html`).

Prototype sans textures : circuit en 3D simple, décors en sprites 2D, dérapage avec turbo, objets, 5 adversaires, 3 tours.

## Jouer

- En ligne (ordinateur ou téléphone en paysage) : https://kriksylks-blip.github.io/Kartattack/
- En local : `python -m http.server 8765` dans ce dossier, puis http://localhost:8765

## Commandes

| Action | Clavier | Manette | Téléphone |
|---|---|---|---|
| Accélérer | ↑ / W | A / RT | automatique |
| Freiner, reculer | ↓ / S | B / LT | FREIN |
| Tourner | ← → / A D | stick gauche | ◀ ▶ |
| Saut + dérapage | Espace / Maj | RB / X | DÉRAPAGE |
| Objet | E | LB / Y | OBJET |
| Gant vers l'arrière | ↓ + E | B + LB | FREIN + OBJET |
| Coup de batte | F / Q | Y | BATTE |
| Pause | Échap | Start | II |
| Son / musique | M / N | | |

Le circuit a du relief : trois bosses après le départ, une longue montée jusqu'à un sommet où l'on décolle, une descente technique vers le village, le plateau du tunnel, puis un ravin à franchir d'un saut à la sortie du tunnel (en dessous d'environ 100 km/h on tombe dans le torrent et on repart sur l'autre bord) et la plongée vers le passage à niveau. En descente on prend de la vitesse, en montée on en perd.

Appuie sur Espace (ou Maj) en tournant : le kart saute et part en dérapage. Il continue tant que tu gardes la direction (ou la touche) ; lâche pour le turbo. Plus tu le tiens, plus le turbo est fort : bleu après ~1 s, orange après ~2 s, déclenché au relâchement.

Les pilotes : le renard (toi) et cinq petits voyous, Bolt le robot, Kiki la lapine, Rex le bébé dragon, Nova le chat et Zip le raton laveur, tous en sprites 8 angles dessinés dans Google Flow.

Les coups : la batte de baseball balaie le kart d'à côté (« BONK ! », parfois « HOME RUN ! »), les objets envoient l'adversaire en salto, noirci de suie, en perdant une roue et des boulons. Les gros chocs déclenchent une case d'impact façon manga et des onomatopées (BOUM, PAF, BIM, VLAN, CRAC…). Au turbo, la caméra décroche, l'angle de vue s'ouvre et des traits de vitesse arrivent des bords de l'écran ; au gros freinage la caméra plonge vers l'avant.

## Suite prévue

Textures de piste, panorama du ciel et pilotes en sprites 8 angles générés avec Google Flow.

## Sons

- Moteur : boucle « racing car engine sound loops » de domasx2 (OpenGameArt, licence CC0), raccord de boucle retravaillé.
