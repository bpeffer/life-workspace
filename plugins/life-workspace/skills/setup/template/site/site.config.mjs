// This site's own settings. Everything else in this folder is shared code from the life-workspace plugin's site
// template, so personal settings belong here and nowhere else. After changing the title, run
// `node scripts/make-icons.mjs` to update the home-screen app's name.
export default {
	title: 'Notebook',
	description: 'My notebook: reference pages kept by me and my agents.',
	// The deployed address (used for the sitemap and canonical links). Any URL works until the site is published.
	url: 'https://notebook.example.com',
	// The wiki folder, relative to this site folder.
	wikiDir: '../wiki',
	// "Today" for timelines and date badges. An IANA zone name: https://en.wikipedia.org/wiki/List_of_tz_database_time_zones
	timeZone: 'America/New_York',
	// Chart scopes: a chart whose caption starts with one of these words takes that scope's color (in order: the
	// --hl-s1, --hl-s2 and --hl-s3 colors in src/styles/wiki.css). A donut row's `color` can name one too.
	// For a household, use the household and each person: ['household', 'alex', 'sam'].
	chartScopes: ['household'],
	// Links at the top of the sidebar, before Pinned and the sections.
	sidebarTop: [
		{ label: 'Home', link: '/' },
		{ label: 'Tasks', link: '/tasks/' },
	],
	// Top-level sections, in sidebar order: [label, folder, options]. Each is a folder in the wiki with an index.md;
	// a missing folder is skipped. Options: `extra` shows other top-level folders inside a section, `order` lists
	// names to put first.
	sections: [
		['Projects', 'projects'],
		['Reference & How-tos', 'reference'],
		['Archive', 'archive'],
	],
};
