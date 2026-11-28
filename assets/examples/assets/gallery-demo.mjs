// Original procedural artwork for image-gallery.html; no external or personal assets.
// Rebuild from the skill root: node assets/examples/assets/gallery-demo.mjs
import fs from 'node:fs';
import { PNG } from 'pngjs';

const colors = { paper: [229, 218, 198], blue: [52, 68, 92], clay: [179, 100, 77], light: [245, 239, 226] };
const entries = [
  ['portrait', 300, 400, (x, y) => {
    if (Math.hypot(x - .52, (y - .37) * 4 / 3) < .25) return colors.clay;
    if (x > .21 && x < .235 && y > .19 && y < .85) return colors.blue;
    if (y > .72 && y < .74 && x > .16 && x < .84) return colors.blue;
    return colors.paper;
  }],
  ['landscape', 800, 600, (x, y) => {
    if (Math.hypot((x - .73) * 4 / 3, y - .3) < .13) return colors.clay;
    if (y > .8 - .35 * Math.sin(x * Math.PI)) return colors.blue;
    if (y > .77 - .22 * Math.sin((x + .3) * Math.PI)) return colors.paper;
    return colors.light;
  }],
  ['square', 600, 600, (x, y) => {
    if (x > .38 && x < .78 && y > .38 && y < .81) return colors.clay;
    if (x > .18 && x < .62 && y > .2 && y < .65) return colors.blue;
    return colors.paper;
  }],
];
for (const [name, width, height, sample] of entries) {
  const png = new PNG({ width, height });
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    png.data.set([...sample(x / width, y / height), 255], (y * width + x) * 4);
  }
  fs.writeFileSync(new URL(`gallery-${name}.png`, import.meta.url), PNG.sync.write(png));
}
