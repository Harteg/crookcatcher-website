<script lang="ts">
  /** The app's timeline, drawn in the style of the Play Store screenshots. Labels are the app's own translations. */
  export let content: (typeof import('$content/home.en.json'))['timeline'];

  const ICONS = ['label', 'photo_library', 'cloud_upload']; // in the order of content.points
  const PHOTOS = ['/images/demo-intruder-1.webp', '/images/demo-intruder-2.webp'];

  $: log = content.log;
</script>

<section class="timeline-band" aria-labelledby="timeline-title">
  <div class="container layout">
    <header>
      <h2 id="timeline-title">{content.title}</h2>
      <p>{content.text}</p>
    </header>

    <div class="log" role="img" aria-label={content.alt}>
      <div class="event">
        <span class="tile alert material-icons">lock_open</span>
        <div class="what">
          <b>{log.breakIn}<i>{log.pro}</i></b>
          <small>{log.today}22:36 · <span>{log.place}</span></small>
        </div>
        <div class="photos">
          <img src={PHOTOS[0]} alt="" width="320" height="380" loading="lazy" />
          <span class="video">
            <img src={PHOTOS[1]} alt="" width="320" height="380" loading="lazy" />
            <span class="play"><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z" /></svg></span>
            <span class="length" dir="ltr">0:10</span>
          </span>
        </div>
      </div>
      {#each ['22:35', '22:34'] as time, i}
        <div class="event">
          <span class="tile material-icons">lock</span>
          <div class="what">
            <b>{log.failed}</b>
            <small>{log.today}{time} · <span>{log.place}</span></small>
          </div>
          <img class="thumb" src={PHOTOS[i]} alt="" width="320" height="380" loading="lazy" />
        </div>
      {/each}
    </div>

    <ul>
      {#each content.points as point, i}
        <li>
          <span class="material-icons" aria-hidden="true">{ICONS[i]}</span>
          <div>
            <h3>{point.title}</h3>
            <p>{point.text}</p>
          </div>
        </li>
      {/each}
    </ul>
  </div>
</section>

<style>
  .timeline-band {
    padding: 64px 0;
    background: #5ee08f;
    color: #0e1310;
  }

  .layout {
    display: grid;
    gap: 32px;
  }

  h2 {
    margin: 0;
    font-size: clamp(2.4rem, 5vw, 4rem);
    line-height: 1.04;
    letter-spacing: -0.03em;
    color: #0e1310;
    text-wrap: balance;
  }

  header p {
    max-width: 34em;
    margin: 16px 0 0;
    font-size: 1.1rem;
    line-height: 1.55;
    color: rgba(14, 19, 16, 0.8);
    text-wrap: pretty;
  }

  /* ---- The timeline card ---- */
  .log {
    box-sizing: border-box;
    width: 100%;
    max-width: 27rem;
    min-width: 0;
    padding: 20px 16px;
    border-radius: 24px;
    background: #0e1310;
    color: #fff;
    box-shadow: 0 24px 48px -20px rgba(14, 19, 16, 0.5);
  }

  .event {
    position: relative;
    display: grid;
    grid-template-columns: 40px minmax(0, 1fr) auto;
    align-items: center;
    gap: 14px 12px;
  }

  .event + .event {
    margin-top: 22px;
  }

  /* The line from one event to the next */
  .event:not(:last-child)::before {
    content: '';
    position: absolute;
    inset-block: 48px -18px;
    inset-inline-start: 19px;
    width: 2px;
    background: #2a342d;
  }

  .tile {
    align-self: start;
    display: grid;
    place-items: center;
    width: 40px;
    height: 40px;
    border-radius: 12px;
    background: #1f2923;
    color: #b9c1bb;
    font-size: 20px;
  }

  .tile.alert {
    background: #ffb4a9;
    color: #0e1310;
  }

  .what b {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 2px 8px;
    font-size: 1.0625rem;
    line-height: 1.3;
  }

  .what i {
    padding: 1px 6px;
    border-radius: 5px;
    background: #5ee08f;
    color: #0e1310;
    font-size: 0.6875rem;
    font-style: normal;
    letter-spacing: 0.04em;
    text-transform: uppercase;
  }

  .what small {
    display: block;
    font-size: 0.875rem;
    line-height: 1.4;
    color: #9aa39c;
  }

  .what span {
    white-space: nowrap;
  }

  .log img {
    display: block;
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .photos {
    grid-column: 2 / -1;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
  }

  .photos > * {
    aspect-ratio: 1 / 1.1;
    border-radius: 12px;
    overflow: hidden;
  }

  .video {
    position: relative;
  }

  .play {
    position: absolute;
    inset: 0;
    display: grid;
    place-items: center;
  }

  .play svg {
    box-sizing: border-box;
    width: 44px;
    height: 44px;
    padding: 10px;
    border-radius: 50%;
    background: #fff;
    fill: #0e1310;
  }

  .length {
    position: absolute;
    inset-block-end: 8px;
    inset-inline-end: 8px;
    padding: 1px 7px;
    border-radius: 6px;
    background: rgba(14, 19, 16, 0.8);
    font-size: 0.75rem;
  }

  .log .thumb {
    width: 48px;
    height: 48px;
    border-radius: 10px;
  }

  /* ---- The points ---- */
  ul {
    margin: 0;
    padding: 0;
    list-style: none;
  }

  li {
    display: flex;
    gap: 14px;
    margin: 0;
    padding: 16px 0;
    border-top: 1px solid rgba(14, 19, 16, 0.18);
  }

  li:last-child {
    padding-bottom: 0;
  }

  li .material-icons {
    font-size: 24px;
  }

  h3 {
    margin: 0;
    font-size: 1.1rem;
    line-height: 1.35;
    color: #0e1310;
  }

  li p {
    margin: 2px 0 0;
    font-size: 1rem;
    line-height: 1.5;
    color: rgba(14, 19, 16, 0.8);
  }

  @media (min-width: 900px) {
    .timeline-band {
      padding: 104px 0;
    }

    .layout {
      grid-template-columns: minmax(0, 27rem) minmax(0, 1fr);
      grid-template-rows: auto 1fr;
      gap: 36px clamp(48px, 7vw, 104px);
    }

    .log {
      grid-row: 1 / 3;
      grid-column: 1;
      align-self: center;
      padding: 28px 24px;
      border-radius: 28px;
    }

    header,
    ul {
      grid-column: 2;
    }

    header {
      align-self: end;
    }
  }
</style>
