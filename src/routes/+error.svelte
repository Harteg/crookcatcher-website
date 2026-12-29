<script lang="ts">
  import { page } from '$app/stores';
  import Header from '$lib/components/Header.svelte';
  import Footer from '$lib/components/Footer.svelte';
  import Crook from '$lib/components/lockdemo/Crook.svelte';
  import { localizePath } from '$lib/i18n';

  $: t = $page.data.ui.error;
  $: missing = $page.status === 404;
</script>

<svelte:head>
  <title>{missing ? t.notFoundTitle : t.otherTitle}</title>
  <meta name="robots" content="noindex" />
</svelte:head>

<header class="app-header">
  <Header />
</header>

<main>
  {#if missing}<div class="photo" aria-hidden="true"><Crook pose={1} /></div>{/if}
  <h1>{missing ? t.notFoundTitle : t.otherTitle}</h1>
  <p>{missing ? t.notFoundText : t.otherText}</p>
  <a href={localizePath('/', $page.data.locale)}>{t.home}</a>
</main>

<Footer />

<style>
  main {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 80vh;
    padding: 72px 20px 56px;
    text-align: center;
  }

  .photo {
    width: 180px;
    aspect-ratio: 4 / 5;
    margin-bottom: 32px;
    overflow: hidden;
    border: 8px solid #fff;
    border-bottom-width: 32px;
    border-radius: 6px;
    transform: rotate(-4deg);
  }

  h1 {
    margin: 0 0 12px;
    font-size: clamp(2rem, 6vw, 3.25rem);
    line-height: 1.1;
    text-wrap: balance;
  }

  p {
    margin: 0 0 28px;
    font-size: 1.125rem;
    color: var(--color-secondary);
  }

  a {
    padding: 14px 26px;
    border-radius: 999px;
    background: var(--color-primary);
    color: var(--color-on-primary);
    font-weight: 700;
    text-decoration: none;
  }
</style>
