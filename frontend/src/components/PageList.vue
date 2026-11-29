<template>
  <section data-your-pages>
    <SectionHead :count="pages.length">
      {{ heading }}
      <template v-if="writable" #action><Button size="sm" variant="subtle" icon-left="lucide-plus" label="New page" :loading="making" data-new-page @click="make" /></template>
    </SectionHead>
    <Card flush class="!px-4">
      <Row v-for="p in pages" :key="p.name" :pane="'note:' + p.name" :label="p.title" class="!items-center" data-your-page :data-name="p.name">
        <span class="lucide-pilcrow size-4 flex-none text-ink-gray-6" aria-hidden="true" />
        <div class="min-w-0 flex-1"><div class="break-words text-base-medium text-ink-gray-9">{{ p.title }}</div>
          <div class="text-sm text-ink-gray-6">{{ p.from_chat ? 'from Chat, ' + short(p.modified) : 'edited ' + ago(p.modified) }}</div></div>
        <Badge class="flex-none" size="sm" :label="p.visibility === 'Everyone' ? 'Everyone' : p.visibility" data-page-visibility />
      </Row>
      <EmptyState v-if="loaded && !pages.length" :line="empty" />
    </Card>
  </section>
</template>
<script setup>
// Your pages filed under a goal, an area or a person (issue 173): newest first, each with who sees it, and + New page, which opens a blank page already
// filed under the subject (and under its area).
import { computed, onMounted, ref, watch } from 'vue'
import { Badge, Button } from 'frappe-ui'
import Card from '@/components/ui/Card.vue'
import Row from '@/components/ui/Row.vue'
import SectionHead from '@/components/ui/SectionHead.vue'
import EmptyState from '@/components/ui/EmptyState.vue'
import { tryCall } from '@/lib/api'
import { itemData } from '@/data/item'
import { short } from '@/lib/dates'
import { openRef } from '@/lib/pane'
import { canWrite, store } from '@/lib/store'

// "10 min ago", "3 h ago", or the day once it is older than two days
function ago(s) {
  const mins = Math.max(0, Math.round((Date.now() - new Date(String(s).replace(' ', 'T')).getTime()) / 60000))
  return mins < 60 ? `${Math.max(1, mins)} min ago` : mins < 1440 ? `${Math.round(mins / 60)} h ago` : mins < 2880 ? 'yesterday' : short(String(s).slice(0, 10))
}
const FIELD = { 'Life Goal': 'goal', 'Life Person': 'person', 'Life Area': 'area' }
const props = defineProps({ doctype: String, name: String, space: String, area: { type: String, default: null }, heading: { type: String, default: 'Your pages' }, about: { type: String, default: 'this' } })
const emit = defineEmits(['count'])
const pages = ref([])
const loaded = ref(false)
const making = ref(false)
const writable = computed(() => canWrite() && !store.isAgent)
const empty = computed(() => `Pages you write about ${props.about} will appear here. + New page starts one.`)
async function load() {
  pages.value = (await tryCall(() => itemData.library.pages_of({ doctype: props.doctype, name: props.name }))) || []
  loaded.value = true
  emit('count', pages.value.length)
}
async function make() {
  making.value = true
  const res = await tryCall(() => itemData.library.save({ space: props.space || store.space, title: 'Untitled page', content_md: '', [FIELD[props.doctype]]: props.name,
    ...(props.doctype !== 'Life Area' && props.area ? { area: props.area } : {}) }))
  making.value = false
  if (!res) return
  await load()
  openRef('note:' + res.name)
}
onMounted(load)
watch(() => [props.doctype, props.name], load)
defineExpose({ load })
</script>
