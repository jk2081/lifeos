<template>
  <section data-goal-people>
    <Card flush class="!px-4">
      <Row v-for="p in people" :key="p.name" :pane="'person:' + p.name" :label="p.title" class="!items-center" data-goal-person :data-name="p.name" :data-pinned="p.pinned ? 1 : 0">
        <Avatar size="md" :label="p.title" class="flex-none" />
        <div class="min-w-0 flex-1"><div class="break-words text-base-medium text-ink-gray-9">{{ p.title }}</div>
          <div class="text-sm text-ink-gray-6">{{ p.kind === 'Organisation' && p.total ? 'Organisation · ' + p.line : p.line }}</div></div>
        <Button v-if="writable" class="relative flex-none" size="sm" variant="ghost" :icon-left="p.pinned ? 'lucide-star' : undefined" :label="p.pinned ? '★ pinned' : '☆ pin'" :aria-label="(p.pinned ? 'Unpin ' : 'Pin ') + p.title"
          :class="p.pinned ? '!text-ink-amber-9' : ''" data-goal-pin @click="p.pinned ? unpin(p) : pin(p)" />
        <span v-else-if="p.pinned" class="flex-none text-sm text-ink-amber-9">★ pinned</span>
      </Row>
      <EmptyState v-if="loaded && !people.length" line="Nobody yet. People appear here from this goal's tasks, hand-offs, pages, meetings and the emails filed to it. Pin someone to add them now." />
    </Card>
    <div v-if="writable" class="mt-3" data-goal-pin-someone>
      <Pick :model-value="null" :options="options" placeholder="Pin someone" :clearable="false" @update:model-value="(v) => v && pinPerson(v)" />
    </div>
    <p class="mt-3 text-sm text-ink-gray-6">Nobody is tagged by hand except a pin. People appear here from the goal's tasks, hand-offs, pages, meetings and the emails filed to it, and leave when those do.</p>
  </section>
</template>
<script setup>
// A goal's People (issue 173): worked out from what is linked to the goal, most involved first, each with what links them. Pin adds someone by hand who has
// nothing linked yet; ★ shows it, and un-pin removes it. Nothing else is tagged by hand.
import { computed, onMounted, ref, watch } from 'vue'
import { Avatar, Button } from 'frappe-ui'
import Card from '@/components/ui/Card.vue'
import Row from '@/components/ui/Row.vue'
import EmptyState from '@/components/ui/EmptyState.vue'
import Pick from '@/components/Pick.vue'
import { tryCall } from '@/lib/api'
import { itemData } from '@/data/item'

const props = defineProps({ goal: String, space: String, writable: Boolean })
const emit = defineEmits(['count'])
const people = ref([])
const loaded = ref(false)
const everyone = ref([])
const options = computed(() => everyone.value.filter((p) => !people.value.some((x) => x.name === p.name)).map((p) => ({ value: p.name, label: p.title })))
function set(rows) { people.value = rows; emit('count', rows.length) }
async function load() {
  const rows = await tryCall(() => itemData.goals.people({ goal: props.goal }))
  if (rows) set(rows)
  loaded.value = true
}
async function loadOptions() {
  const res = await tryCall(() => itemData.people.options({ space: props.space }))
  everyone.value = (res?.rows || []).map((p) => ({ name: p.value, title: p.label }))
}
async function pin(p) { await pinPerson(p.name) }
async function pinPerson(person) { const rows = await tryCall(() => itemData.goals.pin_person({ goal: props.goal, person })); if (rows) set(rows) }
async function unpin(p) { const rows = await tryCall(() => itemData.goals.unpin_person({ goal: props.goal, person: p.name })); if (rows) set(rows) }
onMounted(() => { load(); if (props.writable) loadOptions() })
watch(() => props.goal, load)
</script>
