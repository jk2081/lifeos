<template>
  <template v-if="task">
  <template v-if="on('details')">
  <!-- issue 160: who has it, when a task is handed off; the title, status and tick are in the header -->
  <HandOffCard v-if="task.status === 'Waiting' || task.handed_off_how" :task="name" :writable="writable" @changed="load" />
  <div class="flex flex-col">
    <Row class="!items-center" data-task-due><div class="w-24 flex-none text-sm text-ink-gray-6">Due</div>
      <DatePicker class="min-w-0 flex-1" format="D MMM YYYY" :model-value="task.due_date || ''" clearable placeholder="No date" :disabled="!writable" @update:model-value="(v) => save({ due_date: v || null })" /></Row>
    <Row data-task-filed><div class="w-24 flex-none pt-1 text-sm text-ink-gray-6">Filed under</div>
    <div class="flex min-w-0 flex-1 flex-wrap items-center gap-2">
      <div class="contents" data-task-area><Pick :model-value="task.area" :options="areaOptions()" placeholder="area" :disabled="!writable" @update:model-value="(v) => save({ area: v })" /></div>
      <AreaGuess :task="task" :readonly="!writable" full @confirmed="(t) => { setExtra(t); rec.reload(); emit('changed', task) }" />
      <Badge v-for="a in task.also_in" :key="a" size="lg">also in {{ areaName(a) }}
        <template v-if="writable" #suffix><Button class="!size-4" size="sm" variant="ghost" icon="lucide-x" :label="'Remove also in ' + areaName(a)" @click="save({ also_in: task.also_in.filter((x) => x !== a) })" /></template></Badge>
      <Pick :model-value="null" :options="areaOptions().filter((o) => o.value !== task.area && !task.also_in.includes(o.value))" placeholder="also in"
        :clearable="false" :disabled="!writable" @update:model-value="(v) => save({ also_in: [...task.also_in, v] })" />
      <Badge v-if="task.goal" size="lg" data-task-goal-chip>{{ task.goal_title || task.goal }}
        <template v-if="writable" #suffix><Button class="!size-4" size="sm" variant="ghost" icon="lucide-x" label="Remove goal" data-task-goal-remove @click="save({ goal: null })" /></template></Badge>
      <GoalPicker v-else-if="writable" label="" :model-value="''" :options="goalOptions" placeholder="goal" data-task-goal-picker @update:model-value="(v) => save({ goal: v || null })" />
    </div></Row>
    <Row v-if="writable && OPEN.includes(task.status) && task.status !== 'Waiting'" class="!items-center" data-task-handoff-row><div class="w-24 flex-none" />
      <Button label="Hand off…" icon-left="lucide-user-round-check" data-task-handoff @click="handOpen = true" /></Row>
  </div>
  <div class="text-sm text-ink-gray-6">
    <div v-if="task.from_chat" data-task-from-chat>From <a class="text-ink-blue-8 hover:underline" href="#" @click.prevent="openRef('ask:' + task.from_chat.thread)">{{ task.from_chat.deleted ? 'a chat (deleted)' : 'Chat' }}</a>, {{ short(task.from_chat.date) }}</div>
    <div v-else-if="task.source_line?.who" data-task-from-email>From
      <a class="text-ink-blue-8 hover:underline" href="#" data-from-email @click.prevent="openEmail">{{ task.source_line.who }}'s email</a><template v-if="task.source_line.date">, {{ short(task.source_line.date) }}</template>
      <template v-if="task.source_line.kind === 'digest'"> · in the <a class="text-ink-blue-8 hover:underline" href="#" data-from-digest @click.prevent="openDigest">{{ task.source_line.digest }}</a></template></div>
    <div v-else-if="task.inbox_item">From <a class="text-ink-blue-8 hover:underline" href="#" @click.prevent="openRef('inbox:' + task.inbox_item)">{{ task.source_title || 'an inbox item' }}</a></div>
    <div v-if="safeSource" class="my-1"><Button size="sm" icon-left="lucide-external-link" :label="sourceLabel" data-open-source @click="openSource" /></div>
    <div>Created {{ short(task.creation, true) }}<span v-if="task.completed_on"> · closed {{ short(task.completed_on, true) }}</span></div>
  </div>
  <HandOffDialog v-if="writable" v-model="handOpen" :task="name" :space="task.space" :person="task.waiting_on_person || ''" @done="load" />
  </template>
  <template v-if="on('notes')">
    <div class="flex items-center gap-2 text-sm text-ink-gray-6"><span class="text-sm-medium text-ink-gray-7">Notes</span><span v-if="writable" data-save-state aria-live="polite">{{ notesState }}</span></div>
    <LiveEditor v-model="task.notes_md" compact :space="task.space" :links="task.links || []" :readonly="!writable" doctype="Life Task" :docname="task.name"
      label="Task notes" placeholder="Notes. Type [[ to link a record, / for blocks." @update:model-value="queueNotes" @blur="saveNotes" />
  </template>
  <Backlinks v-if="on('links')" tab doctype="Life Task" :name="task.name" :items="links" />
  </template>
</template>
<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { Badge, Button, DatePicker, dialog, toast } from 'frappe-ui'
import Pick from '@/components/Pick.vue'
import Row from '@/components/ui/Row.vue'
import GoalPicker from '@/components/ui/GoalPicker.vue'
import Backlinks from '@/components/Backlinks.vue'
import LiveEditor from '@/components/LiveEditor.vue'
import { safeUrl } from '@/lib/editor/livePreview'
import { loadBacklinks } from '@/lib/links'
import { openRef } from '@/lib/pane'
import { db, errorText, tryCall } from '@/lib/api'
import { itemData } from '@/data/item'
import AreaGuess from '@/components/AreaGuess.vue'
import HandOffCard from '@/components/item/HandOffCard.vue'
import HandOffDialog from '@/components/item/HandOffDialog.vue'
import { store } from '@/lib/store'
import { useRecord } from '@/lib/record'
import { MONTHS, diffDays, short } from '@/lib/dates'
import { OPEN, STATUS_LABEL } from '@/lib/tasks'
import { UNDO_MS, park } from '@/lib/someday'
import { recordChanged } from '@/lib/pane'
import { areaName, areaOptions, goalOptions as goalsByType, loadLookups, lookups } from '@/lib/lookups'

const props = defineProps({ name: String, type: String, tab: String })
const emit = defineEmits(['close', 'changed', 'meta', 'missing'])
const task = ref(null)
const handOpen = ref(false)
const links = ref([])
// the pane's tabs: Details (all fields and filing), Notes, Related
const on = (t) => !props.tab || props.tab === t
const isAgent = false
// every goal in progress, grouped by type; a goal no longer in progress stays shown while the task points to it
const goalOptions = computed(() => {
  const opts = goalsByType(undefined, { empty: null })
  if (task.value?.goal && !opts.some((o) => o.value === task.value.goal)) opts.push({ label: task.value.goal_title || task.value.goal, value: task.value.goal })
  return opts
})
const canRestore = computed(() => store.spaces.find((s) => s.name === task.value?.space)?.access === 'Write')
// an archived task is shown read-only; Restore is in the pane header
const writable = computed(() => canRestore.value && !task.value?.is_archived)
// "Waiting · due 27 Nov, yesterday", "Someday · since 12 Nov": the status is a line under the title, never a list
function statusLine(t) {
  const parts = [STATUS_LABEL[t.status] || t.status]
  if (t.status === 'Someday' && t.someday_on) parts.push('since ' + short(t.someday_on))
  else if (t.status === 'Done' || t.status === 'Dropped') { if (t.completed_on) parts.push(short(t.completed_on)) }
  else if (t.due_date) {
    const n = diffDays(store.today, t.due_date)
    parts.push('due ' + short(t.due_date) + (n === 0 ? ', today' : n === 1 ? ', yesterday' : n > 1 ? `, ${n} days ago` : ''))
  }
  return parts.join(' · ')
}
const nextMonthName = () => MONTHS[(new Date(store.today + 'T00:00').getMonth() + 1) % 12].slice(0, 3)
function menu() {
  const t = task.value
  if (!writable.value) return canRestore.value && !isAgent ? [{ label: 'Delete', icon: 'lucide-trash-2', theme: 'red', onClick: remove }] : []
  const live = OPEN.includes(t.status)
  const items = []
  if (live) items.push({ label: 'Hand off…', icon: 'lucide-user-round-check', onClick: () => { handOpen.value = true } })
  if (t.status === 'Open' || t.status === 'Doing') items.push(t.status === 'Doing' ? { label: 'Stop doing', icon: 'lucide-circle-pause', onClick: () => setStatus('Open') } : { label: 'Mark as doing', icon: 'lucide-circle-play', onClick: () => setStatus('Doing') })
  if (live) items.push({ label: 'Move to Someday', icon: 'lucide-clock', onClick: toSomeday })
  if (live) items.push({ label: `Carry to next month (${nextMonthName()})`, icon: 'lucide-arrow-right', onClick: carry })
  const end = [t.status !== 'Dropped' ? { label: 'Drop', icon: 'lucide-circle-x', onClick: drop } : null, !isAgent ? { label: 'Delete', icon: 'lucide-trash-2', theme: 'red', onClick: remove } : null].filter(Boolean)
  if (t.status === 'Someday' || t.status === 'Dropped') items.push({ label: 'Move back to To do', icon: 'lucide-undo-2', onClick: () => setStatus('Open') })
  return [{ key: 'do', group: 'Actions', hideLabel: true, options: items }, { key: 'end', group: 'More', hideLabel: true, options: end }].filter((g) => g.options.length)
}
function tell() {
  const t = task.value
  if (!t) return
  emit('meta', { title: t.title, archived: !!t.is_archived, canRestore: canRestore.value, statusLine: statusLine(t),
    titleEdit: { writable: writable.value, save: (title) => save({ title }) },
    tick: { done: t.status === 'Done', writable: writable.value, toggle: tick },
    star: { on: !!t.starred, writable: writable.value && !isAgent, toggle: star },
    menu: menu(),
    tabs: [{ value: 'details', label: 'Details' }, { value: 'notes', label: 'Notes' }, { value: 'links', label: 'Related', count: links.value.length, noun: 'related records' }] })
}

// The record comes from the data layer: from its cache at once, then the current version, and again when it is saved elsewhere.
// The server adds only what a record does not hold (the names of its area, goal and source, and its links): `tasks.get`.
const DATES = ['creation', 'completed_on', 'last_touched_on']
function show(d, extra) {
  const typing = task.value?.notes_md
  const next = { ...extra, ...d, also_in: (d.also_in || []).map((r) => r.area), links: extra.links || [] }
  for (const k of DATES) next[k] = d[k] ? String(d[k]).slice(0, 19) : null
  if (notesDirty && typing !== undefined) next.notes_md = typing // the text being typed is never replaced
  task.value = next
  tell()
}
const { rec, save: saveRecord, loadExtra, setExtra, draw } = useRecord('Life Task', () => props.name, {
  fetchExtra: () => itemData.tasks.get({ task: props.name }), show, onMissing: () => emit('missing'),
})
async function load() {
  rec.reload()
  loadExtra()
  links.value = await loadBacklinks('Life Task', props.name)
  tell()
}
// the source of a task, such as the Gmail thread an email digest proposed it from (source_url)
const safeSource = computed(() => /^https?:/i.test(task.value?.source_url || '') ? safeUrl(task.value.source_url) : '')
const sourceLabel = computed(() => (/mail\.google\.com/i.test(safeSource.value) ? 'Open in Gmail' : 'Open source'))
// the email opens in the Drawer (a digest's Emails tab, that email); the digest opens on the line the task came from
function openEmail() {
  const l = task.value.source_line
  if (l.kind !== 'digest') return openRef('inbox:' + l.item)
  openRef(`inbox:${l.item}` + (l.email ? `#email=${l.email}` : ''), { ptab: 'emails' })
}
const openDigest = () => openRef(`inbox:${task.value.source_line.item}` + (task.value.source_line.line ? `#line=${task.value.source_line.line}` : ''), { ptab: 'summary' })
function openSource() { window.open(safeSource.value, '_blank', 'noopener,noreferrer') }

// notes save by themselves a moment after typing stops, and when the editor loses focus; the text being typed is never replaced
const notesState = ref('Saved')
let notesTimer = null
let notesDirty = false
function queueNotes() {
  notesDirty = true
  notesState.value = 'Typing…'
  clearTimeout(notesTimer)
  notesTimer = setTimeout(saveNotes, 1500)
}
async function saveNotes() {
  clearTimeout(notesTimer)
  if (!notesDirty) return
  notesDirty = false
  notesState.value = 'Saving…'
  const text = task.value.notes_md
  try {
    await saveRecord({ notes_md: text })
    notesState.value = 'Saved'
    emit('changed', task.value)
  } catch (e) {
    notesState.value = 'Not saved'
    notesDirty = true
    toast.error(errorText(e))
  }
}
onBeforeUnmount(saveNotes)

async function save(values) {
  try {
    await saveRecord(values.also_in ? { ...values, also_in: values.also_in.map((area) => ({ area })) } : values)
    draw()
    loadExtra() // the names of a new area or goal
    emit('changed', task.value)
  } catch (e) {
    toast.error(errorText(e))
    load()
  }
}
async function setStatus(status) {
  try {
    // finishing and reopening have logic (completed_on, the goal's lead action) that lives in the method; the cached record follows its answer
    setExtra(await itemData.tasks.set_status({ task: props.name, status }))
    rec.reload()
    emit('changed', task.value)
  } catch (e) {
    toast.error(errorText(e))
    load()
  }
}
// the tick marks Done and un-ticks back to To do; a toast offers Undo for a minute
async function tick(on) {
  const before = task.value.status
  await setStatus(on ? 'Done' : 'Open')
  if (on) toast.success(`Done: ${task.value.title}`, { duration: UNDO_MS, action: { label: 'Undo', onClick: async () => { await setStatus(before); recordChanged('task:' + props.name) } } })
}
// the star is the person's own mark (Frappe's Like): starred tasks come first on the plate and in the Waiting list
async function star() {
  const on = !task.value.starred
  if (await tryCall(() => itemData.tasks.star({ task: props.name, on }))) {
    task.value = { ...task.value, starred: on }
    tell()
    recordChanged('task:' + props.name)
  }
}
async function toSomeday() {
  if (await park('Life Task', props.name, task.value.title)) { rec.reload(); load(); emit('changed', task.value) }
}
async function carry() {
  const res = await tryCall(() => itemData.tasks.carry_forward({ task: props.name }))
  if (res) {
    toast.success(`Carried to ${short(res.due_date)}.`)
    rec.reload()
    load()
    emit('changed', task.value)
  }
}
// Drop: not doing it, kept and findable (Archive on a task is merged into this)
async function drop() {
  if (await tryCall(() => itemData.tasks.set_status({ task: props.name, status: 'Dropped' }), 'Not doing. It is kept, and you can still find it.')) {
    emit('changed', null)
    emit('close')
  }
}
function remove() {
  dialog.danger({ title: 'Delete task', message: 'Move this task to the trash? It can be restored from Archive, Trash, for 30 days.', onConfirm: doRemove })
}
async function doRemove() {
  if ((await tryCall(() => itemData.trash.delete({ doctype: 'Life Task', name: props.name }), 'Moved to the trash. Restore it from Archive, Trash, within 30 days.')) !== undefined) {
    emit('changed', null)
    emit('close')
  }
}
onMounted(() => {
  loadLookups()
  draw() // from the cache, before any request finishes
  load()
})
</script>
