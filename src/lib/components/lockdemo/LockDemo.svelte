<script lang="ts">
  import { onDestroy, onMount, tick } from 'svelte';
  import { fade, fly } from 'svelte/transition';
  import { page } from '$app/stores';
  import { LOCALE_META, type Locale } from '$lib/i18n';
  import { trackEvent } from '$lib/play-store';
  import Map from './Map.svelte';

  /**
   * What CrookCatcher does, played on a phone: wrong PIN, photo, email. The phone is only an animation.
   * The switches change what it plays: flipping one restarts it with that feature in it.
   */

  /** hero.demo in content/home.*.json. Feature names and messages are the app's own translations. */
  export let t: (typeof import('$content/home.en.json'))['hero']['demo'];

  // Icon and color, as on the Play Store screenshots
  const APPS = [
    ['photo_camera', '#5b6770'],
    ['image', '#d9822b'],
    ['credit_card', '#2f6f4f'],
    ['calendar_today', '#3b6fb6'],
    ['music_note', '#b5475b'],
    ['folder', '#c29a2b'],
    ['place', '#3c8c6e'],
    ['lock', '#59636b'],
    ['phone', '#2f8f5b'],
    ['chat_bubble', '#3b6fb6'],
    ['mail', '#b5475b'],
    ['person', '#59636b']
  ];
  const TAPS = [2, 10]; // the apps that get tapped
  const PHOTOS = ['/images/demo-intruder-1.webp', '/images/demo-intruder-2.webp'];

  type Step = 'lock' | 'wrong' | 'photo' | 'fake' | 'tap' | 'message' | 'mail';

  const DURATION: Record<Step, number> = {
    lock: 2300,
    wrong: 500, // what the switches do shows right after the wrong PIN; the photo is taken meanwhile
    photo: 2800,
    fake: 2800,
    tap: 3000,
    message: 4000,
    mail: 4500
  };

  const MORE_ICONS = ['videocam', 'lock_open', 'flip_camera_android', 'cloud_upload', 'volume_up', 'block']; // in the order of t.more

  let fakeHome = false;
  let showMessage = false;

  let step: Step = 'lock';
  let run = 0; // counts the plays, so the progress bar starts over with each
  let started = false;
  let still = false; // the visitor's device asks for no animations

  let pin = '';
  let pressed = ''; // the key that lights up
  let tapped = -1; // the app that is pressed on the fake home screen
  let clock = '';
  let date = '';
  let demoEl: HTMLElement;
  let phoneEl: HTMLElement;

  let taps = 0;
  $: reacting = step !== 'lock' && step !== 'wrong';
  // What the phone shows after the wrong PIN stays on screen until the animation starts over
  $: screen = reacting && fakeHome ? 'fake' : reacting && showMessage ? 'message' : 'lock';
  $: caption = {
    lock: t.lock,
    wrong: t.photo,
    photo: t.photo,
    fake: t.fakeHint,
    tap: t.tapHint,
    message: t.messageHint,
    mail: t.mail
  }[step];
  // No FREE once a Pro feature is on: its photos and emails are part of Pro
  $: badge = ['fake', 'tap', 'message'].includes(step) ? 'pro' : reacting && !(fakeHome || showMessage) ? 'free' : '';

  // --- The animation ---
  // Timers that can be paused: by the visitor, and while the phone is off screen
  type Timer = { fn: () => void; left: number; since: number; id?: ReturnType<typeof setTimeout> };
  let timers: Timer[] = [];
  let stopped = false; // the pause button
  let hidden = false; // off screen
  $: paused = stopped || hidden;

  function start(timer: Timer) {
    timer.since = Date.now();
    timer.id = setTimeout(() => {
      timers = timers.filter((other) => other !== timer);
      timer.fn();
    }, timer.left);
  }
  function later(fn: () => void, ms: number) {
    const timer: Timer = { fn, left: ms, since: 0 };
    timers.push(timer);
    if (!paused) start(timer);
  }
  function clear() {
    timers.forEach((timer) => clearTimeout(timer.id));
    timers = [];
  }
  function setPaused(now: boolean) {
    for (const timer of timers) {
      if (now) {
        clearTimeout(timer.id);
        timer.left = Math.max(0, timer.left - (Date.now() - timer.since));
      } else start(timer);
    }
  }
  let wasPaused = false;
  $: if (paused !== wasPaused) {
    wasPaused = paused;
    setPaused(paused);
  }

  $: steps = ['lock', 'wrong', ...(fakeHome ? ['fake', 'tap'] : showMessage ? ['message'] : ['photo']), 'mail'] as Step[];
  // The progress bar has a part per step; the short 'wrong' belongs to the one after it
  $: parts = steps.filter((s) => s !== 'wrong').map((s, i) => DURATION[s] + (i === 1 ? DURATION.wrong : 0));
  $: part = Math.max(0, steps.indexOf(step) - (step === 'lock' || step === 'wrong' ? 0 : 1));

  function show(next: Step) {
    clear();
    step = next;
    pressed = '';
    tapped = -1;

    if (next === 'lock') {
      run++;
      taps = 0;
      pin = '';
      '1254'.split('').forEach((d, i) => {
        later(() => ((pressed = d), (pin += d)), 700 + i * 330);
        later(() => (pressed = ''), 880 + i * 330);
      });
    }
    if (next === 'wrong') shoot();
    if (next === 'tap') {
      TAPS.forEach((app, i) => {
        later(() => ((tapped = app), taps++, shoot()), 250 + i * 1300);
        later(() => (tapped = -1), 1250 + i * 1300);
      });
    }

    later(() => show(steps[steps.indexOf(next) + 1] ?? 'lock'), DURATION[next]);
  }

  /** Without animations, the phone goes straight to what the switch does. */
  function restart(from: Step) {
    started = true;
    stopped = false;
    if (still) {
      clear();
      step = from === 'lock' ? 'mail' : from;
    } else show(from);
  }

  /** The ring around the front camera spins while a photo is taken. */
  let shooting = false;
  let shootTimer: ReturnType<typeof setTimeout>;
  function shoot() {
    clearTimeout(shootTimer);
    shooting = true;
    shootTimer = setTimeout(() => (shooting = false), step === 'tap' ? 900 : 1300);
  }

  // --- The switches ---
  async function switched(name: 'fake_home' | 'message', on: boolean) {
    // The app doesn't allow both at once either (config_message_conflict_message).
    if (on && name === 'fake_home') showMessage = false;
    if (on && name === 'message') fakeHome = false;
    if (on) trackEvent('lock_demo', name);
    await tick(); // so `steps` has the switch in it
    restart(still && on ? (name === 'fake_home' ? 'fake' : 'message') : 'lock');
    // On phones the switches are below the phone: bring it back into view
    if (phoneEl.getBoundingClientRect().top < 64) {
      demoEl.scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'start' });
    }
  }

  onMount(() => {
    still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const update = () => {
      const now = new Date();
      clock = now.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
      date = now.toLocaleDateString(`${LOCALE_META[$page.data.locale as Locale].htmlLang}-u-nu-latn`, { weekday: 'long', day: 'numeric', month: 'long' });
    };
    update();
    PHOTOS.forEach((src) => (new Image().src = src)); // so they are there when their card appears
    const id = setInterval(update, 5000);

    // Starts once a quarter of the phone is on screen, and waits while it isn't
    let onScreen = false;
    const look = () => {
      hidden = !onScreen || document.hidden;
      if (!hidden && !started) restart('lock');
    };
    const seen = new IntersectionObserver(
      ([e]) => {
        onScreen = e.isIntersecting;
        look();
      },
      { threshold: 0.25 }
    );
    document.addEventListener('visibilitychange', look);
    seen.observe(phoneEl);
    return () => {
      clearInterval(id);
      seen.disconnect();
      document.removeEventListener('visibilitychange', look);
    };
  });

  onDestroy(() => {
    clear();
    clearTimeout(shootTimer);
  });
</script>

<div class="demo" bind:this={demoEl}>
  <div>
    <p class="caption">
      <span>{#if badge}<b class="badge" class:pro={badge === 'pro'}>{badge === 'pro' ? t.pro : t.free}</b>{/if}{caption}</span>
    </p>

    {#if !still}
      <div class="progress" class:paused>
        {#each parts as ms, i (`${run} ${i}`)}
          <i aria-hidden="true"><i class:done={i < part} class:now={started && i === part} style="animation-duration:{ms}ms"></i></i>
        {/each}
        <button type="button" aria-label={stopped ? t.play : t.pause} on:click={() => (stopped = !stopped)}>
          <span class="material-icons" aria-hidden="true">{stopped ? 'play_arrow' : 'pause'}</span>
        </button>
      </div>
    {/if}

    <div class="stage" bind:this={phoneEl} aria-hidden="true">
      <div class="phone">
        <div class="screen">
          {#if screen === 'lock'}
            <div class="lock">
              <strong class="clock">{clock || '10:35'}</strong>
              <span class="date">{date || ' '}</span>
              <div class="entry" class:wrong={step !== 'lock'} class:shake={step === 'wrong'}>
                <p>{step === 'lock' ? t.enterPin : t.wrongPin}</p>
                <div class="dots" dir="ltr">
                  {#each [0, 1, 2, 3] as i}<i class:on={i < pin.length}></i>{/each}
                </div>
              </div>
              <div class="pad" dir="ltr">
                {#each ['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0', ''] as d}
                  <span class:key={d} class:pressed={d && pressed === d}>{d}</span>
                {/each}
              </div>
            </div>
          {:else if screen === 'message'}
            <!-- As in the app: black until the photo is saved, then their own face behind the text -->
            <div class="message"><img src={PHOTOS[0]} alt="" width="320" height="380" /><p>{t.message}</p></div>
          {:else}
            <div class="home">
              <strong class="clock">{clock}</strong>
              <div class="apps" dir="ltr">
                {#each APPS as [icon, color], i}
                  <span class="app material-icons" class:tapped={tapped === i} style="background:{color}">{icon}</span>
                {/each}
              </div>
            </div>
          {/if}
        </div>

        <div class="camera" class:shooting>
          <svg viewBox="0 0 40 40"><circle cx="20" cy="20" r="17" pathLength="100" /></svg>
        </div>
      </div>

      <div class="cards">
        {#if reacting && step !== 'mail'}
          <div class="card shot" in:fly={{ y: 30, duration: 350, delay: 700 }}>
            {#key taps}
              <img src={PHOTOS[taps % 2]} alt="" width="320" height="380" in:fade={{ duration: 200 }} />
            {/key}
            <div>
              <b><svg viewBox="0 0 24 24"><path d="M4 12l5 5L20 6" /></svg>{taps ? t.anotherPhoto : t.photoTaken}</b>
              <small>{clock} · {t.frontCamera}</small>
            </div>
          </div>
        {/if}
        {#if step === 'mail'}
          <div class="card mail" in:fly={{ y: 40, duration: 400 }}>
            <div class="mail-head">
              <span class="avatar material-icons">mail</span>
              <div>
                <small>CrookCatcher · {t.toYou}</small>
                <b>{t.mailTitle}</b>
              </div>
            </div>
            <div class="map">
              <Map />
              <img src={PHOTOS[0]} alt="" width="320" height="380" />
            </div>
          </div>
        {/if}
      </div>
    </div>
  </div>

  <div class="settings">
    <h3>{t.moreTitle}</h3>
    <div class="card list">
      <label class="row">
        <span class="tile material-icons">home</span>
        <span class="text"><b>{t.fakeTitle}</b><small><i class="badge pro">{t.pro}</i>{t.fakeText}</small></span>
        <input type="checkbox" role="switch" bind:checked={fakeHome} on:change={() => switched('fake_home', fakeHome)} />
      </label>
      <label class="row">
        <span class="tile material-icons">chat_bubble</span>
        <span class="text"><b>{t.messageTitle}</b><small><i class="badge pro">{t.pro}</i>{t.messageText}</small></span>
        <input type="checkbox" role="switch" bind:checked={showMessage} on:change={() => switched('message', showMessage)} />
      </label>
    </div>

    <div class="card more">
      <p><b class="badge pro">{t.pro}</b>{t.moreInPro}</p>
      <ul>
        {#each t.more as feature, i}
          <li><span class="tile material-icons" aria-hidden="true">{MORE_ICONS[i]}</span>{feature}</li>
        {/each}
      </ul>
    </div>
  </div>
</div>

<style>
  /* Flat and dark like the Play Store screenshots: green for caught, salmon for wrong */
  .demo {
    --card: #18201b;
    --line: #243029;
    --frame: #3a473f;
    --screen: #1e2822;
    --green: #5ee08f;
    --salmon: #ffb4ab;
    --muted: #a3b2a8;
    color: #f2f5f2;
    width: min(340px, 100%);
    margin: 0 auto;
    scroll-margin-top: 72px;
  }

  h3,
  p {
    margin: 0;
    color: inherit;
  }

  b,
  strong {
    color: inherit;
  }

  input:focus-visible,
  button:focus-visible {
    outline: 2px solid var(--green);
    outline-offset: 2px;
  }

  .card {
    border: 1.5px solid var(--line);
    border-radius: 18px;
    background: var(--card);
  }

  .badge {
    display: inline-block;
    padding: 1px 7px;
    border-radius: 5px;
    box-shadow: inset 0 0 0 1.5px var(--green);
    font-size: 0.75rem;
    font-style: normal;
    font-weight: 700;
    line-height: 1.5;
    text-transform: uppercase;
    color: var(--green);
  }

  .badge.pro {
    background: var(--green);
    color: #0e1310;
  }

  /* Always room for two lines, so the phone doesn't jump when the text changes */
  .caption {
    display: flex;
    align-items: flex-end;
    justify-content: center;
    min-height: 3.3rem;
    margin-bottom: 4px;
    line-height: 1.4;
    text-align: center;
    text-wrap: balance;
    color: #c9cfca;
  }

  .caption .badge {
    margin-inline-end: 8px;
  }

  /* ---- Progress: one part per step, as in stories ---- */
  .progress {
    display: flex;
    align-items: center;
    gap: 5px;
    width: 276px;
    max-width: 100%;
    margin: 0 auto 8px;
  }

  .progress > i {
    flex: 1;
    height: 4px;
    overflow: hidden;
    border-radius: 2px;
    background: #34413a;
  }

  .progress > i > i {
    display: block;
    width: 0;
    height: 100%;
    border-radius: 2px;
    background: var(--green);
  }

  .progress .done {
    width: 100%;
  }

  .progress .now {
    animation: fill linear forwards;
  }

  .progress.paused .now {
    animation-play-state: paused;
  }

  .progress button {
    display: grid;
    place-items: center;
    width: 32px;
    height: 32px;
    margin-inline: 2px -8px;
    padding: 0;
    border: 0;
    background: none;
    color: var(--muted);
    cursor: pointer;
  }

  .progress button:hover {
    color: #fff;
  }

  .progress .material-icons {
    font-size: 20px;
  }

  /* ---- Phone: on small screens its lower end fades out, to keep the page short. The cards lie on top ---- */
  .stage {
    position: relative;
    width: min(340px, 100%);
    height: 420px;
    margin: 0 auto;
    overflow: hidden;
  }

  .phone {
    position: relative;
    width: 284px;
    height: 620px;
    margin: 0 auto;
    padding: 4px;
    border-radius: 38px;
    background: var(--frame);
    mask-image: linear-gradient(#000 330px, transparent 418px);
  }

  .screen {
    height: 100%;
    overflow: hidden;
    border-radius: 34px;
    background: var(--screen);
  }

  .camera {
    position: absolute;
    top: 14px;
    inset-inline: 0;
    z-index: 1;
    width: 16px;
    height: 16px;
    margin: 0 auto;
    border-radius: 50%;
    background: radial-gradient(circle, #5b7f9c 0 10%, #17242e 34%, #020303 62%);
    box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.12);
    pointer-events: none;
  }
  .camera svg {
    position: absolute;
    inset: -10px;
    width: 36px;
    height: 36px;
    max-width: none;
    opacity: 0;
    transform: scale(0.5);
    transition: opacity 0.25s, transform 0.25s;
  }
  .camera.shooting svg {
    opacity: 1;
    transform: none;
  }
  .camera circle {
    fill: none;
    stroke: #5ee08f;
    stroke-width: 3.5;
    stroke-linecap: round;
    stroke-dasharray: 68 32;
    transform-origin: center;
  }
  .camera.shooting circle {
    animation: spin 0.7s linear infinite;
  }

  .lock,
  .home {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding-top: 50px;
  }

  .clock {
    font-size: 3.1rem;
    font-weight: 400;
    line-height: 1;
  }

  .lock .clock,
  .date {
    display: none;
  }

  .date {
    margin-top: 8px;
    font-size: 0.875rem;
    color: var(--muted);
  }

  .entry {
    text-align: center;
    font-weight: 600;
  }

  .entry.wrong {
    color: var(--salmon);
  }

  .dots {
    display: flex;
    justify-content: center;
    gap: 12px;
    margin: 10px 0 18px;
  }

  .dots i {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    box-shadow: inset 0 0 0 1.5px currentColor;
  }

  .dots i.on {
    background: currentColor;
  }

  .shake {
    animation: shake 0.4s;
  }

  .pad {
    display: grid;
    grid-template-columns: repeat(3, 58px);
    gap: 10px 16px;
  }

  .pad span {
    display: grid;
    place-items: center;
    height: 58px;
    border-radius: 50%;
    font-size: 1.5rem;
    transition: background 0.15s, border-radius 0.15s;
  }

  .pad .key {
    background: #2a372f;
  }

  .pad .pressed {
    border-radius: 32%;
    background: #5b6b61;
  }

  .home {
    animation: appear 0.2s;
  }

  .apps {
    display: grid;
    grid-template-columns: repeat(4, 50px);
    gap: 18px 14px;
    margin-top: 22px;
  }

  .app {
    display: grid;
    place-items: center;
    width: 50px;
    height: 50px;
    border-radius: 16px;
    font-size: 26px;
    color: #fff;
    transition: box-shadow 0.15s;
  }

  .app.tapped {
    box-shadow: 0 0 0 4px var(--screen), 0 0 0 7px #f2f5f2;
  }

  .message {
    position: relative;
    display: grid;
    place-items: center;
    height: 420px;
    padding: 40px 22px 110px;
    animation: appear 0.2s;
  }

  .screen:has(.message) {
    background: #050706;
  }

  .message img {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    opacity: 0.6;
    animation: photo 0.4s 1.1s backwards;
  }

  .message p {
    position: relative;
    text-shadow: 0 2px 14px rgba(0, 0, 0, 0.8);
    font-size: 2.2rem;
    font-weight: 700;
    line-height: 1.14;
    text-align: center;
    text-wrap: balance;
    overflow-wrap: anywhere;
  }

  /* ---- Cards ---- */
  .cards {
    position: absolute;
    inset-inline: 0;
    bottom: 0;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .cards .card {
    box-shadow: 0 -4px 24px rgba(0, 0, 0, 0.45);
  }

  .cards b {
    font-weight: 700;
    line-height: 1.25;
  }

  .cards small {
    font-size: 0.875rem;
    color: var(--muted);
  }

  .cards img {
    display: block;
    object-fit: cover;
  }

  .shot {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 8px;
  }

  .shot img {
    width: 78px;
    height: 78px;
    border-radius: 11px;
  }

  .shot b {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 1.125rem;
  }

  .shot b svg {
    flex: none;
    width: 18px;
    fill: none;
    stroke: var(--green);
    stroke-width: 2.8;
    stroke-linecap: round;
    stroke-linejoin: round;
  }

  .mail {
    overflow: hidden;
  }

  .mail-head {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 14px;
  }

  .mail-head small,
  .mail-head b {
    display: block;
  }

  .avatar {
    display: grid;
    flex: none;
    place-items: center;
    width: 38px;
    height: 38px;
    border-radius: 50%;
    background: var(--green);
    color: #0e1310;
    font-size: 20px;
  }

  .map {
    position: relative;
    height: 170px;
  }

  .map img {
    position: absolute;
    bottom: 12px;
    inset-inline-start: 14px;
    width: 112px;
    height: 142px;
    border: 2.5px solid #f2f5f2;
    border-radius: 10px;
  }

  /* The map is not mirrored, so in Arabic the photo stays clear of the pin on the left too */
  .map:dir(rtl) img {
    inset-inline: auto 14px;
  }

  /* ---- Switches ---- */
  .settings {
    width: min(340px, 100%);
    margin: 20px auto 0;
  }

  .settings h3 {
    margin-bottom: 12px;
    font-size: 1.15rem;
    line-height: 1.25;
  }

  .list {
    padding: 2px 14px;
  }

  .row {
    display: flex;
    align-items: center;
    gap: 12px;
    min-height: 64px;
    padding: 10px 0;
    cursor: pointer;
  }

  .row + .row {
    border-top: 1.5px solid var(--line);
  }

  .tile {
    display: grid;
    flex: none;
    place-items: center;
    width: 40px;
    height: 40px;
    border-radius: 11px;
    background: #222d27;
    color: var(--green);
    font-size: 21px;
  }

  .text {
    display: flex;
    flex: 1;
    flex-direction: column;
    line-height: 1.3;
  }

  .text .badge {
    margin-inline-end: 6px;
    font-size: 0.6875rem;
  }

  .text small {
    font-size: 0.875rem;
    color: var(--muted);
  }

  .row input {
    appearance: none;
    flex: none;
    position: relative;
    width: 48px;
    height: 28px;
    margin: 0;
    border-radius: 999px;
    background: #3a4640;
    cursor: pointer;
    transition: background 0.2s;
  }
  .row input::after {
    content: '';
    position: absolute;
    top: 4px;
    inset-inline-start: 4px;
    width: 20px;
    height: 20px;
    border-radius: 50%;
    background: #fff;
    transition: inset-inline-start 0.2s;
  }
  .row input:checked {
    background: #5ee08f;
  }
  .row input:checked::after {
    inset-inline-start: 24px;
    background: #0e1310;
  }

  .more {
    margin-top: 12px;
    padding: 14px;
  }

  .more p {
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 700;
  }

  .more ul {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px 10px;
    margin: 14px 0 0;
    padding: 0;
    list-style: none;
  }

  .more li {
    display: flex;
    align-items: center;
    gap: 10px;
    margin: 0;
    font-size: 0.9375rem;
    line-height: 1.25;
    color: #dfe5e0;
    overflow-wrap: anywhere;
    hyphens: auto;
  }

  .more .tile {
    width: 34px;
    height: 34px;
    border-radius: 10px;
    font-size: 19px;
    overflow-wrap: normal;
  }

  /* ---- Wide screens: phone and switches next to each other ---- */
  @media (min-width: 1200px) {
    .demo {
      display: grid;
      width: auto;
      margin: 0;
      grid-template-columns: 316px 330px;
      gap: 24px;
      align-items: center;
    }

    .stage {
      height: 576px;
    }

    .phone {
      height: 576px;
      mask-image: none;
    }

    .cards {
      bottom: 22px;
    }

    .lock .clock,
    .date {
      display: block;
    }

    .entry {
      margin-top: 44px;
    }

    .message {
      height: 568px;
    }

    .settings {
      margin-top: 0;
    }
  }

  @keyframes shake {
    20%,
    60% {
      transform: translateX(-8px);
    }
    40%,
    80% {
      transform: translateX(8px);
    }
  }

  @keyframes fill {
    to {
      width: 100%;
    }
  }

  @keyframes photo {
    from {
      opacity: 0;
    }
  }

  @keyframes appear {
    from {
      opacity: 0;
      transform: scale(1.04);
    }
  }

  @keyframes spin {
    to {
      transform: rotate(360deg);
    }
  }

  @media (prefers-reduced-motion: reduce) {
    .shake,
    .home,
    .message,
    .message img,
    .camera.shooting circle {
      animation: none;
    }
  }
</style>
