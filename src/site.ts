export const site = {
  name: 'Editor Umaima',
  title: 'Editor Umaima: faceless Reels',
  description: 'I edit faceless Reels and manage Instagram pages for coaches, creators and real estate.',
  email: 'editorumaima@gmail.com',
  instagram: 'https://www.instagram.com/editor.umaima/',
  dm: 'https://ig.me/m/editor.umaima',
  portfolioId: '1umG9Qf82pp1yHIcZ3_wcfLLZ16n-S-u5',
};

export const mailto = (subject: string, body: string) =>
  `mailto:${site.email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
