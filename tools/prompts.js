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
