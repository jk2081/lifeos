<template>
  <section v-if="list.length || tab" data-related>
    <SectionHead v-if="!tab">Linked records</SectionHead>
    <Card flush>
      <template v-for="g in groups" :key="g.kind">
        <div class="px-4 pb-1 pt-3 text-sm text-ink-gray-6" data-related-group :data-kind="g.kind">{{ g.kind }}</div>
        <Row v-for="r in g.rows" :key="r.doctype + r.name" :pane="refOfRoute(r.route)" :label="r.title" data-related-row @click="!refOfRoute(r.route) && openRoute(r.route)">
          <div class="min-w-0 flex-1">
            <div class="break-words text-base-medium text-ink-gray-9">{{ r.title }}</div>
            <div class="text-sm text-ink-gray-6">{{ r.why }}</div>
          </div>
        </Row>
      </template>
      <EmptyState v-if="tab && !list.length" line="Nothing is connected yet. Emails, meetings, documents and chats about this show here, and you can link something by hand." />
      <div v-if="tab && canLink" class="px-4 py-3"><Button size="sm" variant="ghost" icon-left="lucide-plus" label="Link something" data-related-add @click="adding = true" /></div>
    </Card>
    <Dialog v-model:open="adding" title="Link something" size="md" data-related-dialog>
      <div class="flex flex-col gap-2">
        <TextInput v-model="q" type="search" placeholder="Search notes, tasks, people, documents, chats and goals..." aria-label="Search for a record to link" data-related-search @update:model-value="search" />
        <div class="flex max-h-72 flex-col overflow-y-auto">
          <Row v-for="c in found" :key="c.doctype + c.name" bare class="flex items-baseline gap-2 py-2" data-related-pick @click="link(c)">
            <span class="min-w-0 flex-1 break-words text-base text-ink-gray-9">{{ c.title }}</span><span class="flex-none text-sm text-ink-gray-6">{{ c.kind }}</span>
          </Row>
          <p v-if="q && !found.length" class="py-2 text-sm text-ink-gray-6">Nothing matches.</p>
        </div>
      </div>
    </Dialog>
  </section>
</template>
<script setup>
// What is connected to a record. On a page it loads its own rows and hides when there are none. In a pane's Related tab (`tab`) it is given the rows, loaded with the
// pane so the tab can show their count, groups them by kind, says so when there are none and ends with + Link something. `hide` is what the pane's other tabs show.
import { computed, onMounted, ref, watch } from 'vue'
import { Button, Dialog, TextInput, toast } from 'frappe-ui'
import Card from './ui/Card.vue'
import Row from './ui/Row.vue'
import SectionHead from './ui/SectionHead.vue'
import EmptyState from '@/components/ui/EmptyState.vue'
import { tryCall } from '@/lib/api'
import { itemData } from '@/data/item'
import { groupByKind, loadBacklinks, withoutHidden } from '@/lib/links'
import { canWrite, store } from '@/lib/store'
import { openRoute, refOfRoute } from '@/lib/pane'

const props = defineProps({ doctype: String, name: String, reload: { type: Number, default: 0 }, items: { type: Array, default: null }, tab: Boolean, hide: { type: Array, default: () => [] } })
const emit = defineEmits(['changed'])
const rows = ref([])
const added = ref(null)
const adding = ref(false)
const q = ref('')
const found = ref([])
const list = computed(() => added.value || props.items || rows.value)
const groups = computed(() => groupByKind(list.value))
const canLink = computed(() => canWrite())
async function load() {
  added.value = null
  if (!props.name || props.items) return
  rows.value = await loadBacklinks(props.doctype, props.name, props.hide)
}
let timer
function search() {
  clearTimeout(timer)
  timer = setTimeout(async () => {
    const text = q.value.trim()
    found.value = text ? ((await tryCall(() => itemData.links.suggest({ space: store.space, text }))) || []).filter((c) => !(c.doctype === props.doctype && c.name === props.name)) : []
  }, 250)
}
async function link(c) {
  const res = await tryCall(() => itemData.links.add({ doctype: props.doctype, name: props.name, to_doctype: c.doctype, to_name: c.name }))
  if (!res) return
  added.value = withoutHidden(res, props.hide)
  adding.value = false
  q.value = ''
  found.value = []
  toast.success(`Linked ${c.title}`)
  emit('changed', added.value)
}
onMounted(load)
watch(() => [props.name, props.reload], load)
watch(() => props.items, () => { added.value = null })
</script>
