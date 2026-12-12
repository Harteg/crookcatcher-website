import en from '$content/keep-running.en.json';
import pt from '$content/keep-running.pt.json';
import fr from '$content/keep-running.fr.json';
import es from '$content/keep-running.es.json';
import de from '$content/keep-running.de.json';
import ar from '$content/keep-running.ar.json';
import id from '$content/keep-running.id.json';
import it from '$content/keep-running.it.json';
import ja from '$content/keep-running.ja.json';
// Steps and their translations come from the app (npm run update-keep-running).
import steps from '$content/keep-running-steps.json';
import { localeEntries } from '$lib/i18n';

export const prerender = true;

const CONTENT = { en, pt, fr, es, de, ar, id, it, ja };

export const entries = localeEntries;

export async function load({ parent }) {
	const { locale } = await parent();
	return { page: CONTENT[locale], guides: steps.guides, app: steps.locales[locale] };
}
