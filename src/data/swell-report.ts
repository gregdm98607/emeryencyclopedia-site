// The Swell Report: web editions of the monthly letter (W-CCO-822, ruling
// chat-cmo-eec-swell-report-growth-1000-20261222).
//
// An edition with live: false is NOT built, listed or added to the sitemap. Flip it to true
// only after the Chairman has approved the words of that edition.
// To preview held editions locally: set SWELL_PREVIEW=1 before `npm run build` or `npm run dev`.

export interface SwellEdition {
  slug: string; // YYYY-MM, the URL segment
  label: string; // "January 2027"
  title: string;
  description: string;
  live: boolean;
}

const EDITIONS: SwellEdition[] = [
  {
    slug: '2027-01',
    label: 'January 2027',
    title: 'The store at Ferron that kept getting robbed',
    description:
      'The first Swell Report: three break-ins at the Ferron store, why Price and Moab records can be filed under Emery County, and what is new on the site.',
    live: false,
  },
];

const preview = process.env.SWELL_PREVIEW === '1';

/** Newest first. */
export const publishedEditions = EDITIONS.filter((e) => e.live || preview).sort((a, b) =>
  b.slug.localeCompare(a.slug),
);
