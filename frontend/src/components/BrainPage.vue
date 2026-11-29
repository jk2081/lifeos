<template>
  <Card v-if="page" data-brain-page :data-author="author">
    <div class="mb-2 flex flex-wrap items-center gap-x-2 gap-y-1 text-sm text-ink-gray-6" data-brain-tag>
      <Badge size="sm" :label="author === 'you' ? 'Your page' : 'Kept by the Brain'" />
      <span v-if="author !== 'you'">updated {{ short(page.on) || 'earlier' }} from {{ page.n_sources }} {{ page.n_sources === 1 ? 'record' : 'records' }}</span>
      <span v-if="page.stale" data-brain-stale>· something new since</span>
    </div>
    <p class="whitespace-pre-line break-words text-base leading-6 text-ink-gray-9" data-brain-text>
      <template v-for="(part, i) in parts" :key="i"><Button v-if="part.n" class="mx-0.5 !h-auto !px-1 !py-0 text-sm font-medium !text-ink-blue-8" variant="ghost" :aria-label="`Source ${part.n}`" data-brain-chip @click="openSource(part.n)">{{ part.n }}</Button><template v-else>{{ part.text }}</template></template>
    </p>
    <div v-if="page.sources?.length" class="mt-3 flex flex-wrap gap-1.5" data-brain-sources>
      <Button v-for="s in page.sources" :key="s.n" size="sm" variant="subtle" :label="`${s.n} · ${s.title || s.kind}`" data-brain-source @click="openSource(s.n)" />
    </div>
    <div v-if="author !== 'you' && writable" class="mt-3"><Button size="sm" variant="ghost" icon-left="lucide-pencil-line" label="Correct this" data-brain-correct @click="asking = true" /></div>
    <Dialog v-model:open="asking" title="Correct this" size="md" data-brain-correct-dialog>
      <div>
        <p class="mb-2 text-sm text-ink-gray-6">Say what is wrong. It is kept as a note on this page, and the Brain writes the page again on its next pass. If the record underneath is wrong, fix that record.</p>
        <textarea v-model="text" class="min-h-24 w-full rounded-5 border border-outline-gray-2 bg-surface-base p-2 text-base text-ink-gray-9" aria-label="What is wrong" data-brain-correct-text />
      </div>
      <template #actions>
        <div class="flex justify-end"><Button variant="solid" label="Add note" :disabled="!text.trim()" :loading="saving" data-brain-correct-save @click="send" /></div>
      </template>
    </Dialog>
  </Card>
</template>
<script setup>
// The Brain's page on a person, organisation, area or goal (issue 172): read-only, with the records it was written from as chips that open in the Drawer.
// One component for every author: `author` is "brain" (the tag says so, and Correct this is offered) or "you" (your own page, the next issue).
import { computed, onMounted, ref, watch } from 'vue'
import { Badge, Button, Dialog, toast } from 'frappe-ui'
import Card from '@/components/ui/Card.vue'
import { tryCall } from '@/lib/api'
import { itemData } from '@/data/item'
import { canWrite } from '@/lib/store'
import { short } from '@/lib/dates'
import { openRef } from '@/lib/pane'

const props = defineProps({ doctype: String, name: String, author: { type: String, default: 'brain' } })
const emit = defineEmits(['loaded'])
const page = ref(null)
const asking = ref(false)
const text = ref('')
const saving = ref(false)
const writable = computed(() => canWrite())
const parts = computed(() => (page.value?.md || '').split(/(\[\d+\])/).filter(Boolean).map((t) => (/^\[\d+\]$/.test(t) ? { n: Number(t.slice(1, -1)) } : { text: t })))

async function load() {
  page.value = await tryCall(() => itemData.pages.brain({ doctype: props.doctype, name: props.name }))
  emit('loaded', page.value)
}
function openSource(n) {
  const s = (page.value.sources || []).find((x) => x.n === n)
  if (!s) return
  if (s.ref) openRef(s.ref)
  else if (s.url) window.open(s.url, '_blank', 'noopener')
}
async function send() {
  saving.value = true
  const res = await tryCall(() => itemData.pages.correct({ doctype: props.doctype, name: props.name, text: text.value }))
  saving.value = false
  if (!res) return
  asking.value = false
  text.value = ''
  toast.success('Noted. The Brain will write this page again on its next pass.')
  await load()
}
onMounted(load)
watch(() => [props.doctype, props.name], load)
</script>
