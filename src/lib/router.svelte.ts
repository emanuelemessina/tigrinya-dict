/** Minimal hash router: #/?q=..&m=.. | #/w/<id> | #/about */

export type Route =
  | { name: 'search'; q: string }
  | { name: 'entry'; id: number }
  | { name: 'about' };

function parse(hash: string): Route {
  const h = hash.replace(/^#/, '') || '/';
  const [path, qs = ''] = h.split('?');
  const m = path.match(/^\/w\/(\d+)$/);
  if (m) return { name: 'entry', id: Number(m[1]) };
  if (path === '/about') return { name: 'about' };
  return { name: 'search', q: new URLSearchParams(qs).get('q') ?? '' };
}

let current = $state<Route>(parse(location.hash));
window.addEventListener('hashchange', () => (current = parse(location.hash)));

export const router = {
  get route() {
    return current;
  },
};

export const searchHref = (q: string) => (q ? `#/?q=${encodeURIComponent(q)}` : '#/');
export const entryHref = (id: number) => `#/w/${id}`;

/** Update the query in the URL without adding a history entry for every keystroke. */
export function replaceQuery(q: string) {
  history.replaceState(history.state, '', searchHref(q));
}
