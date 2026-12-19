import { defineConfig } from 'astro/config';
import icon from 'astro-icon';
import sitemap from '@astrojs/sitemap';

export default defineConfig({
  site: 'https://hindsightonline.co.za',
  output: 'static',
  integrations: [
    // Phosphor is the single icon family for this project (skill 3.C).
    icon({ include: { ph: ['*'] } }),
    // Writes /sitemap-index.xml and /sitemap-0.xml at build time.
    // `serialize` keeps the URLs byte-identical to the canonical tags: the
    // build emits directories, so every path but the root carries a trailing
    // slash and the sitemap must agree or Search Console reports duplicates.
    sitemap({
      serialize(item) {
        const priority = new URL(item.url).pathname === '/' ? 1.0 : 0.8;
        return { ...item, changefreq: 'monthly', priority };
      },
    }),
  ],
  build: {
    format: 'directory',
  },
  trailingSlash: 'ignore',
});
