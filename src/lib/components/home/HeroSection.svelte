<script lang="ts">
  import { page } from '$app/stores';
  import PlayStoreButton from '../PlayStoreButton.svelte';
  import PlayQr from './PlayQr.svelte';
  import LockDemo from '../lockdemo/LockDemo.svelte';

  export let content: {
    headline: string;
    /** The part of the headline shown in green, as on the Play Store screenshots. */
    headlineAccent: string;
    subline: string;
    playNote: string;
    ratingValue: string;
    rating: string;
    downloads: string;
    qrLabel: string;
    privacy: string;
    demo: (typeof import('$content/home.en.json'))['hero']['demo'];
  };
  /** Play Store QR code (inline SVG, built at prerender) for desktop visitors. */
  export let qr: string;

  $: [before, after] = content.headline.split(content.headlineAccent);
</script>

<section class="hero theme-dark" id="section_CC">
  <div class="container hero-grid">
    <div class="hero-copy">
      <h1 class="hero-title">{before}<span class="accent">{content.headlineAccent}</span>{after}</h1>
      <p class="hero-subline">{content.subline}</p>

      <div class="hero-cta">
        <div class="hero-badge">
          <PlayStoreButton position="hero" />
          <p class="play-note">{content.playNote}</p>
        </div>
        <PlayQr svg={qr} label={content.qrLabel} />
      </div>

      <p class="hero-proof">
        <span class="proof-star" aria-hidden="true">★</span>
        <strong>{content.ratingValue}</strong>
        <span class="sr-only">{$page.data.ui.stars}</span>
        {content.rating}
        <span class="proof-sep" aria-hidden="true"></span>
        {content.downloads}
      </p>
      <p class="hero-privacy"><span class="material-icons" aria-hidden="true">lock</span>{content.privacy}</p>
    </div>

    <LockDemo t={content.demo} />
  </div>
</section>

<style>
  .hero {
    margin-top: -64px;
    padding: 112px 0 72px;
    overflow: hidden;
    background: #0e1310;
  }

  .hero-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 48px;
    align-items: center;
  }

  .hero-title {
    margin: 0 0 20px;
    max-width: 10em;
    font-size: clamp(2.6rem, 5.4vw, 4.75rem);
    line-height: 1.02;
    letter-spacing: -0.035em;
    color: #fff;
    text-wrap: balance;
  }

  .hero-subline {
    margin: 0 0 32px;
    max-width: 28em;
    font-size: 1.15rem;
    line-height: 1.55;
    color: rgba(255, 255, 255, 0.78);
    text-wrap: pretty;
  }

  .hero-cta {
    display: flex;
    align-items: flex-start;
    gap: 28px;
  }

  .hero-badge {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }

  .play-note {
    margin: 0;
    white-space: nowrap;
    font-size: 0.875rem;
    color: rgba(255, 255, 255, 0.65);
  }

  .hero-proof {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    margin: 36px 0 0;
    font-size: 0.9375rem;
    color: rgba(255, 255, 255, 0.7);
  }

  .hero-proof strong {
    font-family: inherit;
    color: #fff;
  }

  .proof-star {
    color: #e8c04a;
  }

  .proof-sep {
    width: 1px;
    height: 14px;
    margin: 0 10px;
    background: rgba(255, 255, 255, 0.25);
  }

  .sr-only {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip: rect(0 0 0 0);
    white-space: nowrap;
  }

  .accent {
    color: #5ee08f;
  }

  .hero-privacy {
    display: flex;
    align-items: center;
    gap: 6px;
    margin: 10px 0 0;
    font-size: 0.9375rem;
    color: rgba(255, 255, 255, 0.7);
  }

  .hero-privacy .material-icons {
    font-size: 18px;
    color: #5ee08f;
  }

  /* Phones: headline and Play button, then the demo, then the proof */
  @media (max-width: 899px) {
    .hero {
      padding: 88px 0 56px;
    }

    .hero-grid {
      gap: 0;
    }

    .hero-copy {
      display: contents;
    }

    .hero-title {
      margin-bottom: 14px;
      max-width: none;
      font-size: clamp(2rem, 9.6vw, 2.75rem);
    }

    .hero-subline {
      margin-bottom: 18px;
      font-size: 1.0625rem;
      line-height: 1.5;
    }

    .hero-cta {
      margin-bottom: 20px;
    }

    .hero-proof,
    .hero-privacy {
      order: 1;
      justify-content: center;
      text-align: center;
    }

    .hero-proof {
      margin-top: 28px;
    }
  }

  /* Small laptops and tablets: the small phone next to the text */
  @media (min-width: 900px) {
    .hero {
      padding: 128px 0 88px;
    }

    .hero-grid {
      grid-template-columns: minmax(0, 1fr) auto;
      gap: 56px;
    }

    /* The QR code goes under the badge: next to it, longer languages don't fit beside the phone */
    .hero-cta {
      flex-direction: column;
      gap: 20px;
    }

    .hero-cta :global(.play-qr) {
      padding: 0;
      border: 0;
    }

    .hero-cta :global(.qr-label) {
      max-width: 15em;
    }

    .hero-proof {
      margin-top: 24px;
    }
  }

  /* Wide: text, phone and settings */
  @media (min-width: 1200px) {
    .hero {
      display: grid;
      align-items: center;
      min-height: min(100vh, 900px);
      padding: 88px 0 40px;
    }

    /* As wide as the header and the sections below, so their edges line up */
    .hero .hero-grid {
      width: 100%;
      gap: 40px;
    }

    .hero-title {
      font-size: 3.25rem;
    }

    /* The other languages need more words */
    :global(html:not([lang='en'])) .hero-title {
      font-size: 2.75rem;
    }

  }
</style>
