/**
 * The firm's own facts, in one place.
 *
 * Search engines and social crawlers read the same details that the Contact
 * page and Footer show a person. Keeping both off this module means the NAP
 * (name, address, phone) can never drift between the visible page and the
 * structured data, which is the usual reason a local-business listing stops
 * matching its own website.
 */

export const SITE = {
  name: 'Hindsight Online',
  /** As registered at CIPC. Source: Hindsight Consulting Group profile, 2026-11-09. */
  legalName: 'Hindsight Online (Pty) Ltd',
  registrationNumber: '2024/816376/07',
  /** The group the firm belongs to. Public pages name it, never shareholdings. */
  parentGroup: 'Hindsight Consulting Group',
  url: 'https://hindsightonline.co.za',
  /** Falls back into every page's og:image and twitter:image. 1200x630. */
  ogImage: '/images/og-hindsight-online.jpg',
  ogImageAlt:
    'The Hindsight Online logo beside the words: Accounting, tax and compliance, handled. For South African SMEs, Randburg, since 2017.',
  logo: '/images/logo-online.png',
  locale: 'en_ZA',
  founded: '2017',
  description:
    'Cloud-based accounting, tax and business administration for South African SMEs. Registered, compliant, and run from Sandton.',
} as const;

export const CONTACT = {
  email: 'accounts@hindsightonline.co.za',
  /** E.164 for machines. The pages print the local 010 500 8919 form. */
  phone: '+27105008919',
  phoneDisplay: '010 500 8919',
} as const;

export const ADDRESS = {
  // As the group records it (Hindsight Consulting group profile and platform
  // brand config). Shared with Hindsight Consulting and SightHost.
  street: 'Block F, Saint Andrews Office Park, 0B Meadowbrook Lane',
  suburb: 'Epsom Downs, Bryanston',
  locality: 'Sandton',
  region: 'Gauteng',
  postalCode: '2192',
  country: 'ZA',
  /** Matches the pin in the Contact page map embed. */
  latitude: -26.040611,
  longitude: 28.013413,
} as const;

export const SOCIAL = [
  'https://www.linkedin.com/company/hindsight-consulting-pty-ltd/',
  'https://facebook.com/hindsightconsulting',
  'https://instagram.com/hindsightconsulting',
] as const;

/** Mirrors the table on the Contact page. */
export const OPENING_HOURS = [
  {
    days: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
    opens: '08:00',
    closes: '17:00',
  },
  { days: ['Saturday'], opens: '09:00', closes: '13:00' },
] as const;

/** Labels for the breadcrumb trail, keyed by URL path. */
export const PAGE_TITLES: Record<string, string> = {
  '/products': 'Products',
  '/applications': 'Applications',
  '/pricing': 'Pricing',
  '/contact': 'Contact',
  '/privacy': 'Privacy Policy',
  '/terms': 'Terms of Use',
  '/terms-of-business': 'Terms of Business',
  '/cookie-policy': 'Cookie Policy',
  '/paia-manual': 'PAIA Manual',
};

/** One line, for legal pages and anywhere the full address is printed. */
export const ADDRESS_LINE = `${ADDRESS.street}, ${ADDRESS.suburb}, ${ADDRESS.postalCode}`;

/**
 * Facts the legal pages (privacy, terms, cookies, PAIA manual) print. One
 * place, so a change of officer or date updates every document together.
 */
export const LEGAL = {
  /**
   * Under POPIA s1 and PAIA s1 the information officer of a private body is
   * its head (the director) unless the role is delegated in writing.
   */
  informationOfficer: 'Dineo Rametsi',
  informationOfficerTitle: 'Director and Information Officer',
  email: CONTACT.email,
  lastUpdated: '19 December 2026',
  version: '1.0',
} as const;
