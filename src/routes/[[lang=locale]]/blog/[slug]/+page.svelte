<script lang="ts">
  import type { PageData } from './$types';
  import ShareButtons from '$lib/components/ShareButtons.svelte';
  import Hreflang from '$lib/components/Hreflang.svelte';
  import { responsiveImage } from '$lib/responsive-image';
  import { LOCALE_META, SITE_URL, absoluteUrl } from '$lib/i18n';
  import { playTracking, trackPlayClick } from '$lib/play-store';
  import { onMount } from 'svelte';

  import { page } from '$app/stores';

  export let data: PageData;

  import Header from '$lib/components/Header.svelte';
  import Footer from '$lib/components/Footer.svelte';

  const toIso = (dateString: string) => new Date(dateString).toISOString();

  let content: HTMLDivElement;

  // Play Store links written in a guide's text have no tracking attributes (badges and cards
  // do), so report clicks on them here as position "guide_text".
  onMount(() => {
    const onClick = (event: MouseEvent) => {
      const link = (event.target as HTMLElement).closest('a');
      if (!link?.href.includes('play.google.com/store/apps') || link.hasAttribute('data-play-position')) return;
      const { campaign } = playTracking($page, 'guide_text');
      trackPlayClick('guide_text', campaign);
    };
    content.addEventListener('click', onClick);
    return () => content.removeEventListener('click', onClick);
  });

  $: t = data.ui.blog;
  $: slug = $page.params.slug;
  $: canonical = absoluteUrl(`/blog/${slug}`, data.locale);

  $: ogImage = !data.post.image
    ? `${SITE_URL}/images/og-share.png`
    : data.post.image.startsWith('http')
      ? data.post.image
      : `${SITE_URL}${data.post.image}`;

  $: articleJsonLd = {
    '@context': 'https://schema.org',
    '@type': 'BlogPosting',
    headline: data.post.title || 'CrookCatcher Blog Article',
    description: data.post.description || 'Learn more about CrookCatcher.',
    image: ogImage,
    inLanguage: LOCALE_META[data.locale].htmlLang,
    datePublished: toIso(data.post.datePublished || '2024-01-01T00:00:00Z'),
    dateModified: toIso(data.post.dateUpdated || '2024-01-01T00:00:00Z'),
    author: { '@type': 'Person', name: 'Jakob Harteg' },
    publisher: {
      '@type': 'Organization',
      name: 'CrookCatcher',
      logo: { '@type': 'ImageObject', url: `${SITE_URL}/images/ic_launcher_512.png` }
    },
    mainEntityOfPage: { '@type': 'WebPage', '@id': canonical },
    url: canonical
  };

  $: breadcrumbJsonLd = {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: data.ui.breadcrumbHome, item: absoluteUrl('/', data.locale) },
      { '@type': 'ListItem', position: 2, name: t.breadcrumb, item: absoluteUrl('/blog', data.locale) },
      { '@type': 'ListItem', position: 3, name: data.post.title, item: canonical }
    ]
  };
</script>

<svelte:head>
  <title>{data.post.title}</title>
  <meta name="description" content={data.post.description}>
  <link rel="canonical" href={canonical} />

  <!-- Social Tags -->
  <meta property="og:title" content={data.post.title}>
  <meta property="og:description" content={data.post.description}>
  <meta property="og:image" content={ogImage}>
  <meta property="og:type" content="article">
  <meta property="og:url" content={canonical} />
  <meta property="og:site_name" content="CrookCatcher" />

  <!-- Twitter -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content={data.post.title}>
  <meta name="twitter:description" content={data.post.description}>
  <meta name="twitter:image" content={ogImage}>

  {@html `<script type="application/ld+json">${JSON.stringify(articleJsonLd)}</script>`}
  {@html `<script type="application/ld+json">${JSON.stringify(breadcrumbJsonLd)}</script>`}
</svelte:head>

<Hreflang />

<header class="app-header">
  <Header />
</header>

<main>

  <article class="blog-post">

    <header class="post-header">
      {#if data.post.image}
        <img
          {...responsiveImage(data.post.image)}
          sizes="(min-width: 1200px) 1120px, 100vw"
          alt={data.post.imageAlt}
          class="post-image"
          fetchpriority="high"
        />
      {/if}
      <div class="post-meta">
        <h1>{data.post.title}</h1>
        <p class="subtitle">{data.post.subtitle}</p>
      </div>
    </header>

    <div class="post-content" bind:this={content}>
      <svelte:component this={data.post.content} />
    </div>
    <div class="post-footer">
      <ShareButtons 
        title={data.post.title}
        description={data.post.description}
      />
    </div>
  </article>

</main>

<Footer />

<style>
  .blog-post {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 16px;
    margin-top: 16px;
  }

  @media (min-width: 1200px) {
    .blog-post {
      margin-top: 128px;
      background: var(--color-cc-dark-bg);
      padding: 40px;
      border-radius: 40px;
      margin-bottom: 40px;
      border: 1px solid var(--color-card-border);
    }
  }
  .post-image {
    width: 100%;
    aspect-ratio: 16 / 9;
    object-fit: cover;
    border-radius: 12px;
    margin-bottom: 96px;
  }


  @media (max-width: 900px) {
    .blog-post {
      margin-top: 16px;
    }

    .post-image {
      margin-bottom: 16px;
    }
  }

  .post-header {
    margin-bottom: 48px;
  }


  .post-meta{
    margin-top: 32px;
    max-width: 720px;
    margin: 0 auto;
  }

  /* Post title */
  .post-meta h1 {
    font-size: 1.8rem;
    margin-top: 32px;
    margin-bottom: 16px;
    line-height: 2.5rem;
    color: var(--color-body);
    text-align: center;
  }

  .subtitle {
    text-align: center;
    color: var(--color-body-soft);
    font-size: 1.2rem;
    line-height: 1.6;
    margin-bottom: 32px;
  }

  /* ~75 characters per line, a comfortable length for long reading */
  .post-content{
    max-width: 620px;
    margin: 0 auto;
    margin-bottom: 128px;
    font-size: 1.05rem;
  }

  .post-content :global(p) {
    margin: 0 0 24px;
  }

  .post-content :global(pre) {
    background: var(--color-cc-dark-bg);
    padding: 16px;
    border-radius: 8px;
    overflow-x: auto;
    margin: 24px 0;
  }

  /* Setting names and settings paths. Paths are built from `A > B > C` in svelte.config.js. */
  .post-content :global(code),
  .post-content :global(.settings-path) {
    font-family: inherit;
    font-weight: 600;
    color: var(--color-body);
  }

  .post-content :global(.settings-path-sep) {
    color: var(--color-primary);
  }

  /* A path on its own line, under a label such as "Go to:" */
  .post-content :global(.path-block) {
    padding: 14px 18px 16px;
    border: 1px solid var(--color-card-border);
    border-radius: 12px;
    background: var(--color-surface-tint);
  }

  .post-content :global(.path-block > strong:first-child) {
    display: block;
    margin-bottom: 4px;
    font-family: inherit;
    font-size: 0.875rem;
    font-weight: 400;
    color: var(--color-secondary);
  }

  /* Break between steps, not inside a step's name */
  .post-content :global(.path-block bdi) {
    display: inline-block;
  }

  .post-content :global(a) {
    color: var(--color-primary);
    text-decoration: none;
    display: inline-block;
    transition: all 0.2s ease;
  }

  .post-content :global(a):hover {
    opacity: 1.0;
    text-decoration-thickness: 2px;
    text-underline-offset: 2px;
  }

  .post-content :global(a:hover) {
    text-decoration: underline;
  }

  .post-content :global(h1),
  .post-content :global(h2),
  .post-content :global(h3),
  .post-content :global(h4),
  .post-content :global(h5) {
    color: var(--color-body);
    margin-bottom: 8px;
    margin-top: 3.5rem;
  }

  .post-content :global(h1) {
    font-size: 30px;
  }

  .post-content :global(h2) {
    font-size: 24px;
  }

  .post-content :global(h3) {
    font-size: 22px;
  }
  .post-content :global(ul) {
    margin: 0 0 24px;
    padding-inline-start: 24px;
    list-style: disc;
    color: var(--color-body);
  }

  .post-content :global(li) {
    margin-bottom: 8px;
    line-height: 1.6;
    color: var(--color-body-soft);
  }

  .post-content :global(li:last-child) {
    margin-bottom: 0;
  }

  .post-content :global(ol) {
    margin: 0 0 24px;
    padding-inline-start: 24px;
    list-style: decimal;
    color: var(--color-body);
  }

  .post-content :global(ol li) {
    margin-bottom: 8px;
    line-height: 1.6;
    color: var(--color-body-soft);
    padding-inline-start: 12px;
  }

  .post-content :global(ol li:last-child) {
    margin-bottom: 0;
  }

  /* Added around every table in svelte.config.js. Wide tables scroll sideways; the shadow at an
     edge shows there is more, and the card-colored layers cover it once that edge is reached. */
  .post-content :global(.table-scroll) {
    margin: 24px 0 32px;
    border: 1px solid var(--color-card-border);
    border-radius: 12px;
    overflow-x: auto;
    background:
      linear-gradient(to right, var(--color-card) 40%, transparent) 0 0 / 48px 100% no-repeat local,
      linear-gradient(to left, var(--color-card) 40%, transparent) 100% 0 / 48px 100% no-repeat local,
      linear-gradient(to right, rgba(0, 0, 0, 0.55), transparent) 0 0 / 20px 100% no-repeat scroll,
      linear-gradient(to left, rgba(0, 0, 0, 0.55), transparent) 100% 0 / 20px 100% no-repeat scroll,
      var(--color-card);
  }

  .post-content :global(table) {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    font-size: 0.95rem;
  }

  .post-content :global(th),
  .post-content :global(td) {
    padding: 12px 16px;
    text-align: start;
    border-bottom: 1px solid var(--color-card-border);
  }

  .post-content :global(th) {
    color: var(--color-secondary);
    font-weight: 600;
  }

  .post-content :global(td) {
    color: var(--color-body-soft);
  }

  .post-content :global(tr:last-child td) {
    border-bottom: none;
  }

  .post-content :global(.blog-figure) {
    margin: 32px 0;
    border-radius: 12px;
    overflow: hidden;
    background: var(--color-cc-dark-bg);
    border: 1px solid var(--color-divider);
  }

  .post-content :global(.blog-figure img) {
    width: 100%;
    height: auto;
    display: block;
  }

  .post-content :global(.blog-figure figcaption) {
    padding: 16px;
    text-align: center;
    color: var(--color-body-soft);
    font-size: 14px;
    border-top: 1px solid var(--color-divider);
  }

  
  .post-content :global(em), .post-content :global(i) {
    color: var(--color-on-primary-container);
    font-weight: 700;
    background: var(--color-primary-container);
    padding: 0 4px;
    border-radius: 4px;
    font-style: normal;
  }

  .post-content :global(.play-badge){
    height: 4rem;
  }

  .post-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    max-width: 620px;
    margin: 48px auto 0;
    padding-top: 24px;
    padding-bottom: 24px;
    border-top: 1px solid var(--color-divider);
  }

  @media (max-width: 600px) {
    .post-footer {
      flex-direction: column;
      gap: 16px;
      align-items: flex-start;
    }
  }
</style> 