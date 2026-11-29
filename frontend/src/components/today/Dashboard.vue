<template>
  <div class="flex flex-col gap-4" data-dashboard :data-view="view" :data-mode="d?.mode">
    <template v-if="d">
      <!-- four cards: a number, what it is, and what it leads to. Two by two on a phone -->
      <div class="grid grid-cols-2 gap-3 md:gap-4" :class="d.cards.length === 3 ? 'md:grid-cols-3' : 'md:grid-cols-4'" data-dash-cards>
        <Stat v-for="c in d.cards" :key="c.key" tint :label="c.label" :value="c.value" :warn="c.tone === 'warn'" :open="c.open" class="min-w-0 !border-transparent max-md:!px-3 max-md:!py-2.5"
          data-dash-card :data-card="c.key" :data-open="c.open || undefined">
          <template v-if="c.parts.length || c.sub" #sub>
            <span v-if="c.parts.length" class="flex flex-wrap gap-x-2 text-sm">
              <Button v-for="p in c.parts" :key="p.text" class="relative !h-auto !px-0 !py-0 text-sm" :class="p.tone === 'warn' ? '!text-ink-amber-9' : p.tone === 'ok' ? '!text-ink-green-8' : '!text-ink-gray-6'" variant="ghost" :label="p.text"
                data-dash-part @click="openRef(p.open)" />
            </span>
            <template v-else>{{ c.sub }}</template>
          </template>
        </Stat>
      </div>

      <!-- two panels; they stack on a phone -->
      <div class="grid grid-cols-1 gap-3 md:gap-4" :class="d.panels.length === 2 && 'md:grid-cols-[minmax(0,1.4fr)_minmax(0,1fr)]'" data-dash-panels>
        <Card v-for="p in d.panels" :key="p.key" class="flex min-w-0 flex-col gap-1 !pb-2" data-dash-panel :data-panel="p.key">
          <SectionHead>{{ p.title }}</SectionHead>

          <!-- goals by area: each goal a bar -->
          <template v-if="p.kind === 'goals' && p.groups.length">
            <div v-for="g in p.groups" :key="g.area" class="flex flex-col" data-dash-group>
              <SectionHead class="pt-1" data-dash-group-head>{{ g.area }}</SectionHead>
              <Row v-for="r in g.rows" :key="r.ref" :pane="r.ref" :label="r.title" class="!block !py-1.5" data-dash-row :data-warn="r.tone === 'warn' || undefined">
                <div class="flex items-baseline justify-between gap-3"><span class="min-w-0 break-words text-base text-ink-gray-9"><span v-if="r.path" class="text-ink-gray-6" data-dash-path>{{ r.path }} › </span>{{ r.title }}</span>
                  <span class="shrink-0 text-sm tabular-nums" :class="r.tone === 'warn' ? 'text-ink-amber-9' : 'text-ink-gray-6'">{{ r.sub }}</span></div>
                <div v-if="r.also_in" class="text-sm text-ink-gray-6" data-dash-also>{{ r.also_in }}</div>
                <Progress v-if="r.percent != null" class="mt-1.5" size="sm" :value="r.percent" :class="r.tone === 'warn' ? '[&>div>div]:!bg-surface-amber-7' : '[&>div>div]:!bg-surface-blue-7'" />
              </Row>
            </div>
          </template>

          <template v-else-if="p.rows.length">
            <!-- issue 164: a waiting task to check on (Nudge, Got it, Take back), or a starred one waiting quietly -->
            <Row v-for="(r, i) in p.rows" :key="(r.ref || '') + i" :pane="r.kind ? null : r.ref" :label="r.title" class="!block !py-2" :class="r.kind === 'check' && 'my-1 rounded-8 border !border-outline-blue-1 bg-surface-blue-1 !px-3'" data-dash-row
              :data-accent="r.accent || undefined" :data-task="r.task || undefined" :data-check-row="r.kind === 'check' || undefined" :data-waiting-row="r.kind === 'waiting' || undefined">
              <div v-if="r.kind === 'check'" class="flex flex-wrap items-center gap-x-3 gap-y-2">
                <div class="min-w-0 flex-1 basis-56"><LinkButton class="relative text-base text-ink-gray-9" @click="openRef(r.ref)">{{ r.title }}</LinkButton>
                  <div class="text-sm text-ink-gray-6">{{ r.sub }}</div></div>
                <div class="relative flex shrink-0 gap-1.5">
                  <Button size="sm" variant="outline" label="Nudge" :aria-label="`Nudge: ${r.title}`" data-check-nudge @click="nudgeTask(r.task)" />
                  <Button size="sm" variant="outline" label="Got it" :aria-label="`Got it: ${r.title}`" data-check-got @click="gotIt(r)" />
                  <Button size="sm" variant="ghost" label="Take back" :aria-label="`Take back: ${r.title}`" data-check-back @click="takeBack(r)" />
                </div>
              </div>
              <div v-else-if="r.kind === 'waiting'" class="flex items-center gap-3 text-ink-gray-6">
                <Button class="relative shrink-0 text-ink-amber-9 [&_svg]:fill-current" size="sm" variant="ghost" icon="lucide-star" :label="`Remove the star: ${r.title}`" data-plate-star aria-pressed="true" @click="toggleStar(r)" />
                <span class="min-w-0 flex-1 break-words text-sm">{{ r.title }}</span><span class="shrink-0 text-sm tabular-nums">{{ r.sub }}</span>
              </div>
              <div v-else class="flex items-center gap-3">
                <Checkbox v-if="r.checkable" class="relative shrink-0" :model-value="false" :aria-label="`Mark done: ${r.title}`" data-plate-check @update:model-value="markDone(r)" />
                <span class="min-w-0 flex-1 break-words text-base" :class="r.accent ? 'text-ink-blue-8' : r.done ? 'text-ink-gray-6 line-through' : 'text-ink-gray-9'">{{ r.title }}
                  <span v-if="r.mark" class="ml-1.5 inline-block whitespace-nowrap rounded-full bg-surface-amber-1 px-2 py-px text-sm text-ink-amber-9" data-plate-mark>{{ r.mark }}</span></span>
                <Button v-if="r.checkable" class="relative shrink-0" :class="r.starred ? 'text-ink-amber-9 [&_svg]:fill-current' : 'text-ink-gray-5'" size="sm" variant="ghost" icon="lucide-star" :aria-pressed="!!r.starred"
                  :label="r.starred ? `Remove the star: ${r.title}` : `Star: ${r.title}`" data-plate-star @click="toggleStar(r)" />
                <span class="shrink-0 text-sm tabular-nums" :class="r.tone === 'warn' ? 'text-ink-amber-9' : r.accent ? 'text-ink-blue-8' : 'text-ink-gray-6'">{{ r.sub }}</span>
              </div>
              <Progress v-if="r.percent != null && ['weeks', 'cycles', 'months'].includes(p.kind)" class="mt-1.5" size="sm" :value="Math.min(r.percent, 100)"
                :class="r.accent ? '[&>div>div]:!bg-surface-blue-7' : ''" />
            </Row>
            <div v-if="p.more" class="pt-1"><Button class="!px-0 !text-ink-blue-8" variant="ghost" :label="`${p.more.n} more`" data-dash-more @click="openRef(p.more.open)" /></div>
          </template>

          <p v-else class="py-2 text-sm text-ink-gray-6" data-dash-empty>Nothing here yet.</p>

        </Card>
      </div>

      <!-- Week only: what the Brain did, every number a door -->
      <Card v-if="d.brain_line" class="flex flex-wrap items-center gap-x-1 gap-y-1 !py-3 text-base text-ink-gray-7" data-brain-line>
        <b class="mr-1 text-ink-gray-9">The Brain this week</b>
        <template v-for="(p, i) in d.brain_line.parts" :key="p.open">
          <span v-if="i" class="text-ink-gray-5" aria-hidden="true">·</span>
          <Button class="!h-auto !px-1 !py-0 !text-base !text-ink-gray-7" variant="ghost" :label="p.text" data-brain-part @click="openRef(p.open)" />
        </template>
      </Card>
    </template>
    <div v-else class="flex flex-col gap-3"><div class="grid grid-cols-2 gap-3 md:grid-cols-4"><Skeleton v-for="n in 4" :key="n" class="h-24 w-full" /></div><Skeleton class="h-48 w-full" /></div>
  </div>
</template>
<script setup>
import SectionHead from '@/components/ui/SectionHead.vue'
// The dashboard of a Today view (issue 123): four cards and two panels in a mode (Overview, or Goals), and on Week Overview one line about the Brain. One request (`dashboard.get`) loads a view. Every card, row and
// count opens in the side pane (a record, or `list:<kind>` for what a count counts); nothing here takes the person away from the page. With goals switched off the server sends
// the cards of the mode asked for (Overview or Goals), so this component draws whatever it is given.
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Button, Checkbox, Progress, Skeleton, toast } from 'frappe-ui'
import Card from '@/components/ui/Card.vue'
import Stat from '@/components/ui/Stat.vue'
import Row from '@/components/ui/Row.vue'
import LinkButton from '@/components/ui/LinkButton.vue'
import { todayData } from '@/data/today'
import { errorText, tryCall } from '@/lib/api'
import { store } from '@/lib/store'
import { onRecordChanged, openRef, recordChanged } from '@/lib/pane'
import { UNDO_MS } from '@/lib/someday'
import { nudge } from '@/lib/handoff'

const props = defineProps({ view: String, mode: { type: String, default: 'overview' } })
const emit = defineEmits(['loaded'])
const route = useRoute()
const router = useRouter()
const d = ref(null)
let seq = 0
async function load() {
  const mine = ++seq
  const res = await tryCall(() => todayData.dashboard.get({ view: props.view, mode: props.mode, date: route.query.date || undefined, space: store.space }))
  if (res && mine === seq) { d.value = res; store.goalsMode = res.goals; emit('loaded', res) }
}
watch(() => [props.view, props.mode, route.query.date, store.space], load)
onRecordChanged(load)
onMounted(load)

// a plate row's checkbox marks the task Done in place; Undo puts it back
async function markDone(r) {
  try {
    await todayData.tasks.set_status({ task: r.task, status: 'Done' })
  } catch (e) {
    toast.error(errorText(e))
    return load()
  }
  recordChanged(`task:${r.task}`)
  toast.success(`Done: ${r.title}`, { duration: UNDO_MS, action: { label: 'Undo', onClick: async () => { await tryCall(() => todayData.tasks.set_status({ task: r.task, status: 'Open' })); recordChanged(`task:${r.task}`) } } })
}
// a star is the person's own mark; starred tasks come first
async function toggleStar(r) {
  if (await tryCall(() => todayData.tasks.star({ task: r.task, on: !r.starred }))) recordChanged(`task:${r.task}`)
}
// the check row: Got it (Done), Take back (To do), Nudge (the hand-off draft)
async function gotIt(r) {
  if (await tryCall(() => todayData.tasks.set_status({ task: r.task, status: 'Done' }), 'Got it.')) recordChanged(`task:${r.task}`)
}
async function takeBack(r) {
  if (await tryCall(() => todayData.tasks.take_back({ task: r.task }), 'Back on your plate.')) recordChanged(`task:${r.task}`)
}
const nudgeTask = (task) => nudge(task)
defineExpose({ reload: load, data: computed(() => d.value) })
</script>
