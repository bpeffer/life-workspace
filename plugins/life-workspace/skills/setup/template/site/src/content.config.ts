import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { docsSchema } from '@astrojs/starlight/schema';
import { z } from 'astro/zod';
import config from '../site.config.mjs';

// Pages come from the wiki folder (site.config.mjs `wikiDir`). Files or folders starting with "_" (like _style.md) are not published.
export const collections = {
	docs: defineCollection({
		loader: glob({ pattern: ['**/*.{md,mdx}', '!**/_*', '!**/_*/**'], base: config.wikiDir }),
		schema: docsSchema({
			extend: z.object({
				status: z.enum(['current', 'draft', 'archived']).default('current'),
				tags: z.array(z.string()).default([]), pinned: z.boolean().default(false), date: z.union([z.string(), z.number(), z.date()]).optional(), endDate: z.union([z.string(), z.number(), z.date()]).optional(),
				source: z.string().optional(),
				// The page's shape (see wiki/_style.md): case, reference, rules, log, list or how-to. Free text for now.
				type: z.string().optional(),
				// Pages a script writes (a generated section): true shows the default note under the title, a string replaces it.
				generated: z.union([z.boolean(), z.string()]).optional(),
			}),
		}),
	}),
};
