<template>
  <section v-if="d && (d.how || d.looks_done || d.status === 'Waiting')" class="flex flex-col gap-3" data-handoff-card>
    <Card v-if="d.looks_done" class="flex flex-col gap-2 !border-outline-green-3 !bg-surface-green-1" data-looks-done>
      <div class="text-base-medium text-ink-gray-9">Looks done: {{ d.looks_done.note || d.who }}</div>
      <div class="flex flex-wrap items-center gap-2">
        <Button variant="solid" label="Confirm" data-looks-done-confirm :disabled="!writable" @click="confirm" />
        <Button label="Not yet" data-looks-done-not-yet :disabled="!writable" @click="no" />
        <Button v-if="d.looks_done.item" variant="ghost" label="See the reply" @click="openRef('inbox:' + d.looks_done.item)" />
      </div>
    </Card>
    <!-- issue 160: one row says who has it and since when; Nudge and Take back sit in it -->
    <div class="flex flex-col gap-2 rounded-5 border border-outline-amber-1 bg-surface-amber-1 px-4 py-3" data-handoff-row>
      <div class="flex flex-wrap items-center gap-x-3 gap-y-2">
        <div class="min-w-0 flex-1 text-base text-ink-gray-9">Waiting on <span class="text-base-medium" data-handoff-who>{{ d.who }}</span></div>
        <div v-if="writable && d.status === 'Waiting'" class="flex flex-none items-center gap-1.5">
          <Button v-if="d.nudges < 2" size="sm" label="Nudge" icon-left="lucide-bell" data-handoff-nudge :disabled="!nudgeReady" @click="nudgeNow" />
          <Button size="sm" variant="ghost" label="Take back" data-handoff-take-back @click="takeBack" />
        </div>
      </div>
      <div class="text-sm text-ink-gray-6" data-handoff-how>{{ sinceText }}</div>
      <div v-if="d.ask" class="break-words text-sm text-ink-gray-6" data-handoff-ask>You asked: {{ d.ask }}</div>
      <!-- issue 178: a nudge that has nowhere to go asks for the address right here -->
      <AddressField v-if="writable && d.status === 'Waiting' && d.nudges < 2" v-model="address" :person="d.person || ''" :channel="d.channel || 'email'" :key="`${d.has_email}-${d.needs_phone}`" @need="(v) => (lacks = v)" />
    </div>
    <div v-if="d.message" class="flex flex-col gap-2" data-handoff-message>
      <div class="text-sm-medium text-ink-gray-7">{{ d.how === 'sent' ? 'Message sent' : 'Message drafted' }}</div>
      <Textarea v-if="d.how === 'draft' && editing" v-model="text" :rows="6" aria-label="Message" data-handoff-text />
      <Card v-else class="whitespace-pre-wrap break-words text-base text-ink-gray-9" data-handoff-text-shown>{{ d.message }}</Card>
      <div v-if="d.how === 'draft' && writable" class="flex flex-wrap items-center gap-2">
        <Button v-if="d.channel !== 'whatsapp'" variant="solid" label="Send" icon-left="lucide-send" data-handoff-send :loading="busy" @click="send" />
        <Button v-else-if="d.whatsapp" variant="solid" label="Open WhatsApp" icon-left="lucide-message-circle" data-handoff-whatsapp :data-href="d.whatsapp" @click="openWhatsapp" />
        <Button v-if="!editing" label="Edit" data-handoff-edit @click="edit" />
        <Button v-else label="Save" data-handoff-save :loading="busy" @click="saveEdit" />
        <Button variant="ghost" label="Discard" data-handoff-discard @click="discard" />
      </div>
      <div v-if="d.how === 'draft' && lacks && writable" class="flex flex-wrap items-center gap-2" data-handoff-phone>
        <span class="text-sm text-ink-gray-6">{{ d.channel === 'whatsapp' ? 'Fill the phone above to open WhatsApp.' : 'Fill the email above to send it.' }}</span>
        <Button :label="d.channel === 'whatsapp' ? 'Save phone' : 'Save email'" :disabled="!nudgeReady || !address.trim()" data-handoff-save-address @click="saveAddress" />
      </div>
    </div>
    <div v-if="d.activity?.length" data-handoff-activity>
      <div class="mb-1 text-sm-medium text-ink-gray-7">Replies and nudges</div>
      <Card flush class="!px-4"><Row v-for="(a, i) in d.activity" :key="i" class="!items-center" data-handoff-line><span class="min-w-0 flex-1 break-words text-base text-ink-gray-9">{{ a.text }}</span><span class="flex-none text-sm text-ink-gray-6">{{ short(a.on) }}</span></Row></Card>
    </div>
  </section>
</template>
<script setup>
// The hand-off part of the task layer (issue 130): what was asked in the owner's words, the message sent or drafted (Send, Edit, Discard, or the WhatsApp link), the replies and
// nudges, and Nudge. The Hand off button itself is in TaskPane's details.
import { computed, onMounted, ref, watch } from 'vue'
import { Button, Textarea, toast } from 'frappe-ui'
import Card from '@/components/ui/Card.vue'
import Row from '@/components/ui/Row.vue'
import AddressField from '@/components/item/AddressField.vue'
import { addressValid } from '@/lib/address'
import { tryCall } from '@/lib/api'
import { itemData } from '@/data/item'
import { confirmDone, nudge, notYet } from '@/lib/handoff'
import { onRecordChanged, openRef, recordChanged } from '@/lib/pane'
import { short } from '@/lib/dates'

const props = defineProps({ task: String, writable: Boolean })
const emit = defineEmits(['changed'])
const d = ref(null)
const editing = ref(false)
const text = ref('')
const address = ref('')
const lacks = ref(false)
const nudgeReady = computed(() => !lacks.value || addressValid(d.value?.channel || 'email', address.value))
const busy = ref(false)
const howText = computed(() => ({ track: 'tracked, nothing sent', draft: d.value.channel === 'whatsapp' ? 'WhatsApp drafted, you send it' : 'email drafted, not sent', sent: 'email sent' }[d.value.how] || ''))
const sinceText = computed(() => ['Since ' + short(d.value.since), howText.value, d.value.check_by ? 'look again ' + short(d.value.check_by) : ''].filter(Boolean).join(' · '))

async function load() {
  const res = await tryCall(() => itemData.tasks.handoff_get({ task: props.task }))
  if (res) d.value = res
}
const changed = () => { recordChanged('task:' + props.task); emit('changed'); return load() }
const confirm = async () => { if (await confirmDone(props.task, d.value.ask || '')) await load(); emit('changed') }
const no = async () => { if (await notYet(props.task)) await load(); emit('changed') }
const edit = () => { text.value = d.value.message; editing.value = true }
async function saveEdit() {
  busy.value = true
  const out = await tryCall(() => itemData.tasks.handoff_edit({ task: props.task, text: text.value }), 'Saved.')
  busy.value = false
  if (out) { editing.value = false; await changed() }
}
async function send() {
  busy.value = true
  const out = await tryCall(() => itemData.tasks.handoff_send({ task: props.task, text: editing.value ? text.value : undefined }), 'Sent.')
  busy.value = false
  if (out) { editing.value = false; await changed() }
}
async function discard() {
  if (await tryCall(() => itemData.tasks.handoff_discard({ task: props.task }), 'Draft dropped. Still waiting.')) { editing.value = false; await changed() }
}
async function saveAddress() {
  const channel = d.value.channel || 'email'
  const out = await tryCall(() => itemData.tasks.person_address({ person: d.value.person, channel, value: address.value }), channel === 'whatsapp' ? 'Phone saved.' : 'Email saved.')
  if (out) { address.value = ''; await changed() }
}
function openWhatsapp() {
  window.open(d.value.whatsapp, '_blank', 'noopener,noreferrer')
  toast.info('WhatsApp has the message ready. You send it yourself.')
}
async function takeBack() {
  if (await tryCall(() => itemData.tasks.take_back({ task: props.task }), 'Back on your list.')) { recordChanged('task:' + props.task); emit('changed') }
}
async function nudgeNow() {
  const out = await nudge(props.task, d.value.channel || undefined, lacks.value ? address.value.trim() : undefined)
  if (out) { address.value = ''; await load() }
}
onRecordChanged(load)
watch(() => props.task, load)
onMounted(load)
</script>
