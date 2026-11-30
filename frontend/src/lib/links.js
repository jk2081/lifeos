// What is connected to a record, for its Related tab (issue 172): records that link to it with [[Title]], records tied to it by a field, chats about it and
// connections added by hand, newest first. `hide` names what the pane's other tabs already show (a kind such as 'Task', or a reason such as 'sub-note').
import { api } from './api'

export const withoutHidden = (rows, hide = []) => (rows || []).filter((r) => !hide.includes(r.kind) && !hide.includes(r.why))

export async function loadBacklinks(doctype, name, hide = []) {
  try {
    return withoutHidden(await api('links.backlinks', { doctype, name }), hide)
  } catch (e) {
    return []
  }
}

// the rows grouped by kind, the group with the newest row first
export function groupByKind(rows) {
  const groups = []
  for (const r of rows) {
    let g = groups.find((x) => x.kind === r.kind)
    if (!g) groups.push((g = { kind: r.kind, rows: [] }))
    g.rows.push(r)
  }
  return groups
}
