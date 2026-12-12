// @ts-check
// Renders the wiki folder as a Starlight site. Pages are edited in the wiki, not here; this site's own settings
// (title, sections, time zone) are in site.config.mjs.
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import { unified } from '@astrojs/markdown-remark';
import remarkWikiEmbeds from './plugins/remark-wiki-embeds.mjs';
import { WIKI_ROOT } from './plugins/wiki-paths.mjs';
import { sectionSidebar, pinnedSidebar } from './plugins/wiki-sidebar.mjs';
import config from './site.config.mjs';

export default defineConfig({
	site: config.url,
	markdown: { processor: unified({ remarkPlugins: [remarkWikiEmbeds] }) },
	vite: { server: { fs: { allow: [WIKI_ROOT, '.'] } } },
	integrations: [
		starlight({
			title: config.title,
			description: config.description,
			lastUpdated: true,
			// Pages live outside src/, so tell Starlight to apply its callouts and heading links there too.
			markdown: { processedDirs: [WIKI_ROOT] },
			pagination: false,
			customCss: ['./src/styles/wiki.css'],
			components: { PageTitle: './src/components/PageTitle.astro' },
			// Icons come from icons/icon.svg (node scripts/make-icons.mjs). The manifest is fetched with credentials so
			// Cloudflare Access lets it through; the Apple tags make "Add to Home Screen" a standalone app.
			favicon: '/favicon.svg',
			head: [
				{ tag: 'script', attrs: { src: '/wiki.js', defer: true } },
				{ tag: 'link', attrs: { rel: 'icon', href: '/favicon-32.png', sizes: '32x32', type: 'image/png' } },
				{ tag: 'link', attrs: { rel: 'apple-touch-icon', href: '/apple-touch-icon.png' } },
				{ tag: 'link', attrs: { rel: 'manifest', href: '/manifest.webmanifest', crossorigin: 'use-credentials' } },
				{ tag: 'meta', attrs: { name: 'apple-mobile-web-app-title', content: config.title } },
				// public/wiki.js reads the time zone from here for timelines and date badges.
				{ tag: 'meta', attrs: { name: 'wiki-time-zone', content: config.timeZone } },
				{ tag: 'meta', attrs: { name: 'apple-mobile-web-app-capable', content: 'yes' } },
				{ tag: 'meta', attrs: { name: 'mobile-web-app-capable', content: 'yes' } },
				{ tag: 'meta', attrs: { name: 'apple-mobile-web-app-status-bar-style', content: 'default' } },
			],
			sidebar: [
				...config.sidebarTop,
				...pinnedSidebar(),
				...sectionSidebar(config.sections),
			],
		}),
	],
});
