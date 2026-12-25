import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);
// The address bar sliding away on phones must not restart the scroll animations.
ScrollTrigger.config({ ignoreMobileResize: true });
const mm = gsap.matchMedia();

mm.add({ move: '(prefers-reduced-motion: no-preference)', wide: '(min-width: 761px)' }, (ctx) => {
  const { move, wide } = ctx.conditions as { move: boolean; wide: boolean };
  if (!move) return;
  const scrub = (trigger: string | Element, start: string, end: string) => ({ trigger, start, end, scrub: .6 });

  // Headings: the lead-in drifts in, then the keyword rises from behind its own baseline.
  gsap.utils.toArray<HTMLElement>('h2 .key > span').forEach((key) => {
    const h = key.closest('h2')!;
    const tl = gsap.timeline({ scrollTrigger: { trigger: h, start: 'top 84%' } });
    tl.from(h.querySelector('em'), { x: -28, opacity: 0, duration: .8, ease: 'power3.out' })
      .from(key, { yPercent: 108, duration: 1.1, ease: 'expo.out' }, .12);
  });

  // Work: the finished video slides out from behind the raw one and turns to face you.
  gsap.utils.toArray<HTMLElement>('#work .pair').forEach((pair) => {
    const [raw, done] = pair.querySelectorAll<HTMLElement>('.phone');
    gsap.timeline({ scrollTrigger: scrub(pair, 'top 92%', 'top 28%') })
      .from(raw, { rotationY: 26, rotationZ: -4, transformPerspective: 1100, ease: 'none' }, 0)
      .from(done, { xPercent: -52, rotationY: -48, scale: .84, transformPerspective: 1100, ease: 'none' }, 0);
  });
  gsap.from('#film .word', { yPercent: 46, ease: 'none', scrollTrigger: scrub('#film', 'top bottom', 'center center') });
  gsap.from('#film > img', { yPercent: 30, ease: 'none', scrollTrigger: scrub('#film', 'top bottom', 'center center') });

  // The sample phone turns to face you.
  gsap.from('#player .reel', { rotationY: -30, rotationX: 8, transformPerspective: 1300, ease: 'none', scrollTrigger: scrub('#player', 'top bottom', 'top 22%') });

  // Services: each line slides in like a clip dropped on a timeline.
  gsap.utils.toArray<HTMLElement>('#services li').forEach((li, i) =>
    gsap.from(li, { xPercent: wide ? 14 + (i % 3) * 9 : 10, opacity: .12, ease: 'none', scrollTrigger: scrub(li, 'top 98%', 'top 66%') }));

  // One panel splits into two halves while the figure rises between them.
  gsap.timeline({ scrollTrigger: scrub('#manage .halves', 'top 95%', wide ? 'top 30%' : 'top 58%') })
    .from('#manage .edit', { xPercent: 50, scale: .8, ease: 'none' }, 0)
    .from('#manage .run', { xPercent: -50, scale: .8, ease: 'none' }, 0)
    .from('#manage .halves > img', { y: 130, ease: 'none' }, 0);

  // About: figure and words move at different speeds, so she sits in front.
  gsap.fromTo('#about h2', { y: wide ? 90 : 30 }, { y: wide ? -50 : -10, ease: 'none', scrollTrigger: scrub('#about', 'top bottom', 'bottom top') });

  // Covers fan open.
  gsap.from('#reels li', { rotationY: wide ? 38 : 20, y: 70, transformPerspective: 1200, transformOrigin: '0% 50%', stagger: .07, ease: 'none', scrollTrigger: scrub('#reels ul', 'top 98%', 'top 42%') });

  gsap.from('#waitlist .wrap > img', { y: 110, ease: 'none', scrollTrigger: scrub('#waitlist', 'top 80%', 'top 10%') });
});

// Three.js is a separate download, fetched once the page itself is ready.
const saveData = (navigator as Navigator & { connection?: { saveData?: boolean } }).connection?.saveData;
if (!saveData && matchMedia('(prefers-reduced-motion: no-preference)').matches) {
  const start = async () => {
    const { silk } = await import('./silk');
    silk(document.querySelector<HTMLElement>('#top')!, { dark: '#dfc5ba', mid: '#f2dfd7', light: '#fdf6f2', orb: true });
    silk(document.querySelector<HTMLElement>('#about')!, { dark: '#2c0d25', mid: '#56234a', light: '#a45c90' });
  };
  if (document.readyState === 'complete') start(); else addEventListener('load', start, { once: true });
}
