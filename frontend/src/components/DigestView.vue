<template>
  <div ref="root" class="flex flex-col gap-4" data-digest>
    <section v-for="(s, i) in sections" :key="i" :data-digest-section="s.title">
      <SectionHead v-if="s.title">{{ s.title }} <span class="text-sm font-normal text-ink-gray-6">{{ s.items.length || '' }}</span></SectionHead>
      <Md v-if="s.intro" :text="s.intro" />
      <ul v-if="s.items.length" class="flex flex-col divide-y divide-outline-gray-1 rounded-5 border border-outline-gray-2">
        <li v-for="(it, j) in s.items" :key="j" class="flex flex-wrap items-start gap-2 px-3 py-2" data-digest-item :data-email="it.n || undefined" :aria-label="it.n ? `Email ${it.n}` : undefined">
          <Md class="min-w-0 flex-1 basis-[240px]" :text="it.text" />
          <Button v-for="(u, k) in it.gmail" :key="k" size="sm" icon-left="lucide-mail" label="Open in Gmail" data-open-gmail @click="open(u)" />
          <Button v-if="it.file" size="sm" variant="subtle" :label="filed[it.file] ? 'Filed · Open' : 'File it'" :loading="busy === it.file" data-file-mail @click="fileIt(it.file)" />
        </li>
      </ul>
    </section>
  </div>
</template>
<script setup>
import SectionHead from '@/components/ui/SectionHead.vue'
import { openRef } from '@/lib/pane'
// An email digest as headed lists: each section (Needs your attention, Waiting on others, Dates and deadlines, FYI from
// people, Company information, Left out) is a heading with its items, and each item's Gmail link is an "Open in Gmail" button.
import { computed, nextTick, onMounted, reactive, ref } from 'vue'
import { atNumber, land } from '@/lib/landing'
import { useRouter } from 'vue-router'
import { toast } from 'frappe-ui'
import { brainData } from '@/data/brain'
import { errorText } from '@/lib/api'
import { Button } from 'frappe-ui'
import Md from './Md.vue'

const props = defineProps({ text: { type: String, default: '' }, at: { type: String, default: '' } })
const GMAIL = /\[([^\]]*)\]\((https:\/\/mail\.google\.com\/[^)\s]+)\)|(https:\/\/mail\.google\.com\/[^\s)]+)/g
const FILE = /\[File it\]\(lifeos-file:([^)\s]+)\)/
function item(raw) {
  const gmail = []
  const file = (FILE.exec(raw) || [])[1] || ''
  const text = raw.replace(FILE, '').replace(GMAIL, (m, label, url, bare) => { gmail.push(url || bare); return label && !/^(open|gmail|link|open in gmail)$/i.test(label.trim()) ? label : '' })
    .replace(/\s*[·|–-]\s*$/, '').trim()
  return { text, gmail, file }
}
const sections = computed(() => {
  const out = []
  let cur = { title: '', intro: '', items: [] }
  let last = null
  for (const line of String(props.text || '').split('\n')) {
    const h = /^#{1,4}\s+(.*)$/.exec(line)
    if (h) {
      if (cur.title || cur.intro.trim() || cur.items.length) out.push(cur)
      cur = { title: h[1].trim(), intro: '', items: [] }
      last = null
      continue
    }
    const li = /^\s*(?:[-*+]|\d+[.)])\s+(.*)$/.exec(line)
    if (li && !/^\s{2,}/.test(line)) { last = li[1]; cur.items.push(last); continue }
    if (last !== null && line.trim()) { cur.items[cur.items.length - 1] += '\n' + line.trim(); continue }
    if (!cur.items.length) cur.intro += line + '\n'
  }
  if (cur.title || cur.intro.trim() || cur.items.length) out.push(cur)
  let n = 0 // an email's number, as the summary cites it ("Email 6"): the items outside Left out, in order
  return out.map((s) => ({ ...s, items: s.items.map((raw) => ({ ...item(raw), n: /left out/i.test(s.title) ? 0 : ++n })) }))
})
// a layer opened at an email (`#email=6`) lands on it
const root = ref(null)
onMounted(() => { const n = atNumber(props.at, 'email'); if (n) nextTick(() => land(root.value?.querySelector(`[data-email="${n}"]`))) })
// "File it": the owner says keep this thread. It becomes a Brain item (the same one when filed again) with a link back to Gmail.
const router = useRouter()
const filed = reactive({})
const busy = ref('')
async function fileIt(key) {
  if (filed[key]) return openRef('inbox:' + filed[key])
  const [account, ...rest] = key.split(':')
  busy.value = key
  try {
    const out = await brainData.mail.file({ thread_id: rest.join(':'), account })
    filed[key] = out.item
    toast.success(`Filed: ${out.title}`, { action: { label: 'Open', onClick: () => openRef('inbox:' + out.item) } })
  } catch (e) { toast.error(errorText(e)) } finally { busy.value = '' }
}
function open(u) { window.open(u, '_blank', 'noopener,noreferrer') }
</script>
