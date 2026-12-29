<script lang="ts">
  import { onDestroy, onMount } from 'svelte';
  import { fade, fly } from 'svelte/transition';
  import { page } from '$app/stores';
  import { LOCALE_META, type Locale } from '$lib/i18n';
  import { trackEvent } from '$lib/play-store';
  import Crook from './Crook.svelte';
  import Map from './Map.svelte';

  /**
   * What CrookCatcher does, played on a phone: wrong PIN, photo, email. The phone is only an animation.
   * The switches change what it plays: flipping one restarts it with that feature in it.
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

  type Step = 'lock' | 'wrong' | 'photo' | 'fake' | 'tap' | 'message' | 'alarm' | 'mail';

  const DURATION: Record<Step, number> = {
    lock: 2400,
    wrong: 1100,
    photo: 2300,
    fake: 2800,
    tap: 2600,
    message: 3200,
    alarm: 3000,
    mail: 5800
  };
  const PLAYS = 2; // then it rests on the email, so it doesn't keep pulling at the reader

  let fakeHome = false;
  let showMessage = false;
  let alarm = false;
  let message = t.messages[0];

  let step: Step = 'lock';
  let round = 1;
  let started = false;
  let still = false; // the visitor's device asks for no animations

  let pin = '';
  let pressed = ''; // the key that lights up
  let tapped = -1; // the app that is pressed on the fake home screen
  let clock = '';
  let date = '';
  let demoEl: HTMLElement;
  let phoneEl: HTMLElement;

  $: caption = {
    lock: t.lock,
    wrong: t.wrong,
    photo: t.photo,
    fake: t.fakeHint,
    tap: t.tapHint,
    message: t.messageHint,
    alarm: t.alarmHint,
    mail: t.mail
  }[step];
  // What the phone shows after the wrong PIN stays on screen until the animation starts over
  $: reacting = !['lock', 'wrong', 'photo'].includes(step);
  $: screen = reacting && fakeHome ? 'fake' : reacting && showMessage ? 'message' : 'lock';

  // --- The animation ---
  let timers: ReturnType<typeof setTimeout>[] = [];
  const later = (fn: () => void, ms: number) => timers.push(setTimeout(fn, ms));

  function steps(): Step[] {
    return [
      'lock',
      'wrong',
      'photo',
      ...(fakeHome ? (['fake', 'tap'] as const) : []),
      ...(showMessage ? (['message'] as const) : []),
      ...(alarm ? (['alarm'] as const) : []),
      'mail'
    ];
  }

  function show(next: Step) {
    timers.forEach(clearTimeout);
    timers = [];
    stopSiren();
    step = next;
    pressed = '';
    tapped = -1;

    if (next === 'lock') {
      pin = '';
      '1254'.split('').forEach((d, i) => {
        later(() => ((pressed = d), (pin += d)), 700 + i * 330);
        later(() => (pressed = ''), 880 + i * 330);
      });
    }
    if (next === 'photo') shoot();
    if (next === 'tap') {
      [2, 0].forEach((app, i) => {
        later(() => ((tapped = app), shoot()), 200 + i * 1200);
        later(() => (tapped = -1), 450 + i * 1200);
      });
    }
    if (next === 'alarm') startSiren();

    const list = steps();
    const following = list[list.indexOf(next) + 1];
    if (following) later(() => show(following), DURATION[next]);
    else if (round < PLAYS) later(() => (round++, show('lock')), DURATION[next]);
  }

  /** Without animations, the phone goes straight to what the switch does. */
  function restart(from: Step) {
    started = true;
    round = 1;
    if (still) {
      timers.forEach(clearTimeout);
      stopSiren();
      step = from === 'lock' ? 'mail' : from;
    } else show(from);
  }

  /** The ring around the front camera spins while a photo is taken. */
  let shooting = false;
  let shootTimer: ReturnType<typeof setTimeout>;
  function shoot() {
    clearTimeout(shootTimer);
    shooting = true;
    shootTimer = setTimeout(() => (shooting = false), step === 'tap' ? 900 : 1500);
  }

  // --- Alarm: a quiet two-tone siren, made in the browser so there is no sound file to load ---
  let audio: AudioContext | null = null;
  let mayPlaySound = false; // only once, right after the visitor switched the alarm on

  function startSiren() {
    if (!mayPlaySound) return;
    mayPlaySound = false;
    try {
      audio = new AudioContext();
      const osc = audio.createOscillator();
      const gain = audio.createGain();
      osc.type = 'square';
      gain.gain.value = 0.06;
      for (let i = 0; i < 8; i++) osc.frequency.setValueAtTime(i % 2 ? 660 : 880, audio.currentTime + i * 0.45);
      osc.connect(gain).connect(audio.destination);
      osc.start();
    } catch {
      // No sound available: the pulsing edge still shows the alarm.
    }
  }

  function stopSiren() {
    audio?.close();
    audio = null;
  }

  // --- The switches ---
  function switched(name: 'fake_home' | 'message' | 'alarm', on: boolean) {
    // The app doesn't allow both at once either (config_message_conflict_message).
    if (on && name === 'fake_home') showMessage = false;
    if (on && name === 'message') fakeHome = false;
    if (on) trackEvent('lock_demo', name);
    mayPlaySound = on && name === 'alarm';
    restart(still && on ? ({ fake_home: 'fake', message: 'message', alarm: 'alarm' } as const)[name] : 'lock');
    // On phones the switches are below the phone: bring it back into view
    if (phoneEl.getBoundingClientRect().top < 64) {
      demoEl.scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'start' });
    }
  }

  /** Picking or typing a message shows it straight away. */
  function setMessage(text: string) {
    message = text;
    restart('message');
  }

  const onHide = () => document.hidden && stopSiren();

  onMount(() => {
    still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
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
        if (!e.isIntersecting) return;
        seen.disconnect();
        if (!started) restart('lock');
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
    timers.forEach(clearTimeout);
    clearTimeout(shootTimer);
    stopSiren();
  });
</script>

<svelte:document on:visibilitychange={onHide} />

<div class="demo" bind:this={demoEl}>
  <div class="device">
    <p class="narrator">{caption}</p>

    <div class="phone" class:siren={step === 'alarm'} bind:this={phoneEl} aria-hidden="true">
      <div class="screen">
        {#if screen === 'lock'}
          <div class="lock">
            <div class="when">
              <strong>{clock || '10:35'}</strong>
              <span>{date || ' '}</span>
            </div>
            <div class="entry" class:shake={step === 'wrong'}>
              <p>{step === 'lock' ? t.enterPin : t.wrongPin}</p>
              <div class="dots" class:wrong={step !== 'lock'} dir="ltr">
                {#each [0, 1, 2, 3] as i}<i class:on={i < pin.length}></i>{/each}
              </div>
            </div>
            <div class="pad" dir="ltr">
              {#each ['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0'] as d}
                <span class:key={d} class:pressed={d && pressed === d}>{d}</span>
              {/each}
              <span><span class="material-icons">backspace</span></span>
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
                <div class="app" class:tapped={tapped === i}>
                  <span class="app-icon" style="background:{color}"><span class="material-icons">{icon}</span></span>
                  {t.apps[i]}
                </div>
              {/each}
            </div>
          </div>
        {/if}
      </div>

      <div class="camera" class:shooting>
        <svg viewBox="0 0 40 40"><circle cx="20" cy="20" r="17" pathLength="100" /></svg>
      </div>
    </div>

    {#if step === 'photo'}
      <div class="snap" aria-hidden="true" in:fly={{ y: -50, duration: 400, delay: 1000 }} out:fade={{ duration: 150 }}>
        <Crook pose={1} />
      </div>
    {/if}
    {#if step === 'mail'}
      <div class="toast" in:fly={{ y: -12, duration: 400 }} out:fade={{ duration: 200 }}>
        <div class="mail-head">
          <span class="avatar"><span class="material-icons">mail</span></span>
          <span>{t.inbox}</span>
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
  </div>

  <div class="settings">
    <h3>{t.moreTitle}</h3>
    <div class="row static-row">
      <span><b>{t.always}</b></span>
      <span class="tag">{t.free}</span>
    </div>
    <label class="row">
      <span><b>{t.fakeTitle}</b><small>{t.fakeText}</small></span>
      <span class="tag pro">{t.pro}</span>
      <input type="checkbox" role="switch" bind:checked={fakeHome} on:change={() => switched('fake_home', fakeHome)} />
    </label>
    <label class="row">
      <span><b>{t.messageTitle}</b><small>{t.messageText}</small></span>
      <span class="tag pro">{t.pro}</span>
      <input type="checkbox" role="switch" bind:checked={showMessage} on:change={() => switched('message', showMessage)} />
    </label>
    {#if showMessage}
      <div class="message-edit">
        <input
          type="text"
          maxlength="60"
          value={message}
          on:input={(e) => setMessage(e.currentTarget.value)}
          aria-label={t.messageLabel}
        />
        <div class="presets">
          {#each t.messages as m}<button class:on={message === m} on:click={() => setMessage(m)}>{m}</button>{/each}
        </div>
      </div>
    {/if}
    <label class="row">
      <span><b>{t.alarmTitle}</b><small>{t.alarmText}</small></span>
      <span class="tag pro">{t.pro}</span>
      <input type="checkbox" role="switch" bind:checked={alarm} on:change={() => switched('alarm', alarm)} />
    </label>
  </div>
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

  .pad > span {
    display: flex;
    align-items: center;
    justify-content: center;
    height: var(--key);
    padding: 0;
    border-radius: 50%;
    font-size: min(4.6cqh, 28px);
    transition: background 0.15s, border-radius 0.15s;
  }

  .pad > .key {
    background: rgba(255, 255, 255, 0.13);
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

  .app {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    padding: 0;
    font-size: 12px;
    transition: transform 0.15s;
  }

  .app.tapped {
    transform: scale(0.86);
    filter: brightness(1.35);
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

  .device {
    position: relative;
  }

  .pad > .pressed {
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

  /* Always room for two lines, so the phone doesn't jump when the text changes */
  .narrator {
    display: flex;
    align-items: flex-end;
    justify-content: center;
    min-height: 2.7rem;
    margin-bottom: 10px;
    font-size: 1rem;
    line-height: 1.35;
    text-align: center;
    text-wrap: balance;
  }

  /* The small phone leaves out the clock, so the PIN and the email are on screen before scrolling */
  @media (max-width: 1199px) {
    .demo {
      width: min(340px, 100%);
      margin: 0 auto;
      scroll-margin-top: 72px;
    }

    .phone {
      width: min(320px, 86vw);
      height: 400px;
      aspect-ratio: auto;
    }

    .lock .when {
      display: none;
    }

    .lock {
      padding-top: 50px;
    }

    .entry {
      margin-top: 0;
      font-size: 16px;
    }

    .pad {
      --key: 56px;
    }

    .home {
      padding-top: 46px;
    }

    .apps {
      gap: 14px 4px;
      margin-top: 18px;
    }

    .app-icon {
      width: 50px;
    }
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

  /* ---- Wide screens: phone and switches next to each other ---- */
  @media (min-width: 1200px) {
    .demo {
      display: grid;
      grid-template-columns: 300px 340px;
      gap: 36px;
      align-items: start;
    }

    .settings {
      padding-top: 5.4rem;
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
  }
</style>
