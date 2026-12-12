<script lang="ts">
import Header from '$lib/components/Header.svelte';
import Footer from '$lib/components/Footer.svelte';
import PageHero from '$lib/components/PageHero.svelte';
import Hreflang from '$lib/components/Hreflang.svelte';
import { localizePath } from '$lib/i18n';

export let data;

type Step = { title: string; text?: string };
type Guide = { id: string; brands: string[]; slug: string; steps: string[] };

const DKMA = 'https://dontkillmyapp.com';
const LICENSE_URL = 'https://creativecommons.org/licenses/by/4.0/';

$: page = data.page;
$: app = data.app;
$: steps = app.steps as Record<string, Step>;
$: webSteps = page.webSteps as Record<string, string | undefined>;
$: helpPath = localizePath('/help', data.locale);

/** Battery and autostart steps use the website's own text: the app's text assumes it opens the screen. */
$: stepText = (id: string) => webSteps[id] ?? steps[id].text;
$: brandsLabel = (guide: Guide) => guide.brands.join(' / ');
$: fill = (s: string, value: string) => s.replace('%1$s', value);
$: inAppText = page.inApp.text.replace('{help}', app.appHelp).replace('{item}', app.appHelpItem);
$: [creditBefore, creditAfter] = app.credit.split('%1$s');
</script>

<svelte:head>
    <title>{page.meta.title}</title>
    <meta name="description" content={page.meta.description}>
    <link rel="canonical" href={page.meta.canonical} />

    <meta property="og:title" content={page.meta.title} />
    <meta property="og:description" content={page.meta.description} />
    <meta property="og:url" content={page.meta.canonical} />
    <meta property="og:image" content={page.meta.ogImage} />
    <meta name="twitter:image" content={page.meta.ogImage} />
    <meta property="og:type" content="website" />
    <meta property="og:site_name" content="CrookCatcher" />
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content={page.meta.title} />
    <meta name="twitter:description" content={page.meta.description} />
</svelte:head>

<Hreflang />

<header class="app-header">
    <Header/>
</header>

<main>
    <div class="container doc-page">
        <PageHero eyebrow={page.hero.eyebrow} title={page.hero.title} lead={page.hero.lead} />

        <section class="doc-card in-app" aria-labelledby="in-app-title">
            <span class="doc-icon" aria-hidden="true"><span class="material-icons">phone_android</span></span>
            <div class="doc-body">
                <h2 id="in-app-title">{page.inApp.title}</h2>
                <p>{inAppText}</p>
                <p class="note">{page.inApp.version}</p>
            </div>
        </section>

        <nav class="brand-nav" aria-labelledby="brand-nav-title">
            <h2 id="brand-nav-title">{page.nav}</h2>
            <ul>
                {#each data.guides as guide (guide.id)}
                    <li><a href="#{guide.id}">{brandsLabel(guide)}</a></li>
                {/each}
                <li><a href="#other">{page.other.title}</a></li>
            </ul>
        </nav>

        <p class="app-info">{page.appInfo}</p>

        {#each data.guides as guide (guide.id)}
            <section class="doc-card guide" id={guide.id} aria-labelledby="{guide.id}-title">
                <!-- Short anchors for every brand in the group, e.g. #redmi or #honor -->
                {#each guide.brands.slice(1) as brand}
                    <span class="anchor" id={brand.toLowerCase()}></span>
                {/each}
                <h2 id="{guide.id}-title">{fill(app.heading, brandsLabel(guide))}</h2>
                <ol class="steps">
                    {#each guide.steps as stepId}
                        <li>
                            <strong>{steps[stepId].title}</strong>
                            <p>{stepText(stepId)}</p>
                        </li>
                    {/each}
                </ol>
                <a class="more" href="{DKMA}/{guide.slug}" rel="noopener">{fill(app.moreDetails, guide.brands[0])}</a>
            </section>
        {/each}

        <section class="doc-card guide" id="other" aria-labelledby="other-title">
            <span class="anchor" id="pixel"></span>
            <h2 id="other-title">{page.other.title}</h2>
            <ol class="steps">
                <li>
                    <strong>{app.steps.battery.title}</strong>
                    <p>{stepText('battery')}</p>
                </li>
            </ol>
            <p class="other-text">{page.other.text} <a href={DKMA} rel="noopener">{page.other.linkText}</a></p>
        </section>

        <p class="still">{page.still.text} <a href={helpPath}>{page.still.linkText}</a></p>

        <p class="credit">{creditBefore}<a href={LICENSE_URL} rel="license noopener">CC&nbsp;BY&nbsp;4.0</a>{creditAfter}</p>
    </div>
</main>

<Footer/>

<style>
    .doc-card {
        padding: 24px 20px;
        margin-bottom: 16px;
    }

    .in-app {
        display: flex;
        flex-direction: column;
        gap: 12px;
    }

    .in-app p + p {
        margin-top: 10px;
    }

    .note {
        font-size: 0.9375rem;
    }

    .brand-nav {
        margin: 32px 0 16px;
    }

    .brand-nav h2 {
        margin: 0 0 12px;
        font-size: 1.2rem;
        color: var(--color-body);
    }

    .brand-nav ul {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin: 0;
        padding: 0;
        list-style: none;
    }

    .brand-nav a {
        display: inline-block;
        padding: 8px 14px;
        border: 1px solid var(--color-card-border);
        border-radius: 999px;
        background: var(--color-card);
        color: var(--color-body);
        font-size: 0.9375rem;
        text-decoration: none;
    }

    .brand-nav a:hover {
        border-color: var(--color-primary);
    }

    .app-info {
        margin: 0 0 24px;
        line-height: 1.65;
        color: var(--color-secondary);
    }

    .guide,
    .anchor {
        scroll-margin-top: 88px;
    }

    .guide h2 {
        margin: 0 0 16px;
        font-size: 1.25rem;
        line-height: 1.3;
        color: var(--color-body);
    }

    .steps {
        list-style: decimal;
        margin: 0 0 16px;
        padding-inline-start: 1.4em;
    }

    .steps li {
        margin-bottom: 14px;
        color: var(--color-body);
    }

    .steps li::marker {
        color: var(--color-primary);
        font-weight: 700;
    }

    .steps strong {
        display: block;
        color: var(--color-body);
    }

    .steps p,
    .other-text {
        margin: 4px 0 0;
        line-height: 1.6;
        color: var(--color-secondary);
    }

    .more {
        font-size: 0.9375rem;
    }

    .still {
        margin: 32px 0 8px;
        color: var(--color-body);
    }

    .credit {
        margin: 0;
        font-size: 0.875rem;
        color: var(--color-secondary);
    }

    @media (min-width: 768px) {
        .doc-card {
            padding: 28px 32px;
        }

        .in-app {
            flex-direction: row;
            gap: 20px;
        }
    }
</style>
