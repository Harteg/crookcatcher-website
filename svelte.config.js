import adapter from '@sveltejs/adapter-cloudflare';
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';
import { mdsvex } from 'mdsvex';
import remarkGfm from 'remark-gfm';
import rehypeSlug from 'rehype-slug';
import rehypeAutolinkHeadings from 'rehype-autolink-headings';

// Wraps every guide table in <div class="table-scroll">, so wide tables scroll sideways on phones.
function rehypeTableScroll() {
	const wrap = (node) => {
		node.children = node.children?.map((child) => {
			wrap(child);
			if (child.type !== 'element' || child.tagName !== 'table') return child;
			return { type: 'element', tagName: 'div', properties: { className: ['table-scroll'] }, children: [child] };
		});
	};
	return wrap;
}

// Turns settings paths written as `Settings > Apps > CrookCatcher` (`←` in Arabic) into
// <span class="settings-path"> with one <bdi> per step. A path on its own line under a bold label
// ("**Go to:**") also gets class="path-block" on its paragraph, which is styled as a card.
function rehypeSettingsPath() {
	const separator = /\s+(?:>|&gt;|←)\s+/;
	const element = (tagName, className, children) => ({
		type: 'element',
		tagName,
		properties: className ? { className: [className] } : {},
		children
	});
	const text = (value) => ({ type: 'text', value });
	const isPath = (node) => node.properties?.className?.[0] === 'settings-path';
	const isBlank = (node) => node.type === 'text' && !node.value.trim();

	const convert = (node) => {
		node.children = node.children?.map((child) => {
			convert(child);
			const only = child.children?.length === 1 && child.children[0];
			if (!['code', 'em', 'strong'].includes(child.tagName) || !only?.value || !separator.test(only.value)) return child;
			const steps = only.value.split(separator);
			// The mirrored character "›" points the right way in both text directions.
			return element('span', 'settings-path', steps.flatMap((step, i) => {
				const bdi = element('bdi', null, [text(step)]);
				return i === 0 ? [bdi] : [text('\u00a0'), element('span', 'settings-path-sep', [text('›')]), text(' '), bdi];
			}));
		});
		if (node.tagName !== 'p') return;
		const [label, gap, path] = node.children;
		if (label?.tagName === 'strong' && gap && isBlank(gap) && gap.value.includes('\n') && path && isPath(path)) {
			node.properties = { ...node.properties, className: ['path-block'] };
		}
	};
	return convert;
}

/** @type {import('@sveltejs/kit').Config} */
const config = {
	extensions: ['.svelte', '.md', '.svx'],

	preprocess: [
		vitePreprocess(),
		mdsvex({
			extensions: ['.md', '.svx'],
			remarkPlugins: [remarkGfm],
			rehypePlugins: [rehypeSlug, rehypeAutolinkHeadings, rehypeTableScroll, rehypeSettingsPath],
			layout: {
				_: 'src/routes/[[lang=locale]]/blog/_post.svelte'
			}
		})
	],

	kit: {
		adapter: adapter({
			// Cloudflare caps _routes.json at 100 rules; listing every static file individually
			// overflows it, so exclude the asset folders with wildcards instead.
			routes: {
				include: ['/*'],
				exclude: [
					'<build>',
					'<prerendered>',
					'/images/*',
					'/favicons/*',
					'/fonts/*',
					'/email_res/*',
					'/scripts/*',
					'/robots.txt',
					'/app-ads.txt',
					// Cloudflare ignores static/_redirects for requests that reach the worker, so
					// every redirect source listed there must also be excluded here.
					'/blog/introducing-crookcatcher',
					'/fr/blog/introducing-crookcatcher'
				]
			}
		}),

		alias: {
			$content: 'content'
		},

		paths: {
			base: '',
			assets: ''
		},

		prerender: {
			entries: ['*'],
			handleMissingId: 'warn',
			handleHttpError: 'warn'
		}
	}
};

export default config;
