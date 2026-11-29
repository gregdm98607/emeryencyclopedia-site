/**
 * Castle Dale, 1890 — four interactive 3-D reconstructions of the townsite.
 *
 * Part of the Castle Dale One Place Study. The models themselves are
 * self-contained HTML files in /public/maps/castle-dale-1890/ (copies of the
 * originals in the Castle_Dale_OPS project folder — edit there, re-copy here).
 * Each is shown inside a site viewer page at /studies/castle-dale/1890/<slug>/.
 *
 * The four are a 2 × 2 set: two rendering styles (photographic, simulation)
 * each produced with two AI models from the same source maps.
 */

export type ReconstructionStyle = 'photographic' | 'simulation';

export interface Reconstruction {
  /** URL slug; also the file name under /public/maps/castle-dale-1890/. */
  slug: string;
  /** Roman plate number, I–IV. */
  plate: string;
  style: ReconstructionStyle;
  /** AI model the reconstruction was built with. */
  model: string;
  /** Short title for the plate card. */
  title: string;
  /** One-paragraph description of what makes this version distinct. */
  description: string;
  /** Things to try inside the model. */
  highlights: string[];
  /** Approximate file weight, shown so readers on slow links know. */
  weight: string;
  /** Experimental plates sit beside the main set and are labelled as such. */
  experimental?: boolean;
  /** Lead sentence and paragraphs shown at the top of the viewer page. */
  introLead?: string;
  intro?: string[];
}

export const RECONSTRUCTIONS: Reconstruction[] = [
  {
    slug: 'photo-claude',
    plate: 'I',
    style: 'photographic',
    model: 'Claude Opus 5.5',
    title: 'The Valley at Four O’Clock',
    description:
      'A naturalistic landscape set on present-day USGS terrain, with Cottonwood Creek’s cottonwoods, lucerne and stubble fields, and the bench rising above town. Drawn on M. J. Shelton’s townsite survey of 28 December 1880.',
    highlights: [
      'Drag the light slider through an afternoon of 20 September 1890',
      'Jump to preset views — Public Square, the bench, the Wasatch Plateau',
      'Overlay the 1880 plat’s blocks and lots',
      'Switch on land patents by decade, 1883–1920, and click a parcel',
    ],
    weight: '1.3 MB',
  },
  {
    slug: 'photo-chatgpt',
    plate: 'II',
    style: 'photographic',
    model: 'ChatGPT-6 Sol',
    title: 'An Evidence-Graded Landscape',
    description:
      'A soft, naturalistic rendering in which every labeled landmark is graded — documented from a record, or approximate. A reconstruction that shows its work.',
    highlights: [
      'Click a landmark to read its evidence and grade',
      'Switch between bird’s-eye, plan, and street-level views',
      'Watch wagons move along the roads',
      'Switch on land patents by decade, 1883–1920, and click a parcel',
    ],
    weight: '200 KB',
  },
  {
    slug: 'sim-claude',
    plate: 'III',
    style: 'simulation',
    model: 'Claude Opus 5.5',
    title: 'The Townsite in Full Color',
    description:
      'A bright, model-railroad version of the town: log cabins, plastered adobe, rock and brick houses color-keyed by material, with the settlers’ dugouts, the log bridge, and the courthouse lot picked out.',
    highlights: [
      'Toggle the 1880 plat block numbers',
      'Highlight the creek and irrigation ditches',
      'Set the camera to orbit the town',
      'Switch on land patents by decade, 1883–1920, and click a parcel',
    ],
    weight: '200 KB',
  },
  {
    slug: 'sim-chatgpt',
    plate: 'IV',
    style: 'simulation',
    model: 'ChatGPT-6 Sol',
    title: 'A Tabletop Town Model',
    description:
      'A diorama on a tilted board, with every original block numbered and field notes explaining what is documented and what is interpretive. Buildings from later decades are deliberately left out.',
    highlights: [
      'Turn, tilt, and zoom with the camera sliders',
      'Show 1917 Sanborn footprints as dashed “later clues”',
      'Click a building, street, or waterway to inspect it',
      'Switch on land patents by decade, 1883–1920, and click a parcel',
    ],
    weight: '140 KB',
  },
];

/**
 * Experimental plates: posted beside the main set, never in place of one.
 * Plate I-B sits next to Plate I (ruling chat-cdops-plate1-fable-post-20261128).
 */
export const EXPERIMENTAL: Reconstruction[] = [
  {
    slug: 'photo-claude-fable52',
    plate: 'I-B',
    style: 'photographic',
    model: 'Claude Fable 5.2',
    title: 'The Valley at Four O\u2019Clock, Second Reading',
    description:
      'The same afternoon of 20 September 1890, rebuilt from scratch by a newer AI model from the same terrain, plat and land records as Plate I. It sizes the town\u2019s blocks from the 1880 survey\u2019s tie to Section 34, prints the plat\u2019s own lettering, and grades every labelled place as on the plat, from a record, or approximate. Put it beside Plate I and see where two readings of the same evidence agree, and where they part.',
    highlights: [
      'Drag the light slider and watch the sun\u2019s height and bearing printed beneath it',
      'Turn on the plat to see Shelton\u2019s 1880 lettering: Public Block, Academy, Courthouse, School',
      'Open the Places tab: each landmark says how sure we are of it',
      'Switch on land patents by decade, 1883\u20131920, and click a parcel',
    ],
    weight: '1.3 MB',
    experimental: true,
    introLead: 'An experiment, and labelled as one.',
    intro: [
      'This plate was built in November 2026 by Claude Fable 5.2, working only from the evidence behind Plate I: present-day USGS terrain, M. J. Shelton\u2019s townsite survey of 28 December 1880 as traced in 1975, and the 171 federal land patents of 1883\u20131920. It is not a photograph and not a survey. It is one careful reading of the records, offered so you can compare it with another.',
      'Where the two plates differ, the difference is the point. This version makes the blocks slightly larger (32 rods from street to street, worked out from the plat\u2019s tie to the center of Section 34), so the town comes out about one percent wider. It leaves the Public Block empty, because no 1890 building there is documented in the sources it read. It sets the clock to railroad time, so its sun runs about seventeen minutes behind Plate I\u2019s at the same setting. Its houses are drawn on the platted lots but stand for no particular family; its fields are a model, not a map of who farmed where.',
      'Tell us what you see. If you know where a house stood, or have a photograph of the town before 1910, write to us through the Contact page.',
    ],
  },
];

/** Every plate in reading order: Plate I-B sits directly after Plate I. */
export const ALL_PLATES: Reconstruction[] = [
  ...RECONSTRUCTIONS.slice(0, 1),
  ...EXPERIMENTAL,
  ...RECONSTRUCTIONS.slice(1),
];

export const STYLE_LABEL: Record<ReconstructionStyle, string> = {
  photographic: 'Photographic',
  simulation: 'Simulation',
};

export const STYLE_BLURB: Record<ReconstructionStyle, string> = {
  photographic: 'Terrain, light, and vegetation rendered as a landscape painter might have seen them.',
  simulation: 'A legible, toy-like model built for reading the town plan at a glance.',
};

/** The source maps all four reconstructions were built from. */
export const SOURCE_MAPS = [
  { title: 'Castle Dale townsite plat', date: 'Surveyed 1880', note: 'M. J. Shelton — street grid, block and lot numbers' },
  { title: 'Sanborn fire insurance map', date: '1917', note: 'Building footprints and materials a generation later' },
  { title: 'USGS topographic map', date: 'ca. 1990', note: 'Terrain, the creek shelf, and the bench above town' },
  { title: 'Architectural reconnaissance survey', date: '1986–87', note: 'Surviving historic houses and their construction' },
];

export const getReconstruction = (slug: string) => ALL_PLATES.find((r) => r.slug === slug);
