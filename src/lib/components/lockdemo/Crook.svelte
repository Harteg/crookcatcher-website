<script lang="ts">
  /** 0: concentrating on the PIN, 1: startled, 2: leaning in. The cartoon stands in for the intruder. */
  export let pose = 0;
  $: p = pose % 3;
  $: tilt = [-4, 3, 8][p];
  $: zoom = [1, 1.04, 1.22][p];
</script>

<!-- A selfie taken from below, the way a phone in someone's hand sees them -->
<svg viewBox="0 0 120 150" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
  <rect width="120" height="150" fill="#16262b" />
  <circle cx="18" cy="26" r="13" fill="#f2c46b" opacity=".28" />
  <circle cx="102" cy="44" r="9" fill="#f2c46b" opacity=".2" />
  <circle cx="96" cy="14" r="5" fill="#8fd6ff" opacity=".25" />
  <g transform="rotate({tilt} 60 90) translate(60 90) scale({zoom}) translate(-60 -90)">
    <!-- striped jumper -->
    <path d="M4 160c2-30 22-40 56-40s54 10 56 40z" fill="#e9ece6" />
    <path d="M9 139c12-6 90-6 102 0l3 9c-16-5-92-5-108 0z" fill="#20282b" />
    <path d="M24 127c18-5 54-5 72 0l8 5c-18-5-70-5-88 0z" fill="#20282b" />
    <path d="M46 104h28v16c-6 7-22 7-28 0z" fill="#c98d68" />
    <!-- head and ears -->
    <circle cx="27" cy="78" r="8" fill="#d99b74" />
    <circle cx="93" cy="78" r="8" fill="#d99b74" />
    <path d="M28 66c0-26 64-26 64 0v18c0 22-14 34-32 34S28 106 28 84z" fill="#e5a880" />
    <!-- stubble -->
    <path d="M30 90c6 6 14 3 30 3s24 3 30-3c-2 17-14 28-30 28S32 107 30 90z" fill="#8a6a58" opacity=".45" />
    <!-- mask -->
    <path d="M27 68c10-7 22-4 33 0 11-4 23-7 33 0 1 12-5 20-15 20-8 0-12-7-18-7s-10 7-18 7c-10 0-16-8-15-20z" fill="#1c2326" />
    {#if p === 1}
      <circle cx="44" cy="76" r="7.5" fill="#fff" /><circle cx="76" cy="76" r="7.5" fill="#fff" />
      <circle cx="44" cy="77" r="2.6" fill="#111" /><circle cx="76" cy="77" r="2.6" fill="#111" />
      <ellipse cx="60" cy="105" rx="5" ry="6.5" fill="#5a2622" />
    {:else}
      <path d="M36 76a8 6 0 0 1 16 0 8 5 0 0 1-16 0zM68 76a8 6 0 0 1 16 0 8 5 0 0 1-16 0z" fill="#fff" />
      <circle cx="45" cy="78" r="2.8" fill="#111" /><circle cx="75" cy="78" r="2.8" fill="#111" />
      <path d="M50 104q10 {p === 0 ? 4 : -4} 20 0" stroke="#5a2622" stroke-width="3" fill="none" stroke-linecap="round" />
      {#if p === 0}<path d="M63 106q5 8 8-1z" fill="#e0706c" />{/if}
    {/if}
    <path d="M56 88q4 7 9 2" stroke="#b9774f" stroke-width="2.5" fill="none" stroke-linecap="round" />
    <!-- beanie -->
    <path d="M27 58c0-46 66-46 66 0z" fill="#2c3a40" />
    <rect x="23" y="51" width="74" height="13" rx="6.5" fill="#3b4c53" />
  </g>
</svg>

<style>
  svg {
    display: block;
    width: 100%;
    height: 100%;
  }
</style>
