// Prompts Google Flow (Nano Banana, mode Image) du circuit 1 « Vallée des Pins ».
// Style B choisi le 30/11/2026 : dessin animé 2D moderne (proche du style J de Curiosity), sans personnage.
// Chaque tâche : id (fichier brut assets/raw/<id>.jpg), ratio Flow, prompt.
// node tools/prompts.js  -> assets/raw/jobs.json
const STYLE = ' Modern 2D animated-film style, flat vector colour shapes with soft cel shading and subtle gradients, '
  + 'cozy and warm, rich deep saturated colours, crisp clean edges, sunny summer afternoon light. '
  + 'No text, no letters, no numbers, no logos, no characters, no people.';
const KEY = 'plain flat solid pure MAGENTA color (#FF00FF)';
// texture qui se répète, vue de dessus
const TEX = d => `Seamless tileable game texture seen from directly above, flat orthographic top-down view, no perspective, `
  + `the pattern fills the WHOLE square image edge to edge, evenly lit, no shadows, no vignette, no border, uniform density everywhere: ${d}` + STYLE;
// texture qui se répète, vue de côté (murs)
const SIDE = d => `Seamless horizontally tileable game texture seen strictly from the side, flat orthographic view, no perspective, `
  + `fills the WHOLE image edge to edge, evenly lit, no border: ${d}` + STYLE;
// décor détouré sur fond magenta (les arbres sont verts : jamais de fond vert)
const SPRITE = d => `Single 2D video game scenery sprite for a cartoon kart racing game, seen from the front at eye level, `
  + `whole object visible and centered with empty space around it, standing on nothing: ${d} `
  + `Background: ${KEY} only, no ground, no shadow on the ground, no grass under it.` + STYLE;
// panorama lointain : l'horizon toujours à la même hauteur pour pouvoir raccorder les deux images
const PANO = d => `Very wide panoramic background for a kart racing game, distant scenery only, `
  + `the horizon line (where the far meadow meets the foot of the hills) is perfectly flat and level at exactly 75% of the image height, `
  + `the bottom 25% is a plain flat green meadow with no objects, no trees in the foreground: ${d}` + STYLE;

const JOBS = [
  // textures (1:1)
  { id: 'tex_asphalt', ratio: '1:1', prompt: TEX('dark blue-grey asphalt road surface with fine small speckles of lighter and darker grit and a few tiny cracks, no road markings, no lines.') },
  { id: 'tex_grass', ratio: '1:1', prompt: TEX('lush bright green meadow grass with small tufts, tiny clover leaves and a very few small white and yellow flowers, scattered evenly.') },
  { id: 'tex_dirt', ratio: '1:1', prompt: TEX('warm brown packed earth with small pebbles, little stones and a few thin roots, scattered evenly.') },
  { id: 'tex_fence', ratio: '16:9', prompt: SIDE('a racetrack safety barrier made of thick horizontal wooden planks painted in alternating blue and white blocks, wooden posts at regular intervals, the barrier fills the image from top to bottom.') },
  // panoramas (16:9)
  { id: 'pano_a', ratio: '16:9', prompt: PANO('a sunny alpine valley: distant snow-capped mountain peaks, layered blue-green hills covered with dark pine forests, a small waterfall, a deep blue sky with big soft white cumulus clouds.') },
  { id: 'pano_b', ratio: '16:9', prompt: PANO('a sunny alpine valley: a wide distant mountain range with snowy summits, rolling hills with pine forests, a tiny wooden chalet village far away, a deep blue sky with big soft white cumulus clouds.') },
  // décors (1:1)
  { id: 'spr_pine1', ratio: '1:1', prompt: SPRITE('one tall slim dark green fir tree with layered drooping branches and a short brown trunk.') },
  { id: 'spr_pine2', ratio: '1:1', prompt: SPRITE('one wide bushy pine tree with rounded layered branches in two shades of green and a short brown trunk.') },
  { id: 'spr_oak', ratio: '1:1', prompt: SPRITE('one round leafy deciduous tree with a big fluffy bright green crown and a thick brown trunk.') },
  { id: 'spr_bush', ratio: '1:1', prompt: SPRITE('one low round green bush with a few small pink flowers.') },
  { id: 'spr_rock', ratio: '1:1', prompt: SPRITE('one big grey boulder with soft moss on top.') },
  { id: 'spr_chalet', ratio: '1:1', prompt: SPRITE('one small cute alpine wooden chalet with a steep roof, flower boxes under the windows and a stone chimney, seen from the front.') },
  { id: 'spr_stand', ratio: '16:9', prompt: SPRITE('a small open-air wooden grandstand with three rows of empty benches under a red and white striped canopy, seen from the front, colourful pennant flags on top.') },
  { id: 'spr_cow', ratio: '1:1', prompt: SPRITE('one cute cartoon alpine cow standing in profile, white with brown patches, a big bell on its collar.') },
  { id: 'spr_balloon', ratio: '9:16', prompt: SPRITE('one hot air balloon with bright red, yellow and blue vertical stripes and a small wicker basket.') },
  { id: 'spr_arch', ratio: '16:9', prompt: SPRITE('a wide racing start and finish arch: two wooden pillars wrapped with flags supporting a big horizontal banner with a black and white checkered pattern, the opening between the pillars is wide and empty.') },
];
// barrières v2 (30/11 : la 1re jugée moche et monotone) : bois dans les lignes droites, pneus ou foin dans les virages.
// Fond magenta = trous (on voit le décor à travers). La barrière doit occuper toute la hauteur et se répéter en largeur.
const BARRIER = d => `Seamless horizontally tileable 2D game asset for a cartoon kart racing game, seen STRICTLY from the side, `
  + `flat orthographic side view, no perspective: ${d} It runs across the ENTIRE image width from the left edge to the right edge `
  + `and fills the whole image height from top to bottom, both side edges cut the object so it tiles seamlessly. `
  + `Every gap and the background is ${KEY}, no ground, no sky, no shadow.` + STYLE;
JOBS.push(
  { id: 'bar_wood', ratio: '16:9', prompt: BARRIER('a rustic alpine wooden fence: two thick horizontal rails of natural honey-brown wood, sturdy round wooden posts at regular intervals with rounded tops, wood grain and knots, small wildflowers and grass tufts along the bottom edge, big gaps between the rails.') },
  { id: 'bar_tyres', ratio: '16:9', prompt: BARRIER('a racetrack tyre wall: black tyres stacked three high in neat columns, each column painted alternately bright red and white, chunky treads, glossy highlights.') },
  { id: 'bar_hay', ratio: '16:9', prompt: BARRIER('a row of big round golden straw hay bales lined up side by side touching each other, wrapped with thin red strings, a few loose straws.') },
);
// repères (30/11) : château, moulin (corps + pales séparées pour les faire tourner), chapelle
JOBS.push(
  { id: 'spr_castle', ratio: '16:9', prompt: SPRITE('a fairytale alpine stone castle with several round towers topped by pointed dark blue slate roofs, a big central keep, colourful flags on the towers, standing on top of a small green grassy hill with grey rocks, the bottom of the hill is flat.') },
  { id: 'spr_mill', ratio: '9:16', prompt: SPRITE('a traditional windmill tower WITHOUT its sails: a tall tapered round body of white plaster with dark wooden beams, small windows, a little wooden door at the bottom, a dark wooden cap roof, a round wooden hub on the front near the top where the sails attach. NO sails, NO blades.') },
  { id: 'spr_sails', ratio: '1:1', prompt: SPRITE('ONLY the four sails of a windmill, seen straight from the front: four long wooden lattice blades with white canvas, forming a big X, all four blades exactly the same length, the round wooden hub exactly at the center of the image, nothing else.') },
  { id: 'spr_chapel', ratio: '9:16', prompt: SPRITE('a small white alpine chapel with a tall bell tower topped by a green copper onion dome and a small golden cross, a dark shingle roof, a round window and a wooden door.') },
);
// tunnel (30/11) : paroi intérieure qui se répète + façade d'entrée dont l'ouverture est en magenta (transparente)
JOBS.push(
  { id: 'tex_tunnel', ratio: '1:1', prompt: SIDE('the inside wall of an old mountain tunnel: rough grey and brown stone blocks of different sizes laid in mortar, a few small cracks and patches of moss, evenly lit.') },
  { id: 'spr_portal', ratio: '16:9', prompt: `2D game asset, strictly front view, flat orthographic, no perspective: the stone entrance portal of a road tunnel dug into a grassy mountainside, a wide and low semi-elliptical arch made of big carved grey stone blocks with a keystone, grass, rocks and a few small pine trees on top of the portal, the portal is much WIDER than tall. The opening of the arch and everything around the portal is ${KEY}: the arch opening is completely empty and filled with ${KEY}, no road, no ground at the bottom.` + STYLE },
);
// ---------- pilotes (02/12) : propositions pour le kart principal, mignon / chibi, personnages ORIGINAUX
const CSTYLE = ' Modern 2D animated-film style matching a cozy cartoon racing game: flat vector colour shapes with soft cel shading and subtle gradients, '
  + 'rich saturated colours, crisp clean edges, warm sunny light. Original character design, not based on any existing franchise. No text, no letters, no logos.';
const CHAR = d => `Character design concept for an original cute kart racing video game: ${d} Chibi proportions with a big round head and a small body, `
  + `big expressive shiny eyes, soft rounded shapes, joyful confident expression, both hands on the steering wheel, `
  + `three-quarter front view of the whole kart and driver, plain soft light grey background, no ground.` + CSTYLE;
JOBS.push(
  { id: 'c_fox', ratio: '1:1', prompt: CHAR('a chubby little fox cub racer with huge fluffy ears and a big fluffy tail, aviator goggles on its forehead and a red scarf, driving a small round orange go-kart with flame stickers.') },
  { id: 'c_bunny', ratio: '1:1', prompt: CHAR('a round soft mochi-like white bunny with long floppy ears sticking out of a tiny red racing helmet, rosy cheeks, driving a small round strawberry-pink go-kart with a little spoiler.') },
  { id: 'c_kid', ratio: '1:1', prompt: CHAR('a chibi kid racer wearing an oversized round blue helmet with a yellow star, big goggles and a red racing jumpsuit, driving a small chunky red and white go-kart.') },
  { id: 'c_dragon', ratio: '1:1', prompt: CHAR('a tiny chubby green baby dragon with stubby little wings, one small horn and a yellow bandana, driving a small leaf-green go-kart with a big shiny exhaust pipe.') },
  { id: 'c_robot', ratio: '1:1', prompt: CHAR('a small round cute robot with a big glowing screen as a face showing happy pixel eyes, a little antenna with a ball on top, driving a small metallic yellow go-kart with blue lights.') },
  { id: 'c_cat', ratio: '1:1', prompt: CHAR('a chubby black and white cat with a racing cap worn backwards, fingerless gloves and a cheeky grin, driving a small purple go-kart with lightning stickers.') },
);
// comme CHAR, mais la vue et le fond sont donnés dans la description
const CHARV = d => `Character design for an original cute kart racing video game: ${d} Chibi proportions with a big round head and a small body, `
  + 'big expressive shiny eyes, soft rounded shapes, joyful confident expression, both front paws on the steering wheel, no ground, no shadow.' + CSTYLE;
// pilote principal retenu (02/12) : renard, variante b (c_fox_2) — volant mal placé (dans la portière) à corriger
const FOX = 'orange fox cub with huge fluffy ears and a big fluffy white-tipped tail, brown aviator goggles on its forehead, red scarf, '
  + 'small round orange go-kart with yellow flame stickers, black tyres';
JOBS.push(
  { id: 'fox_ref', ratio: '1:1', ref: 'c_fox_2', prompt: `Same character and same kart as the reference image, identical design, proportions and colours (${FOX}). `
    + 'CORRECTION: the steering wheel sits on a short steering column in the CENTER of the cockpit, directly in front of the driver\'s chest, '
    + 'both front paws holding it; nothing attached to the side door. Three-quarter front view of the whole kart and driver, chibi proportions, '
    + `joyful expression. Background: ${KEY} only, no ground, no shadow.` + CSTYLE },
  // 2e essai : dans fox_ref, le kart regardait à gauche et le renard à droite, la colonne du volant partait dans la portière
  { id: 'fox_ref2', ratio: '1:1', ref: 'c_fox_2', prompt: 'Same fox character as the reference image: identical face, ears, aviator goggles, red scarf, fluffy tail and colours. '
    + 'Redraw the kart so the scene is physically correct: the kart and the driver face the SAME direction, toward the viewer at a front three-quarter angle, '
    + 'we clearly see the front bumper, both headlights and the short hood IN FRONT of the driver. The steering wheel is right in front of the driver\'s chest, '
    + 'tilted toward him, mounted on a short column that goes FORWARD into the dashboard toward the hood, never sideways into a door. '
    + 'The kart is a small open-cockpit go-kart with a rounded orange body, yellow and red flame stickers on its sides, four chunky black tyres and a small exhaust pipe at the back. '
    + `Both front paws on the steering wheel, joyful expression, chibi proportions. Background: ${KEY} only, no ground, no shadow.` + CSTYLE },
  // 3e essai SANS référence (la référence fait recopier la mauvaise composition) : kart qui arrive vers nous
  { id: 'fox_front', ratio: '1:1', prompt: CHARV('a chubby little orange fox cub with huge fluffy ears with cream insides, a big fluffy orange tail with a white tip, '
    + 'brown leather aviator goggles pushed up on its forehead, a red scarf flapping in the wind. It drives a small rounded open-cockpit orange go-kart '
    + 'with yellow and red flame stickers on the sides, round headlights and four chunky black tyres. VIEW: the kart is coming straight TOWARD the viewer, '
    + 'seen from the front and slightly from the left; we see the front bumper, both headlights and the short hood in the foreground. '
    + 'The driver sits behind the hood and faces the viewer; the steering wheel is between the driver and the viewer, in front of his chest, '
    + 'its column going forward into the dashboard. Background: plain flat solid pure MAGENTA color (#FF00FF) only.') },
);
// pilote principal validé (02/12) : fox_front_1. Planche 8 angles pour le jeu (sprite choisi selon l'angle de la caméra)
JOBS.push(
  { id: 'fox_turn', ratio: '16:9', ref: 'fox_front_1', prompt: 'Character turnaround sprite sheet for a kart racing video game: the SAME fox character driving the SAME orange go-kart as the reference image, '
    + 'identical design, colours, goggles, red scarf, fluffy tail and flame stickers in every view. 8 views of the kart and driver rotating in place, '
    + 'arranged in TWO ROWS of 4, read left to right: top row 1) front view 2) front-right three-quarter view 3) right side profile facing right '
    + '4) back-right three-quarter view; bottom row 5) back view seen from directly behind (we see the rear of the kart with its exhaust pipe, '
    + 'the back of the driver\'s head, both ears and the fluffy tail) 6) back-left three-quarter view 7) left side profile facing left '
    + '8) front-left three-quarter view. In every view the driver sits inside the kart facing the same direction as the kart, both paws on the steering wheel. '
    + 'CRUCIAL: every view is drawn at exactly the same scale and the same height, wheels on the same baseline in each row, wide empty gaps between views, nothing overlapping. '
    + `Background: ${KEY} only, no grid lines, no frame borders, no numbers, no text, no shadow.` + CSTYLE },
);
// vues intermédiaires arrière (02/12, « plus fluide ») : ±20° et ±65° entre les vues de fox_turn_2
JOBS.push(
  { id: 'fox_rear', ratio: '16:9', ref: 'fox_turn_2', prompt: 'Using the SAME fox character driving the SAME orange go-kart as the reference sprite sheet '
    + '(identical design, colours, goggles, red scarf, fluffy white-tipped tail, flame stickers, same drawing scale), draw 4 NEW in-between views '
    + 'of the kart driving AWAY from the viewer, in ONE ROW, left to right: '
    + '1) seen from behind, the kart turned slightly so its nose points a little to the LEFT (about 20 degrees): we see the rear and a thin sliver of its right side '
    + '2) nose pointing further to the LEFT (about 65 degrees): we see a lot of its right side and part of the rear '
    + '3) seen from behind, nose pointing a little to the RIGHT (about 20 degrees): the rear and a thin sliver of its left side '
    + '4) nose pointing further to the RIGHT (about 65 degrees): a lot of its left side and part of the rear. '
    + 'In every view the driver sits inside the kart facing the same direction as the kart, both paws on the steering wheel, we see the back of his head, ears and tail. '
    + 'CRUCIAL: all 4 views at exactly the same scale and height as the reference views, wheels on one baseline, wide empty gaps, nothing overlapping. '
    + `Background: ${KEY} only, no grid lines, no frame borders, no numbers, no text, no shadow.` + CSTYLE },
);
// effets (02/12) : bouffée de fumée de dérapage (détourée, teintée en jeu)
JOBS.push(
  { id: 'fx_smoke', ratio: '1:1', prompt: 'Single 2D game visual effect sprite: ONE fluffy cartoon tire-smoke puff cloud, made of a few round billowy bubbles '
    + 'merged together, pure white with soft light grey and pale blue-grey cel shading on its lower side, thick soft shapes, no outline or a very thin '
    + `light grey outline, centered with empty space around it. Background: ${KEY} only, no ground, no shadow.` + CSTYLE },
);
// flammes de turbo stylisées (02/12) : jet vu de côté (posé en croix dans l'axe du kart) + gerbe vue de dos (face caméra)
const FLAMEP = (view, pal) => `Single 2D game visual effect sprite for a cartoon kart racing game: ${view} `
  + `Stylized cartoon fire in the style of a modern animated film: bold flat shapes, crisp clean edges, ${pal}, `
  + `a few small sparks around it. Background: ${KEY} only, nothing else.` + CSTYLE;
const ORANGE = 'a blazing white-hot core, then bright yellow, then vivid orange, with deep red curling tongue tips';
const BLUE = 'a blazing white-hot core, then bright cyan, then vivid electric blue, with deep indigo curling tongue tips, no pink, no purple';
const JET_SIDE = 'a horizontal rocket-exhaust flame jet seen from the side, pointing to the LEFT: its narrow round base is at the right edge, it widens, '
  + 'then splits into three or four wavy pointed flame tongues toward the left, the jet fills the whole width of the image.';
const JET_BACK = 'a round rocket-exhaust flame burst seen from directly behind, blasting straight toward the viewer: a bright circular core '
  + 'surrounded by a ring of wavy pointed flame tongues radiating outward like a star, centered.';
JOBS.push(
  { id: 'fx_flame_side', ratio: '16:9', prompt: FLAMEP(JET_SIDE, ORANGE) },
  { id: 'fx_flame_side_blue', ratio: '16:9', prompt: FLAMEP(JET_SIDE, BLUE) },
  { id: 'fx_flame_back', ratio: '1:1', prompt: FLAMEP(JET_BACK, ORANGE) },
  { id: 'fx_flame_back_blue', ratio: '1:1', prompt: FLAMEP(JET_BACK, BLUE) },
);
// décor en 3D (03/12) : matières des barrières en volume, façades des maisons du village, touffes d'herbe
// (tout en 16:9 : les textures sont recadrées au centre et répétées en miroir dans le jeu)
const FACADE = d => `Flat orthographic front elevation of a building facade for a cartoon kart racing game, seen perfectly straight on, `
  + `no perspective, no vanishing lines, the wall fills the WHOLE image edge to edge: no sky, no ground, no street, no roof visible, `
  + `the facade is cut flat at all four image borders: ${d}` + STYLE;
JOBS.push(
  { id: 'tex_wood2', ratio: '16:9', prompt: TEX('weathered warm brown wooden planks running horizontally, visible wood grain, a few knots and nail heads, thin dark gaps between planks.') },
  { id: 'tex_hay', ratio: '16:9', prompt: TEX('golden dry straw hay, densely packed long strands mostly running in the same direction, a few lighter and darker strands.') },
  { id: 'tex_roof', ratio: '16:9', prompt: TEX('red-brown clay roof tiles in regular overlapping rows, slightly varied tile colours, a little moss.') },
  { id: 'tex_plaster', ratio: '16:9', prompt: TEX('warm cream rough plaster wall with subtle soft stains and a few tiny cracks.') },
  { id: 'fac_chalet', ratio: '16:9', prompt: FACADE('a two-storey alpine chalet: stone ground floor with a green wooden door and two windows, upper floor in warm wood with a long carved wooden balcony overflowing with red geraniums, windows with green shutters.') },
  { id: 'fac_bakery', ratio: '16:9', prompt: FACADE('a cozy village bakery: ground floor with a big shop window full of bread and pastries under a red and white striped awning, a blue door, upper floor in pale yellow plaster with two windows with flower boxes.') },
  { id: 'fac_inn', ratio: '16:9', prompt: FACADE('a half-timbered village inn: white plaster between dark brown timber beams, an arched wooden double door, small-paned windows with flower boxes, a wrought-iron hanging sign with a painted mug (no letters).') },
  { id: 'fac_house', ratio: '16:9', prompt: FACADE('a pastel blue village house: three windows with white shutters on each floor, ivy climbing on one side, a little wooden door with a lantern, flower pots.') },
  { id: 'spr_tuft', ratio: '16:9', prompt: SPRITE('one clump of tall wild meadow grass: thin green blades of several shades, some bent, a few seed heads.') },
  { id: 'spr_flowers', ratio: '16:9', prompt: SPRITE('one small clump of wildflowers: white daisies, yellow buttercups and purple clover among green leaves.') },
);
// train du passage à niveau (03/12) : textures collées sur des blocs 3D
const TRAIN = d => `Flat orthographic side elevation for a cartoon kart racing game, seen perfectly from the side, no perspective, `
  + `the object fills the WHOLE image edge to edge, cut flat at all four borders, no sky, no ground, no rails: ${d}` + STYLE;
JOBS.push(
  { id: 'trn_loco_side', ratio: '16:9', prompt: TRAIN('the side of a cheerful red and cream vintage diesel locomotive body: long panel with round portholes, a cab window near one end, gold trim lines, rivets.') },
  { id: 'trn_wagon_side', ratio: '16:9', prompt: TRAIN('the side of a green wooden passenger wagon: a row of six big windows with warm yellow light inside, gold trim lines, a door at each end.') },
  { id: 'trn_loco_front', ratio: '16:9', prompt: TRAIN('the FRONT face of the same red and cream vintage diesel locomotive seen straight on: two big round headlights, a wide windscreen with two panes, a cow-catcher grille at the bottom, centered and filling the image height.') },
);
// animaux (03/12) : de profil pour pouvoir traverser la piste (retournés en miroir dans l'autre sens)
JOBS.push(
  { id: 'spr_cow2', ratio: '1:1', prompt: SPRITE('one cute cartoon brown alpine cow with small horns, grazing with its head down to the ground, seen in profile.') },
  { id: 'spr_sheep', ratio: '1:1', prompt: SPRITE('one cute cartoon fluffy white sheep with a black face and black legs, walking, seen in profile.') },
  { id: 'spr_goat', ratio: '1:1', prompt: SPRITE('one cute cartoon alpine goat, brown and white with curved horns and a little beard, walking, seen in profile.') },
  { id: 'spr_pig', ratio: '1:1', prompt: SPRITE('one cute cartoon round pink pig with a curly tail, trotting, seen in profile.') },
  { id: 'spr_hen', ratio: '1:1', prompt: SPRITE('one cute cartoon brown hen with a red comb, walking, seen in profile.') },
  { id: 'spr_ducks', ratio: '16:9', prompt: SPRITE('a mother duck followed by four little yellow ducklings walking in a single line, all seen in profile, facing the same direction.') },
);

// ---------- concurrents (15/12) : faits comme le renard (vue de face sans référence, puis planche 8 angles, puis vues arrière).
// Demande : moins sage que Mario Kart, des têtes de petits voyous rigolos. Couleur du kart = couleur du concurrent dans ROSTER.
const RIVALS = {
  bolt: 'a chubby little yellow robot with a round glass dome head showing two cheeky glowing pixel eyes and a crooked grin, a bent antenna with a red ball, '
    + 'riveted metal body, driving a small rounded ORANGE go-kart with black lightning stickers, round headlights and four chunky black tyres',
  kiki: 'a round fluffy white bunny with long floppy ears sticking out of a small dented red racing helmet, rosy cheeks, a mischievous smirk showing one tooth, '
    + 'a band-aid on the cheek, driving a small rounded strawberry-PINK go-kart with a little rear spoiler, round headlights and four chunky black tyres',
  rex: 'a tiny chubby green baby dragon with stubby wings, one small horn, a yellow bandana around the neck and a smug toothy grin with a little puff of smoke from the nostrils, '
    + 'driving a small rounded leaf-GREEN go-kart with a big shiny chrome exhaust pipe, round headlights and four chunky black tyres',
  nova: 'a chubby black and white tuxedo cat with a backwards racing cap, fingerless gloves, a scar over one eye and a cocky grin, '
    + 'driving a small rounded PURPLE go-kart with yellow lightning stickers, round headlights and four chunky black tyres',
  zip: 'a chubby little raccoon bandit with a black eye mask, a striped fluffy tail, a blue bandana and a sly grin, '
    + 'driving a small rounded CYAN go-kart with white star stickers, round headlights and four chunky black tyres',
};
for (const [id, d] of Object.entries(RIVALS)) JOBS.push(
  { id: `${id}_front`, ratio: '1:1', prompt: CHARV(`${d}. Cheeky troublemaker attitude. VIEW: the kart is coming straight TOWARD the viewer, `
    + 'seen from the front and slightly from the left; we see the front bumper, both headlights and the short hood in the foreground. '
    + 'The driver sits behind the hood and faces the viewer; the steering wheel is between the driver and the viewer, in front of the chest, '
    + `its column going forward into the dashboard. Background: ${KEY} only.`) },
);
if (typeof module !== 'undefined') {
  const fs = require('fs'), path = require('path');
  if (require.main === module) {
    const out = path.join(__dirname, '..', 'assets', 'raw', 'jobs.json');
    fs.mkdirSync(path.dirname(out), { recursive: true });
    fs.writeFileSync(out, JSON.stringify(JOBS, null, 1));
    console.log(JOBS.length, 'tâches ->', out);
  }
  module.exports = { JOBS };
}
