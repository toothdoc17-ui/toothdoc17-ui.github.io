// Turns the chosen changes into the written request for the image service.
const CHANGES = {
  corridors: { label: 'Fill the dark corners', tip: 'Widens the upper arch so back teeth show at the corners of the smile (buccal corridors).',
    ask: 'Widen the upper arch so the upper premolars and first molars fill the dark buccal corridors on both sides, getting gradually smaller and more shaded toward the corners of the mouth, with only a thin natural shadow left at each corner' },
  forward: { label: 'Bring front teeth forward', tip: 'Makes the upper front teeth fuller and closer to the lip.',
    ask: 'Bring the six upper front teeth visibly forward toward the lips: slightly larger in the frame, fuller facial surfaces, brighter highlights on the front surfaces, and less shadow from the upper lip' },
  gaps: { label: 'Close gaps', tip: 'Closes spaces between the upper teeth.',
    ask: 'Close every space between the upper teeth with natural contact points and natural gum papillae, keeping the central incisors equal in width' },
  straighten: { label: 'Straighten', tip: 'Lines up rotated or crowded upper teeth.',
    ask: 'Align rotated, tipped or crowded upper teeth into one smooth, symmetrical arch' },
  edges: { label: 'Even the edges', tip: 'Repairs worn or chipped edges and follows the curve of the lower lip.',
    ask: 'Restore worn, chipped or uneven upper biting edges so they follow the curve of the lower lip, with the central incisors slightly longer than the lateral incisors' },
  canines: { label: 'Soften canine tips', tip: 'Rounds pointed canines.',
    ask: 'Gently round the pointed tips of the upper canines' },
  gums: { label: 'Level the gum line', tip: 'Evens the gum heights over the upper front teeth.',
    ask: 'Level the gum line above the upper front teeth so the left and right sides match, with healthy pink gum tissue' }
};
const SHADES = {
  keep: { label: 'Keep shade', ask: 'Do not whiten: keep the tooth colour exactly as it is in the photo, with the same yellow warmth and the same darkness, tooth by tooth' },
  natural: { label: 'Natural (A1)', ask: 'Lighten the teeth to a natural VITA A1 shade, keeping translucent edges and a slightly warmer tone near the gums' },
  bright: { label: 'Bright (B1)', ask: 'Lighten the teeth to a bright natural VITA B1 shade: light ivory with a trace of warmth, clearly lighter than now but never paper white or blue-white, keeping translucent edges, slightly deeper colour near the gums and on the canines, and natural surface texture' },
  bleach: { label: 'Bleach (OM2)', ask: 'Lighten the teeth to a very bright bleached OM2 shade, keeping natural surface texture so they do not look flat or opaque' }
};
const SHAPES = {
  own: { label: 'Keep shape', ask: '' },
  soft: { label: 'Soft', ask: 'Give the upper front teeth softly rounded corners' },
  oval: { label: 'Oval', ask: 'Give the upper front teeth an oval outline that narrows gently at the biting edge' },
  square: { label: 'Square', ask: 'Give the upper front teeth a squarer outline with flatter edges and tighter corners' }
};
const AMOUNTS = {
  subtle: { label: 'Subtle', ask: 'Keep the overall change subtle, so it is noticed only side by side' },
  moderate: { label: 'Moderate', ask: 'Make the overall change clear but natural' },
  full: { label: 'Full', ask: 'Make the overall change strong and obvious at first glance, while still looking like real teeth' }
};
function buildPrompt(p) {
  const lines = Object.keys(CHANGES).filter(k => p.changes.includes(k)).map(k => CHANGES[k].ask);
  lines.push(SHADES[p.shade].ask);
  if (SHAPES[p.shape].ask) lines.push(SHAPES[p.shape].ask);
  const leave = [['gaps', 'gaps between teeth'], ['straighten', 'tooth rotations'], ['edges', 'worn or uneven edges']].filter(x => !p.changes.includes(x[0])).map(x => x[1]);
  if (leave.length) lines.push('Leave these as they are now, because the doctor did not ask to treat them: ' + leave.join(', '));
  if (p.note) lines.push('Doctor\'s added request, about the teeth only: ' + p.note);
  lines.push(AMOUNTS[p.amount].ask);
  const both = p.arch === 'both';
  return 'Edit this close-up smile photograph to illustrate a dental smile makeover. Change only the ' +
    (both ? 'upper and lower teeth. ' + (p.shade === 'keep' ? '' : 'Match the lower teeth to the new upper shade. ') + (p.changes.includes('straighten') ? 'Line up the lower front teeth too.' : 'Do not move the lower teeth.') : 'upper teeth.') + '\n' +
    lines.map(l => '- ' + l + '.').join('\n') +
    '\nKeep everything else exactly as it is: lips, lip position, skin, facial hair, ' +
    (p.changes.includes('gums') ? '' : 'gums, ') + (both ? '' : 'lower teeth, ') +
    'lighting, colour balance, framing and camera angle. The teeth must look like real enamel in the same light as the photo. Photorealistic. No text.';
}
if (typeof module !== 'undefined') module.exports = { buildPrompt };
