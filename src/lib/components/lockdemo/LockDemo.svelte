<script lang="ts">
  import { onDestroy, onMount } from 'svelte';
  import { fade, fly } from 'svelte/transition';
  import { pushState } from '$app/navigation';
  import { page } from '$app/stores';
  import { LOCALE_META, type Locale } from '$lib/i18n';
  import { trackEvent } from '$lib/play-store';
  import PlayStoreButton from '../PlayStoreButton.svelte';
  import Crook from './Crook.svelte';
  import Map from './Map.svelte';

  /**
   * What CrookCatcher does, played on a phone: wrong PIN, photo, email. It plays by itself, so nobody
   * has to tap anything to get it. After that, visitors can try it and switch on the Pro reactions.
   * Wide screens show a phone next to the owner's side (inbox + settings). On phones the demo fills
   * the screen, so the visitor's own phone plays the part, and the owner's side is a bottom sheet.
   */

  /** hero.demo in content/home.*.json. Feature names and messages are the app's own translations. */
  export let t: (typeof import('$content/home.en.json'))['hero']['demo'];

  const APPS = [
    ['photo_library', '#e8710a'],
    ['mail', '#d93025'],
    ['account_balance', '#188038'],
    ['chat_bubble', '#1a73e8'],
    ['map', '#12858d'],
    ['calendar_today', '#7b4ddb'],
    ['folder', '#5f6b76'],
    ['music_note', '#c2185b'],
    ['settings', '#45525c']
  ];

  type Screen = 'lock' | 'fake' | 'message';

  let screen: Screen = 'lock';
  let pin = '';
  let wrong = false;
  let busy = false;

  let fakeHome = false;
  let showMessage = false;
  let alarm = false;
  let message = t.messages[0];

  let shots: number[] = []; // which crook drawing each photo shows
  let mail: { time: string } | null = null;
  let siren = false;

  let clock = '';
  let date = '';
  let full = false;
  let sheet = false;
  let demoEl: HTMLElement;
  let phoneEl: HTMLElement;

  let timers: ReturnType<typeof setTimeout>[] = [];
  const later = (fn: () => void, ms: number) => timers.push(setTimeout(fn, ms));
  const clearTimers = () => {
    timers.forEach(clearTimeout);
    timers = [];
  };

  // --- The part that plays by itself ---
  type Step = 'lock' | 'wrong' | 'photo' | 'mail';
  let auto = true;
  let step: Step = 'lock';
  let pressed = ''; // the key that lights up when nobody is touching the phone
  let started = false;
  const PLAYS = 2; // then it rests on the email, so it doesn't keep pulling at the reader

  function play(round = 1) {
    if (!auto) return;
    step = 'lock';
    pin = '';
    wrong = false;
    '1254'.split('').forEach((d, i) => later(() => ((pressed = d), (pin += d)), 900 + i * 330));
    [0, 1, 2, 3].forEach((i) => later(() => (pressed = ''), 1080 + i * 330));
    later(() => ((wrong = true), (step = 'wrong')), 2400);
    later(() => ((step = 'photo'), shoot()), 3500);
    later(() => (step = 'mail'), 5700);
    if (round < PLAYS) later(() => play(round + 1), 11500);
  }

  /** The visitor takes over. */
  function stopAuto() {
    if (!auto) return;
    clearTimers();
    auto = false;
    pressed = '';
    pin = '';
    wrong = false;
  }

  /** Shows a setting straight away: a wrong PIN enters itself. */
  function demonstrate() {
    lockAgain();
    '1254'.split('').forEach((d, i) => {
      later(() => ((pressed = d), press(d)), 500 + i * 200);
      later(() => (pressed = ''), 620 + i * 200);
    });
  }

  // --- What the line above the phone says ---
  $: narrator = auto
    ? t[step]
    : siren
      ? t.alarmHint
      : screen === 'fake'
        ? shots.length > 2
          ? t.tapHint
          : t.fakeHint
        : screen === 'message'
          ? t.messageHint
          : mail
            ? t.inboxKnows
            : t.guess;

  /** The ring around the front camera spins while a photo is taken. */
  let shooting = false;
  let shootTimer: ReturnType<typeof setTimeout>;
  function shoot() {
    clearTimeout(shootTimer);
    shooting = true;
    shootTimer = setTimeout(() => (shooting = false), 1500);
  }

  function takePhoto() {
    shots = [...shots, shots.length].slice(-6);
    shoot();
  }

  // --- Alarm: a quiet two-tone siren, made in the browser so there is no sound file to load ---
  let audio: AudioContext | null = null;

  function startSiren() {
    stopSiren();
    siren = true;
    try {
      audio = new AudioContext();
      const osc = audio.createOscillator();
      const gain = audio.createGain();
      osc.type = 'square';
      gain.gain.value = 0.06;
      for (let i = 0; i < 16; i++) osc.frequency.setValueAtTime(i % 2 ? 660 : 880, audio.currentTime + i * 0.45);
      osc.connect(gain).connect(audio.destination);
      osc.start();
    } catch {
      // No sound available: the pulsing edge still shows the alarm.
    }
    later(stopSiren, 7000);
  }

  function stopSiren() {
    siren = false;
    audio?.close();
    audio = null;
  }

  // --- The lock screen ---
  function tap(d: string) {
    stopAuto();
    press(d);
  }

  function press(d: string) {
    if (busy || screen !== 'lock' || pin.length === 4) return;
    wrong = false;
    pin += d;
    if (pin.length === 4) {
      busy = true;
      later(check, 220);
    }
  }

  function check() {
    wrong = true;
    navigator.vibrate?.(120);
    shots = [];
    takePhoto();
    later(takePhoto, 500);
    if (alarm) startSiren();
    later(() => {
      pin = '';
      busy = false;
      if (fakeHome) screen = 'fake';
      else if (showMessage) screen = 'message';
    }, 650);
    later(sendMail, 1700);
  }

  function sendMail() {
    mail = { time: new Date().toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' }) };
    // The first alert opens by itself; after that the visitor may be busy with the fake home screen.
    if (full && screen === 'lock') sheet = true;
  }

  function lockAgain() {
    auto = false;
    pressed = '';
    clearTimers();
    stopSiren();
    screen = 'lock';
    pin = '';
    wrong = false;
    busy = false;
    sheet = false;
  }

  // The app doesn't allow both at once either (config_message_conflict_message).
  function setFake() {
    if (fakeHome) showMessage = false;
    settingChanged('fake_home', fakeHome);
  }
  function setMessage() {
    if (showMessage) fakeHome = false;
    settingChanged('message', showMessage);
  }
  function settingChanged(name: string, on: boolean) {
    if (on) {
      trackEvent('lock_demo', name);
      return demonstrate();
    }
    const keepSheet = sheet;
    lockAgain();
    sheet = keepSheet;
  }

  // --- Full screen on phones; Android's back button closes it ---
  function open() {
    if (window.matchMedia('(min-width: 1200px)').matches) return;
    stopAuto();
    trackEvent('lock_demo', 'open');
    full = true;
    pushState('', { lockDemo: true });
  }
  function close() {
    history.back();
  }
  function onBack() {
    if (!full) return;
    full = false;
    lockAgain();
    // Back on the page, the small phone rests on the email
    mail = null;
    auto = true;
    step = 'mail';
  }
  $: if (typeof document !== 'undefined') document.documentElement.style.overflow = full ? 'hidden' : '';

  function onKey(e: KeyboardEvent) {
    if (full && e.key === 'Escape') return sheet ? (sheet = false) : close();
    if (!demoEl?.contains(document.activeElement)) return;
    if (/^\d$/.test(e.key)) tap(e.key);
    else if (e.key === 'Backspace') pin = pin.slice(0, -1);
  }
  const onHide = () => document.hidden && stopSiren();

  onMount(() => {
    const update = () => {
      const now = new Date();
      clock = now.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
      date = now.toLocaleDateString(`${LOCALE_META[$page.data.locale as Locale].htmlLang}-u-nu-latn`, { weekday: 'long', day: 'numeric', month: 'long' });
    };
    update();
    const id = setInterval(update, 5000);

    // Starts once a quarter of the phone is on screen
    const seen = new IntersectionObserver(
      ([e]) => {
        if (!e.isIntersecting || started) return;
        started = true;
        seen.disconnect();
        if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) step = 'mail';
        else play();
      },
      { threshold: 0.25 }
    );
    seen.observe(phoneEl);
    return () => {
      clearInterval(id);
      seen.disconnect();
    };
  });

  onDestroy(() => {
    clearTimers();
    clearTimeout(shootTimer);
    if (typeof document === 'undefined') return;
    stopSiren();
    document.documentElement.style.overflow = '';
  });
</script>

<svelte:window on:keydown={onKey} on:popstate={onBack} />
<svelte:document on:visibilitychange={onHide} />

<div class="demo" class:full bind:this={demoEl}>
  <div class="device">
    <div class="bar">
      <p class="narrator" aria-live={auto ? 'off' : 'polite'}>{narrator}</p>
      <button class="close" on:click={close} aria-label={t.close}><span class="material-icons">close</span></button>
    </div>

    <div class="phone" class:siren bind:this={phoneEl}>
      <div class="screen">
        {#if screen === 'lock'}
          <div class="lock">
            <div class="when">
              <strong>{clock || '10:35'}</strong>
              <span>{date || ' '}</span>
            </div>
            <div class="entry" class:shake={wrong}>
              <p>{wrong ? t.wrongPin : t.enterPin}</p>
              <div class="dots" class:wrong dir="ltr">
                {#each [0, 1, 2, 3] as i}<i class:on={i < pin.length}></i>{/each}
              </div>
            </div>
            <div class="pad" dir="ltr">
              {#each ['1', '2', '3', '4', '5', '6', '7', '8', '9'] as d}
                <button class:pressed={pressed === d} on:click={() => tap(d)}>{d}</button>
              {/each}
              <span></span>
              <button on:click={() => tap('0')}>0</button>
              <button class="ghost" on:click={() => (pin = pin.slice(0, -1))} aria-label={t.delete}>
                <span class="material-icons">backspace</span>
              </button>
            </div>
          </div>
        {:else if screen === 'message'}
          <div class="message">
            <div class="message-photo"><Crook pose={1} /></div>
            <p>{message || t.messages[0]}</p>
          </div>
        {:else}
          <div class="home">
            <div class="when small"><strong>{clock}</strong><span>{date}</span></div>
            <div class="apps">
              {#each APPS as [icon, color], i}
                <button on:click={() => screen === 'fake' && takePhoto()}>
                  <span class="app-icon" style="background:{color}"><span class="material-icons">{icon}</span></span>
                  {t.apps[i]}
                </button>
              {/each}
            </div>
          </div>
        {/if}
      </div>

      <div class="camera" class:shooting aria-hidden="true">
        <svg viewBox="0 0 40 40"><circle cx="20" cy="20" r="17" pathLength="100" /></svg>
      </div>

      {#if !full}
        <button class="start" on:click={open} aria-label={t.tryIt}></button>
      {/if}
    </div>

    {#if auto && step === 'photo'}
      <div class="snap" in:fly={{ y: -50, duration: 400, delay: 1000 }} out:fade={{ duration: 150 }}><Crook pose={1} /></div>
    {/if}
    {#if auto && step === 'mail'}
      <div class="toast" in:fly={{ y: -12, duration: 400 }} out:fade={{ duration: 200 }}>
        <div class="mail-head">
          <span class="avatar"><span class="material-icons">mail</span></span>
          <span class="from">{t.inbox}</span>
          <span class="now">{t.now}</span>
        </div>
        <p class="toast-title">{t.mailTitle}</p>
        <div class="shots">
          <div class="shot"><Crook pose={0} /></div>
          <div class="shot"><Crook pose={1} /></div>
          <div class="shot"><Map /></div>
        </div>
      </div>
    {/if}

    {#if !full}
      <button class="try" on:click={open}>{t.tryIt}</button>
    {/if}

    {#if full && !sheet && (mail || screen !== 'lock')}
      <div class="after" transition:fly={{ y: 40, duration: 220 }}>
        <button class="again" on:click={() => lockAgain()}>{t.lockAgain}</button>
        {#if mail}
          <button class="open-mail" on:click={() => (sheet = true)}>
            <span class="material-icons">mail</span> {t.seeMail}
          </button>
        {/if}
      </div>
    {/if}
  </div>

  {#if full && sheet}
    <button class="scrim" aria-label={t.back} on:click={() => (sheet = false)}></button>
  {/if}

  <aside class="panel" class:up={sheet} class:has-mail={mail} inert={full && !sheet}>
    {#if mail}
      {#key mail}
        <div class="mail" in:fly={{ y: 24, duration: 320 }}>
          <div class="mail-head">
            <span class="avatar"><span class="material-icons">mail</span></span>
            <span class="from">{t.inbox}</span>
            <time>{mail.time}</time>
          </div>
          <h3>{t.mailTitle}</h3>
          <div class="shots">
            {#each shots.slice(-2) as shot}
              <div class="shot"><Crook pose={shot} /></div>
            {/each}
            <div class="shot map">
              <Map />
            </div>
          </div>
          <p class="punch">{t.punch}</p>
          <div class="sheet-cta"><PlayStoreButton position="lock_demo" compact /></div>
        </div>
      {/key}
    {/if}

    <div class="settings">
      <h3>{t.moreTitle}</h3>
      <div class="row static-row">
        <span><b>{t.always}</b></span>
        <span class="tag">{t.free}</span>
      </div>
      <label class="row">
        <span><b>{t.fakeTitle}</b><small>{t.fakeText}</small></span>
        <span class="tag pro">{t.pro}</span>
        <input type="checkbox" role="switch" bind:checked={fakeHome} on:change={setFake} />
      </label>
      <label class="row">
        <span><b>{t.messageTitle}</b><small>{t.messageText}</small></span>
        <span class="tag pro">{t.pro}</span>
        <input type="checkbox" role="switch" bind:checked={showMessage} on:change={setMessage} />
      </label>
      {#if showMessage}
        <div class="message-edit">
          <input type="text" maxlength="60" bind:value={message} aria-label={t.messageLabel} />
          <div class="presets">
            {#each t.messages as m}<button class:on={message === m} on:click={() => (message = m)}>{m}</button>{/each}
          </div>
        </div>
      {/if}
      <label class="row">
        <span><b>{t.alarmTitle}</b><small>{t.alarmText}</small></span>
        <span class="tag pro">{t.pro}</span>
        <input type="checkbox" role="switch" bind:checked={alarm} on:change={() => settingChanged('alarm', alarm)} />
      </label>

      <button class="retry" on:click={() => lockAgain()}>{t.retry}</button>
    </div>
  </aside>

</div>

<style>
  .demo {
    color: #fff;
  }

  button {
    font: inherit;
    color: inherit;
    border: 0;
    background: none;
    cursor: pointer;
    touch-action: manipulation;
    -webkit-tap-highlight-color: transparent;
  }

  button:focus-visible,
  input:focus-visible {
    outline: 2px solid #5ee08f;
    outline-offset: 2px;
  }

  h3,
  p {
    margin: 0;
  }

  h3 {
    font-size: 1.1rem;
    line-height: 1.25;
    color: inherit;
  }

  /* ---- Phone ---- */
  .phone {
    position: relative;
    width: min(300px, 78vw);
    aspect-ratio: 9 / 18.5;
    margin: 0 auto;
    padding: 8px;
    border-radius: 44px;
    background: #050706;
    box-shadow:
      0 0 0 1.5px #3a4640,
      0 50px 90px -30px rgba(0, 0, 0, 0.8);
  }

  .screen {
    container-type: size;
    position: relative;
    height: 100%;
    overflow: hidden;
    border-radius: 36px;
    background:
      radial-gradient(circle at 78% 12%, rgba(94, 224, 143, 0.35), transparent 42%),
      radial-gradient(circle at 10% 95%, rgba(38, 110, 120, 0.7), transparent 55%),
      #10211c;
    user-select: none;
  }

  /* Front camera, with a ring that spins while it takes a photo */
  .camera {
    position: absolute;
    top: 18px;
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

  .full .camera {
    top: 14px;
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

  .phone.siren::after {
    content: '';
    position: absolute;
    inset: 8px;
    border-radius: 36px;
    box-shadow: inset 0 0 0 6px #ff5a4f, inset 0 0 60px rgba(255, 90, 79, 0.7);
    pointer-events: none;
    animation: pulse 1s ease-in-out infinite alternate;
  }

  .lock {
    display: flex;
    flex-direction: column;
    align-items: center;
    height: 100%;
    padding: 9cqh 0 5cqh;
  }

  .when {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1cqh;
    font-size: clamp(12px, 2.4cqh, 16px);
    color: rgba(255, 255, 255, 0.8);
  }

  .when strong {
    font-family: Nexa, sans-serif;
    font-size: min(11cqh, 27cqw);
    line-height: 1;
    letter-spacing: -0.03em;
    color: #fff;
  }

  .entry {
    margin-top: auto;
    text-align: center;
    font-size: clamp(13px, 2.4cqh, 17px);
  }

  .dots {
    display: flex;
    justify-content: center;
    gap: 14px;
    margin: 1.8cqh 0 3cqh;
  }

  .dots i {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    border: 1.5px solid rgba(255, 255, 255, 0.75);
  }

  .dots i.on {
    background: #fff;
  }

  .dots.wrong i {
    border-color: #ff8a80;
    background: #ff8a80;
  }

  .shake {
    animation: shake 0.4s;
  }

  .pad {
    --key: min(10.6cqh, 23cqw);
    display: grid;
    grid-template-columns: repeat(3, var(--key));
    gap: min(1.7cqh, 14px) min(5cqw, 22px);
  }

  .pad button {
    display: flex;
    align-items: center;
    justify-content: center;
    height: var(--key);
    padding: 0;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.13);
    font-size: min(4.6cqh, 28px);
    transition: background 0.15s, border-radius 0.15s;
  }

  .pad button:active {
    border-radius: 32%;
    background: rgba(255, 255, 255, 0.35);
  }

  .pad .ghost {
    background: none;
  }

  .pad .material-icons {
    font-size: 22px;
  }

  .home {
    height: 100%;
    padding: 9cqh 6cqw;
    animation: appear 0.3s;
  }

  .when.small strong {
    font-size: min(7cqh, 17cqw);
  }

  .apps {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 4cqh 4px;
    margin-top: 9cqh;
  }

  .apps button {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    padding: 0;
    font-size: 12px;
    transition: transform 0.15s;
  }

  .apps button:active {
    transform: scale(0.88);
  }

  .app-icon {
    display: grid;
    place-items: center;
    width: min(18cqw, 64px);
    aspect-ratio: 1;
    border-radius: 50%;
  }

  .message {
    position: relative;
    display: grid;
    place-items: center;
    height: 100%;
    background: #000;
    animation: appear 0.2s;
  }

  .message-photo {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    opacity: 0.62;
  }

  .message p {
    position: relative;
    padding: 0 7cqw;
    font-family: Nexa, sans-serif;
    font-size: 12cqw;
    line-height: 1.1;
    text-align: center;
    overflow-wrap: anywhere;
    text-shadow: 0 2px 16px #000;
  }

  /* On phones the small phone only plays; one tap anywhere on it opens the real thing */
  .start {
    position: absolute;
    inset: 0;
    z-index: 2;
    padding: 0;
  }

  .device {
    position: relative;
  }

  .pad button.pressed {
    border-radius: 32%;
    background: rgba(255, 255, 255, 0.5);
  }

  .snap {
    position: absolute;
    top: 64px;
    inset-inline-end: max(0px, calc(50% - 168px));
    z-index: 3;
    width: 112px;
    aspect-ratio: 4 / 5;
    overflow: hidden;
    border: 5px solid #fff;
    border-radius: 14px;
    transform: rotate(4deg);
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5);
    pointer-events: none;
  }

  .toast {
    position: absolute;
    top: 82px; /* just below the front camera */
    inset-inline: 0;
    z-index: 3;
    width: min(340px, 100%);
    margin: 0 auto;
    padding: 12px 14px 14px;
    border-radius: 22px;
    background: #fff;
    color: #16201a;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
    pointer-events: none;
  }

  .toast .mail-head {
    margin-bottom: 6px;
  }

  .toast .now {
    margin-inline-start: auto;
  }

  .toast .toast-title {
    font-weight: 700;
    line-height: 1.25;
    color: #16201a;
  }

  .toast .shots {
    margin-top: 8px;
  }

  .toast .shot {
    aspect-ratio: 1.1;
  }

  .try {
    display: block;
    min-height: 48px;
    margin: 16px auto 0;
    padding: 0 24px;
    border: 1.5px solid rgba(255, 255, 255, 0.35);
    border-radius: 999px;
    font-weight: 700;
  }

  /* The small phone leaves out the clock, so the PIN and the email are on screen before scrolling */
  @media (max-width: 1199px) {
    .demo:not(.full) .phone {
      width: min(320px, 86vw);
      height: 400px;
      aspect-ratio: auto;
    }

    .demo:not(.full) .bar {
      display: block;
      margin-bottom: 10px;
      text-align: center;
    }

    .demo:not(.full) .close,
    .demo:not(.full) .lock .when {
      display: none;
    }

    .demo:not(.full) .lock {
      padding-top: 50px;
    }

    .demo:not(.full) .entry {
      margin-top: 0;
      font-size: 16px;
    }

    .demo:not(.full) .pad {
      --key: 56px;
    }
  }

  .after,
  .panel {
    display: none;
  }

  .narrator {
    font-size: 1rem;
    line-height: 1.35;
    text-wrap: balance;
  }

  /* ---- Full screen on a phone ---- */
  .full {
    position: fixed;
    inset: 0;
    z-index: 1000;
    background: #050706;
  }

  .full .device {
    display: flex;
    flex-direction: column;
    height: 100%;
    max-width: 520px;
    margin: 0 auto;
  }

  .full .bar {
    display: flex;
    align-items: center;
    gap: 12px;
    min-height: 64px;
    padding: 8px;
    padding-inline-start: 20px;
  }

  .full .narrator {
    flex: 1;
  }

  .close {
    display: grid;
    place-items: center;
    width: 48px;
    height: 48px;
  }

  .full .phone {
    flex: 1;
    width: 100%;
    min-height: 0;
    aspect-ratio: auto;
    padding: 0;
    border-radius: 28px 28px 0 0;
    box-shadow: none;
  }

  .full .screen {
    border-radius: 28px 28px 0 0;
  }

  .full .phone.siren::after {
    inset: 0;
    border-radius: 28px 28px 0 0;
  }

  .full .after {
    display: flex;
    gap: 10px;
    padding: 12px 16px calc(12px + env(safe-area-inset-bottom));
  }

  .after button {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    min-height: 48px;
    border-radius: 999px;
    font-weight: 700;
    background: #26302b;
  }

  .after .open-mail {
    flex: 1.5;
    background: #5ee08f;
    color: #0e1310;
  }

  .after .material-icons {
    font-size: 20px;
  }

  .scrim {
    position: absolute;
    inset: 0;
    background: rgba(0, 0, 0, 0.55);
  }

  .full .panel {
    display: block;
    position: absolute;
    inset-inline: 0;
    bottom: 0;
    max-width: 520px;
    max-height: 90%;
    margin: 0 auto;
    padding: 12px 12px calc(16px + env(safe-area-inset-bottom));
    overflow-y: auto;
    overscroll-behavior: contain;
    border-radius: 28px 28px 0 0;
    background: #0e1512;
    transform: translateY(105%);
    visibility: hidden;
    transition: transform 0.35s cubic-bezier(0.2, 0.8, 0.2, 1), visibility 0.35s;
  }

  .full .panel.up {
    transform: none;
    visibility: visible;
  }

  /* ---- The owner's side: inbox and settings ---- */
  .mail {
    padding: 16px;
    border-radius: 22px;
    background: #fff;
    color: #16201a;
  }

  .mail-head {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 10px;
    font-size: 0.875rem;
    color: #56655b;
  }

  .avatar {
    display: grid;
    place-items: center;
    width: 26px;
    height: 26px;
    border-radius: 50%;
    background: #5ee08f;
    color: #0e1310;
  }

  .avatar .material-icons {
    font-size: 16px;
  }

  .mail time {
    margin-inline-start: auto;
  }

  .shots {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin-top: 12px;
  }

  .shot {
    aspect-ratio: 4 / 5;
    overflow: hidden;
    border-radius: 12px;
    background: #16262b;
  }

  .mail .punch {
    margin-top: 14px;
    color: #16201a;
    font-family: Nexa, sans-serif;
    font-size: 1.15rem;
  }

  .sheet-cta {
    margin-top: 10px;
  }

  .settings {
    padding: 20px 8px 4px;
  }

  .row {
    display: flex;
    align-items: center;
    gap: 12px;
    min-height: 56px;
    padding: 8px 0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    cursor: pointer;
  }

  .row.static-row {
    cursor: default;
  }

  .row > span:first-child {
    display: flex;
    flex: 1;
    flex-direction: column;
    line-height: 1.3;
  }

  .row b {
    color: #fff;
  }

  .row small {
    font-size: 0.875rem;
    color: #a3b2a8;
  }

  .tag {
    padding: 2px 8px;
    border-radius: 999px;
    border: 1px solid #45574d;
    font-size: 0.75rem;
    font-weight: 700;
    color: #a3b2a8;
  }

  .tag.pro {
    border-color: transparent;
    background: rgba(94, 224, 143, 0.16);
    color: #5ee08f;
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

  .message-edit {
    padding: 12px 0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  }

  .message-edit input {
    width: 100%;
    padding: 11px 14px;
    border: 1px solid #45574d;
    border-radius: 12px;
    background: #18201b;
    color: #fff;
    font: inherit;
    font-size: 16px;
  }

  .presets {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 8px;
  }

  .presets button {
    padding: 7px 12px;
    border-radius: 999px;
    background: #222d27;
    font-size: 0.875rem;
  }

  .presets button.on {
    background: #5ee08f;
    color: #0e1310;
  }

  .retry {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    width: 100%;
    min-height: 48px;
    margin-top: 16px;
    border-radius: 999px;
    font-weight: 700;
    background: #222d27;
  }

  .retry {
    background: #5ee08f;
    color: #0e1310;
  }

  /* ---- Wide screens: phone and the owner's side next to each other ---- */
  @media (min-width: 1200px) {
    .demo {
      display: grid;
      grid-template-columns: 300px 340px;
      gap: 36px;
      align-items: start;
    }

    .start,
    .try,
    .close,
    .retry,
    .sheet-cta {
      display: none;
    }

    .bar {
      display: block;
      min-height: 3.4rem;
      text-align: center;
    }

    .panel {
      display: block;
      padding-top: 3.4rem;
    }

    /* Make room for the email without pushing the settings off the screen */
    .panel.has-mail {
      padding-top: 0;
    }

    .has-mail .row {
      min-height: 44px;
      padding: 4px 0;
    }

    .has-mail .row small {
      display: none;
    }

    .has-mail .settings {
      padding-top: 14px;
    }

    .has-mail .shot {
      aspect-ratio: 1;
    }

    .has-mail .punch {
      font-size: 1.05rem;
      line-height: 1.2;
    }

    .phone {
      width: 300px;
    }

    .toast {
      top: 110px;
      inset-inline: -24px;
      width: auto;
    }

    .snap {
      top: 130px;
      inset-inline-end: -36px;
      width: 132px;
    }
  }

  @keyframes shake {
    20%,
    60% {
      transform: translateX(-10px);
    }
    40%,
    80% {
      transform: translateX(10px);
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

  @keyframes pulse {
    from {
      opacity: 0.35;
    }
  }

  @media (prefers-reduced-motion: reduce) {
    .shake,
    .home,
    .message,
    .camera.shooting circle,
    .phone.siren::after {
      animation: none;
    }
    .panel {
      transition: none !important;
    }
  }
</style>
