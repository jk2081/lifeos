// Land on one row the way a search lands on its match (issue 168): scroll it into view and tint it, the tint fading after about 3 s.
// The row says it is the one with data-landed while it is tinted (the acceptance checks look for that).
const TINT = ['bg-surface-blue-2']
export function land(el) {
  if (!el) return
  el.scrollIntoView?.({ block: 'center', behavior: 'instant' })
  el.classList.add('transition-colors', 'duration-1000', ...TINT)
  el.setAttribute('data-landed', '')
  setTimeout(() => { el.classList.remove(...TINT); el.removeAttribute('data-landed') }, 3000)
}
// "line=3" or "email=6" in a layer's `at`: the number, or 0
export const atNumber = (at, key) => Number(new RegExp(`(?:^|&)${key}=(\\d+)`).exec(at || '')?.[1] || 0)
