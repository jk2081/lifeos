<template>
  <div class="flex min-h-0 flex-1 flex-col" data-review-tasks>
    <div class="page-body !gap-4 md:max-h-[calc(100vh-300px)] md:overflow-y-auto" data-review-tasks-body>
      <div class="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h2 class="text-xl-semibold text-ink-gray-9">Your commitments</h2>
          <p class="text-sm text-ink-gray-6">What left your plate this week, then the tasks nobody has touched for a while.</p>
        </div>
        <Stat v-if="s" class="w-64 max-md:w-full !border-0 !bg-transparent !p-0" label="Left to decide" :value="s.left" :sub="`${s.decided} decided in this review`" data-left-to-clear :data-n="s.left" />
      </div>
      <section v-if="p" class="flex flex-col gap-2" data-left-your-plate>
        <div class="flex flex-wrap items-baseline gap-x-3 gap-y-1">
          <SectionHead>Left your plate · {{ p.out.n }}</SectionHead>
          <span class="text-sm text-ink-gray-6">this period · <CountLink :count="p.in" data-door="review-plate-in" /> came in, <CountLink :count="p.out" /> went out</span>
          <RouterLink class="ml-auto text-base text-ink-blue-8 hover:underline focus-visible:focus-ring" :to="p.outbox" data-open-outbox>Open the Outbox</RouterLink>
        </div>
        <div class="grid grid-cols-2 gap-3 md:grid-cols-4">
          <Stat v-for="x in p.piles" :key="x.pile" :label="x.pile" :sub="x.line" :data-plate-pile="x.pile">
            <CountLink :count="x" :count-key="'plate-' + x.pile" :data-door="'review-plate-' + x.pile" />
          </Stat>
        </div>
      </section>
      <!-- issue 164: waiting on others, starred first, one tap each: Still waiting, Nudge, Got it, Drop -->
      <section class="flex flex-col gap-2" data-waiting-on-others>
        <div>
          <div class="text-xs uppercase tracking-wide text-ink-gray-6">Step 1 · Waiting</div>
          <SectionHead>Waiting on others<template v-if="w"> · <span class="tabular-nums" data-waiting-total>{{ w.total }}</span></template></SectionHead>
          <p class="-mt-1 text-sm text-ink-gray-6">One tap each. Nudge drafts a message for you to send.</p>
        </div>
        <Card v-if="w && w.rows.length" flush>
          <Row bare v-for="t in w.rows" :key="t.name" class="flex flex-col gap-1.5 px-4 py-3" data-waiting-task :data-task="t.name" :data-past="t.past ? '' : undefined" :data-starred="t.starred || undefined">
            <div class="flex items-start gap-2">
              <Button class="-ml-1.5 shrink-0" :class="t.starred ? 'text-ink-amber-9 [&_svg]:fill-current' : 'text-ink-gray-5'" size="sm" variant="ghost" icon="lucide-star" :aria-pressed="!!t.starred"
                :label="t.starred ? `Remove the star: ${t.title}` : `Star: ${t.title}`" :disabled="r.readOnly" data-waiting-star @click="star(t)" />
              <div class="min-w-0 flex-1">
                <RouterLink class="break-words text-base-medium text-ink-gray-9 hover:underline focus-visible:focus-ring" :to="{ query: { ...route.query, open: 'task:' + t.name } }">{{ t.title }}</RouterLink>
                <div class="text-sm text-ink-gray-6">{{ t.who }} · asked {{ short(t.since) }}<template v-if="t.check_by"> · <span :class="t.past ? 'text-ink-amber-9' : ''" data-check-by>{{ t.past ? 'due' : 'check' }} {{ short(t.check_by) }}</span></template></div>
              </div>
            </div>
            <div class="flex flex-wrap gap-1.5 pl-7" role="group" :aria-label="`What to do with ${t.title}`">
              <Button size="sm" variant="outline" label="Still waiting" :disabled="r.readOnly || busy === t.name" data-waiting-still @click="change(t, 'still')" />
              <Button size="sm" variant="outline" label="Nudge" :disabled="r.readOnly || busy === t.name" data-waiting-nudge @click="nudge(t)" />
              <Button size="sm" variant="outline" label="Got it" :disabled="r.readOnly || busy === t.name" data-waiting-done @click="change(t, 'done')" />
              <Button size="sm" variant="outline" label="Drop" :disabled="r.readOnly || busy === t.name" data-waiting-drop @click="change(t, 'not_needed')" />
            </div>
          </Row>
        </Card>
        <Card v-else-if="w"><EmptyState line="Nothing is waiting on anyone. What you ask of others, or hand off, waits here until it is done." /></Card>
        <Skeleton v-else class="h-16 w-full" />
        <div v-if="w && w.closed.length" class="mt-2 flex flex-col gap-1.5" data-closed-by-itself>
          <h4 class="text-sm-medium text-ink-gray-7">Closed by itself this week · {{ w.closed.length }}</h4>
          <Card flush>
            <Row bare v-for="c in w.closed" :key="c.name" class="flex flex-wrap items-center gap-x-3 gap-y-2 px-4 py-2.5" data-closed-task :data-task="c.name">
              <div class="min-w-0 flex-1 basis-60 break-words text-base text-ink-gray-9">{{ c.title }}<span class="text-sm text-ink-gray-6"> · done {{ c.completed_on }}</span></div>
              <Button label="Change" :disabled="r.readOnly || busy === c.name" data-closed-change @click="reopen(c)" />
            </Row>
          </Card>
        </div>
      </section>
      <!-- issue 164: what you were copied on this week: no task unless you make one -->
      <section class="flex flex-col gap-2" data-copied-on>
        <div>
          <div class="text-xs uppercase tracking-wide text-ink-gray-6">Step 2 · Copied on</div>
          <SectionHead>Copied on this week<template v-if="c"> · <span class="tabular-nums" data-copied-total>{{ c.total }}</span></template></SectionHead>
          <p class="-mt-1 text-sm text-ink-gray-6">Not yours. Skim, and make anything that matters a task.</p>
        </div>
        <Card v-if="c && c.groups.length" flush>
          <div v-for="g in shownGroups" :key="g.key" class="flex flex-col gap-1 border-b border-outline-gray-1 px-4 py-3 last:border-b-0" data-copied-group :data-group="g.name">
            <div class="flex items-baseline justify-between gap-3"><span class="text-base-medium text-ink-gray-9">{{ g.name }}</span><span class="shrink-0 text-sm text-ink-gray-6" data-copied-count>{{ g.count }} {{ g.count === 1 ? 'thread' : 'threads' }}</span></div>
            <ul class="flex flex-col gap-1">
              <li v-for="l in g.lines" :key="l.link" class="flex flex-wrap items-baseline gap-x-3 gap-y-0.5 text-base text-ink-gray-9" data-copied-line :data-link="l.link">
                <span class="min-w-0 break-words">{{ l.what }}</span>
                <RouterLink v-if="l.task" class="text-sm text-ink-gray-6 hover:underline" :to="{ query: { ...route.query, open: 'task:' + l.task } }" data-copied-made>Task made</RouterLink>
                <Button v-else size="sm" variant="ghost" class="!px-1 !text-ink-blue-8" label="Make a task" :disabled="r.readOnly || busy === l.link" :aria-label="`Make a task: ${l.what}`" data-copied-make @click="makeTask(l)" />
              </li>
            </ul>
          </div>
          <div v-if="hidden" class="flex items-center justify-between px-4 py-3 text-base text-ink-gray-9"><span>{{ hidden }} more</span>
            <Button size="sm" variant="ghost" label="show" data-copied-more @click="showAll = true" /></div>
        </Card>
        <Card v-else-if="c"><EmptyState line="Nothing this week. Threads you were only copied on show here, so nothing slips by, and none of them is a task unless you make it one." /></Card>
        <Skeleton v-else class="h-16 w-full" />
      </section>
      <section class="flex flex-col gap-2" data-stale-tasks>
        <SectionHead>Stale tasks</SectionHead>
        <Card v-if="s && s.tasks.length" flush>
          <Row bare v-for="t in s.tasks" :key="t.name" class="flex flex-wrap items-center gap-x-3 gap-y-2 px-4 py-3" data-stale-task :data-task="t.name">
            <div class="min-w-0 flex-1 basis-60">
              <RouterLink class="break-words text-base-medium text-ink-gray-9 hover:underline focus-visible:focus-ring" :to="{ query: { ...route.query, open: 'task:' + t.name } }">{{ t.title }}</RouterLink>
              <div class="text-sm text-ink-gray-6">{{ [t.area_name, t.status === 'Waiting' ? 'waiting' + (t.waiting_on ? ' on ' + t.waiting_on : '') : '', `untouched ${t.age} days`].filter(Boolean).join(' · ') }}</div>
            </div>
            <div class="flex gap-2" role="group" :aria-label="`What to do with ${t.title}`">
              <Button v-for="b in BUTTONS" :key="b.decision" :label="b.label" :disabled="r.readOnly || busy === t.name" :data-stale-decision="b.decision" @click="settle(t, b.decision)" />
            </div>
          </Row>
        </Card>
        <Card v-else-if="s"><EmptyState line="No stale tasks. Open tasks nobody has touched for a month show here, each with Keep, Someday and Drop." /></Card>
        <Skeleton v-else class="h-24 w-full" />
      </section>
    </div>
    <ReviewFooter back label="Next: Goals" :disabled="!r.head.done.tasks" :line="line" @back="emit('go', 'library')" @next="emit('go', 'goals')" />
  </div>
</template>
<script setup>
import Row from '@/components/ui/Row.vue'
import Stat from '@/components/ui/Stat.vue'
import SectionHead from '@/components/ui/SectionHead.vue'
// Tab 2, Tasks: Left your plate (the Outbox for the period, read only), Waiting on others (issue 118), then one list of the stale tasks, each with Keep,
// Someday and Drop (issue 72). Next: Goals opens once no stale task is left to decide.
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { Button, Skeleton } from 'frappe-ui'
import Card from '@/components/ui/Card.vue'
import CountLink from '@/components/ui/CountLink.vue'
import EmptyState from '@/components/ui/EmptyState.vue'
import ReviewFooter from '@/components/review/ReviewFooter.vue'
import { useReview } from '@/lib/review'
import { nudge as nudgeTask } from '@/lib/handoff'
import { itemData } from '@/data/item'
import { tryCall } from '@/lib/api'
import { short } from '@/lib/dates'

const emit = defineEmits(['go'])
const r = useReview()
const s = ref(null)
const p = ref(null)
const w = ref(null)
const c = ref(null)
const showAll = ref(false)
const GROUPS_SHOWN = 3
const shownGroups = computed(() => (showAll.value ? c.value.groups : c.value.groups.slice(0, GROUPS_SHOWN)))
const hidden = computed(() => (showAll.value ? 0 : Math.max(c.value.groups.length - GROUPS_SHOWN, 0)))
const route = useRoute()
const busy = ref('')
const BUTTONS = [{ label: 'Keep', decision: 'keep' }, { label: 'Someday', decision: 'someday' }, { label: 'Drop', decision: 'drop' }]
const line = computed(() => {
  if (r.head.done.tasks) return 'Every stale task is decided'
  return s.value ? `Opens when every stale task is decided · ${s.value.left} left` : ''
})
async function load() {
  const [plate, stale, waiting, copied] = await Promise.all([r.read('plate'), r.read('stale_tasks'), r.read('waiting'), r.read('copied')])
  p.value = plate
  s.value = stale
  w.value = waiting
  c.value = copied
}
// Still waiting (check-by a week on), Nudge (a two-line follow-up as a draft or a WhatsApp link; nothing is sent), Got it (Done) and Drop
async function change(t, to) {
  busy.value = t.name
  try { await r.act('waiting_change', { task: t.name, to }) } finally { busy.value = '' }
}
async function reopen(c) {
  busy.value = c.name
  try { await r.act('closed_change', { task: c.name }) } finally { busy.value = '' }
}
async function star(t) {
  if (await tryCall(() => itemData.tasks.star({ task: t.name, on: !t.starred }))) await load()
}
async function makeTask(l) {
  busy.value = l.link
  try { await r.act('copied_make_task', { link: l.link }, 'Task made.') } finally { busy.value = '' }
}
async function nudge(t) {
  await nudgeTask(t.name)  // a draft or the WhatsApp link, opened on the task; nothing is sent
}
async function settle(t, decision) {
  busy.value = t.name
  try {
    const out = await r.act('settle_stale', { task: t.name, decision })
    s.value = out.stale
  } finally { busy.value = '' }
}
watch(() => r.version, load)
onMounted(load)
</script>
