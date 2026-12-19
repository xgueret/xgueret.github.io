import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';
import mdx from '@astrojs/mdx';
import sitemap from '@astrojs/sitemap';

export default defineConfig({
  site: 'https://xgueret.github.io',
  trailingSlash: 'always',
  redirects: {
    '/posts': '/blog/',
    '/posts/[...slug]': '/blog/[...slug]',
    '/en/posts': '/en/blog/',
    '/en/posts/[...slug]': '/en/blog/[...slug]',
    '/about': '/#tp-about',
    '/cv': '/#tp-cv',
    '/contact': '/#tp-contact',
    '/training': '/',
    '/en/about': '/en/#tp-about',
    '/en/cv': '/en/#tp-cv',
    '/en/contact': '/en/#tp-contact',
    '/en/training': '/en/',
    // The Komodo article went live under its first slug before its retitling.
    '/blog/gitops_sans_kubernetes_komodo': '/blog/gitops_docker_komodo/',
    '/en/blog/gitops_sans_kubernetes_komodo': '/en/blog/gitops_docker_komodo/',
    // Legacy French URLs from the Hugo site and the first Astro builds, with the
    // successor validated by the owner (mission 2026-12-08-legacy-routes, D-TABLE).
    '/categories/devops/page/1': '/categories/devops/',
    '/categories/intelligence-artificielle': '/categories/intelligence artificielle/',
    '/categories/intelligence-artificielle/page/1': '/categories/intelligence artificielle/',
    '/categories/page/1': '/categories/',
    '/categories/page/2': '/categories/',
    '/categories/projets-personnels': '/categories/projets personnels/',
    '/categories/projets-personnels/page/1': '/categories/projets personnels/',
    '/categories/tutorial': '/categories/tutoriels/',
    '/categories/tutoriels/page/1': '/categories/tutoriels/',
    '/category/github': '/categories/github/',
    '/category/github/page/1': '/categories/github/',
    '/category/tutorial': '/categories/tutoriels/',
    '/category/tutorial/page/1': '/categories/tutoriels/',
    '/fr': '/',
    '/fr/about': '/#tp-about',
    '/fr/categories': '/categories/',
    '/fr/categories/devops': '/categories/devops/',
    '/fr/categories/github': '/categories/github/',
    '/fr/categories/intelligence artificielle': '/categories/intelligence artificielle/',
    '/fr/categories/projets personnels': '/categories/projets personnels/',
    '/fr/categories/tutorial': '/categories/tutoriels/',
    '/fr/categories/tutoriels': '/categories/tutoriels/',
    '/fr/contact': '/#tp-contact',
    '/fr/cv': '/#tp-cv',
    '/fr/page/1': '/',
    '/fr/posts': '/blog/',
    '/fr/posts/2': '/blog/',
    '/fr/posts/ansible_bash_autocompletion': '/blog/ansible_bash_autocompletion/',
    '/fr/posts/cv_converter': '/blog/cv_converter/',
    '/fr/posts/email_analysis_assistant': '/blog/email_analysis_assistant/',
    '/fr/posts/homelab': '/blog/homelab/',
    '/fr/posts/localcompute': '/blog/laptop_bootstrap/',
    '/fr/posts/managerepo': '/blog/managerepo/',
    '/fr/posts/portainer': '/blog/portainer/',
    '/fr/posts/pre_commit_hook': '/blog/pre_commit_hook/',
    '/fr/posts/vscode_continue_ollama': '/blog/vscode_continue_ollama/',
    '/fr/projects': '/projects/',
    '/posts/2': '/blog/',
    '/posts/3': '/blog/',
    '/posts/localcompute': '/blog/laptop_bootstrap/',
    '/posts/mail_analyze': '/blog/email_analysis_assistant/',
    '/posts/managerepo.en-copy': '/blog/managerepo/',
    '/posts/page/1': '/blog/',
    '/posts/page/2': '/blog/',
  },
  vite: {
    plugins: [tailwindcss()],
    optimizeDeps: {
      // three and lenis are reachable only through the home page's dynamic
      // import, so Vite's startup scan cannot see them. It discovers them on
      // the first visit instead, re-optimizes, and bumps the `?v=` hash the
      // open tab is still asking for — the dep 504s, the dynamic import
      // rejects, and the page silently degrades to the static one. Naming
      // them here pre-bundles them at boot, before any tab exists.
      include: ['three', 'lenis'],
    },
  },
  integrations: [
    mdx(),
    sitemap({
      i18n: {
        defaultLocale: 'fr',
        locales: {
          fr: 'fr',
          en: 'en',
        },
      },
    }),
  ],
  i18n: {
    defaultLocale: 'fr',
    locales: ['fr', 'en'],
    routing: {
      prefixDefaultLocale: false,
      redirectToDefaultLocale: false,
    },
  },
  markdown: {
    shikiConfig: {
      // Both themes ship as CSS variables on every token; `global.css` picks
      // one from `data-theme`. A single theme left code unreadable on paper.
      themes: { dark: 'github-dark', light: 'github-light' },
      defaultColor: false,
    },
  },
});
