/**
 * What's New — the public log of what has changed on the site.
 *
 * The entries live in whats-new.json so that scripts/whats_new.py can write
 * them. Do not edit entries here. To add one between monthly updates:
 *
 *   python scripts/whats_new.py add --scope site --kind new \
 *     --title "..." --summary "..." --href /path/ --publish
 *
 * Two audiences read the same list: `site` is the encyclopedia as a whole,
 * and a study slug (today only `castle-dale`) is that One Place Study.
 * An entry can belong to both.
 */
import raw from './whats-new.json';

export type WhatsNewKind = 'new' | 'expanded' | 'updated' | 'corrected';

export interface WhatsNewEntry {
  id: string;
  /** The day the change went live, YYYY-MM-DD. */
  date: string;
  /** The monthly edition it was announced in, YYYY-MM. */
  edition: string;
  scopes: string[];
  kind: WhatsNewKind;
  title: string;
  summary: string;
  href: string;
}

export interface WhatsNewEdition {
  id: string;
  label: string;
  published: string;
  covers: string;
}

export const KIND_LABEL: Record<WhatsNewKind, string> = {
  new: 'New',
  expanded: 'Expanded',
  updated: 'Updated',
  corrected: 'Corrected',
};

const data = raw as { updated: string; editions: WhatsNewEdition[]; entries: WhatsNewEntry[] };

/** The day the list was last brought up to date. */
export const WHATS_NEW_UPDATED = data.updated;
export const EDITIONS = [...data.editions].sort((a, b) => b.id.localeCompare(a.id));

const newestFirst = (a: WhatsNewEntry, b: WhatsNewEntry) =>
  b.date.localeCompare(a.date) || a.title.localeCompare(b.title);

/** Entries for one scope (`site`, or a study slug), newest first. */
export function whatsNew(scope: string, limit?: number): WhatsNewEntry[] {
  const list = data.entries.filter((e) => e.scopes.includes(scope)).sort(newestFirst);
  return limit ? list.slice(0, limit) : list;
}

/** Entries for one scope, grouped by monthly edition, newest edition first. */
export function whatsNewByEdition(scope: string) {
  const all = whatsNew(scope);
  return EDITIONS.map((ed) => ({ edition: ed, entries: all.filter((e) => e.edition === ed.id) })).filter(
    (g) => g.entries.length > 0,
  );
}

/** "6 December 2026" from "2026-12-06". */
export function longDate(iso: string): string {
  return new Date(iso + 'T12:00:00Z').toLocaleDateString('en-GB', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
    timeZone: 'UTC',
  });
}

/** "6 Dec." from "2026-12-06". */
export function shortDate(iso: string): string {
  return new Date(iso + 'T12:00:00Z').toLocaleDateString('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' });
}
