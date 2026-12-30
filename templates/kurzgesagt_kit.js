// Reusable Kurzgesagt SVG Component Helpers (keeps per-video HTML tiny & token-cheap)
window.K = {
  clamp: (v, min, max) => Math.max(min, Math.min(max, v)),
  easeOutBack: (t) => {
    const c1 = 1.70158, c3 = c1 + 1;
    return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
  },
  easeInOut: (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2),

  birdSVG: ({ body = '#38bdf8', belly = '#bae6fd', beak = '#fbbf24', mood = 'happy' } = {}) => {
    const eyeY = mood === 'tired' ? -10 : -12;
    const lid = mood === 'tired'
      ? `<rect x="-16" y="-17" width="12" height="6" rx="2" fill="${body}"/><rect x="4" y="-17" width="12" height="6" rx="2" fill="${body}"/>`
      : '';
    return `
      <ellipse cx="0" cy="18" rx="34" ry="42" fill="${body}"/>
      <ellipse cx="0" cy="24" rx="22" ry="28" fill="${belly}"/>
      <circle cx="0" cy="-14" r="28" fill="${body}"/>
      <circle cx="-10" cy="${eyeY}" r="4.5" fill="#0f172a"/>
      <circle cx="10" cy="${eyeY}" r="4.5" fill="#0f172a"/>
      <circle cx="-11.5" cy="${eyeY - 1.5}" r="1.5" fill="#ffffff"/>
      <circle cx="8.5" cy="${eyeY - 1.5}" r="1.5" fill="#ffffff"/>
      ${lid}
      <polygon points="-6,-4 6,-4 0,6" fill="${beak}"/>
    `;
  },

  badgeSVG: (text, { width = 220, bg = '#0f172a', stroke = '#fbbf24', fg = '#fef08a', size = 14 } = {}) => `
    <rect x="${-width / 2}" y="-22" width="${width}" height="44" rx="22" fill="${bg}" fill-opacity="0.88" stroke="${stroke}" stroke-width="2.5"/>
    <text x="0" y="5" text-anchor="middle" font-size="${size}" font-weight="900" fill="${fg}" letter-spacing="1">${text}</text>
  `
};
