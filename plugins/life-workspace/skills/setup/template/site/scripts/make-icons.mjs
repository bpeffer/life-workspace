// Builds the site's icons from icons/icon.svg into public/: the tab icon (SVG and 32px PNG), the iOS home-screen
// icon, the web app manifest's icons, and the manifest itself (name and description from site.config.mjs).
// Run after changing icons/icon.svg or the site's title: node scripts/make-icons.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import sharp from 'sharp';
import config from '../site.config.mjs';

const src = readFileSync(new URL('../icons/icon.svg', import.meta.url), 'utf8');
const out = (name) => new URL(`../public/${name}`, import.meta.url).pathname;

// Tab icon: the same art on a rounded square, so it reads on light and dark tab bars.
const rounded = src.replace('<rect width="512" height="512"', '<rect width="512" height="512" rx="112"');
writeFileSync(out('favicon.svg'), rounded);
await sharp(Buffer.from(rounded)).resize(32, 32).png().toFile(out('favicon-32.png'));

// Home-screen and manifest icons: square and opaque (iOS and Android round the corners themselves).
await sharp(Buffer.from(src)).resize(180, 180).png().toFile(out('apple-touch-icon.png'));
await sharp(Buffer.from(src)).resize(192, 192).png().toFile(out('icon-192.png'));
await sharp(Buffer.from(src)).resize(512, 512).png().toFile(out('icon-512.png'));
// Maskable: the notebook shrunk into Android's safe zone (the middle 80%).
const maskable = src.replace(/<rect x="132"[\s\S]*<\/g>/, (art) => `<g transform="translate(51.2 51.2) scale(0.8)">${art}</g>`);
await sharp(Buffer.from(maskable)).resize(512, 512).png().toFile(out('icon-maskable-512.png'));

const manifest = {
	name: config.title,
	short_name: config.title,
	description: config.description,
	start_url: '/',
	scope: '/',
	display: 'standalone',
	background_color: '#1c1d22',
	theme_color: '#1c1d22',
	icons: [
		{ src: '/icon-192.png', sizes: '192x192', type: 'image/png' },
		{ src: '/icon-512.png', sizes: '512x512', type: 'image/png' },
		{ src: '/icon-maskable-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
	],
};
writeFileSync(out('manifest.webmanifest'), JSON.stringify(manifest, null, '\t') + '\n');
console.log('icons and manifest written to public/');
