<template>
  <div v-if="missing" class="flex flex-col gap-2" data-address-field>
    <div class="text-sm text-ink-amber-9" data-address-need>{{ need.who }} has no {{ noun }} yet</div>
    <div v-if="rows.length" class="flex flex-col gap-1.5" data-address-suggestions>
      <button v-for="r in rows" :key="r.value" type="button" class="flex min-h-8 flex-col items-start rounded-5 border border-outline-gray-2 px-2.5 py-1.5 text-left hover:bg-surface-gray-2 focus-visible:focus-ring"
        :class="model === r.value && 'border-outline-gray-5 bg-surface-gray-2'" data-address-suggestion :data-address="r.value" @click="model = r.value">
        <span class="break-all text-base text-ink-gray-9">{{ r.value }}</span>
        <span class="text-sm text-ink-gray-6">{{ detail(r) }}</span>
      </button>
    </div>
    <TextInput v-model="model" :type="channel === 'whatsapp' ? 'tel' : 'email'" :label="channel === 'whatsapp' ? 'Phone' : 'Email'" :placeholder="channel === 'whatsapp' ? '+91 98765 43210' : 'name@company.com'"
      data-address-input />
    <p class="text-sm text-ink-gray-6" data-address-saved>Saved to {{ saveTo }}</p>
  </div>
</template>
<script setup>
// One field for the email or phone a person lacks, where it is needed (issue 178): the hand-off dialog, the card's Nudge and Chat's message card. Up to three likely
// addresses from the owner's mail sit above it as one-tap choices (the ones already in Life OS first, then a read-only look in the inboxes). Nothing is saved here:
// the parent saves the typed address with what it does next.
import { computed, ref, watch } from 'vue'
import { TextInput } from 'frappe-ui'
import { itemData } from '@/data/item'
import { tryCall } from '@/lib/api'
import { short } from '@/lib/dates'
import { store } from '@/lib/store'

const props = defineProps({ person: { type: String, default: '' }, channel: { type: String, default: 'email' }, space: { type: String, default: '' } })
const model = defineModel({ type: String, default: '' })
const emit = defineEmits(['need'])
const need = ref({ missing: false, who: '', kind: 'Person' })
const rows = ref([])
let asked = 0

const noun = computed(() => (props.channel === 'whatsapp' ? 'phone' : 'email'))
const missing = computed(() => !!props.person && need.value.missing)
const saveTo = computed(() => (need.value.kind === 'Organisation' ? need.value.who : (need.value.who || '').split(' ')[0] + "'s page"))
const detail = (r) => [`seen in ${r.count} ${r.count === 1 ? 'email' : 'emails'}${r.last ? ', last ' + short(r.last) : ''}`, r.where?.length ? r.where.join(', ') : ''].filter(Boolean).join(' · ')

async function load() {
  const mine = ++asked
  const args = { person: props.person, channel: props.channel, space: props.space || store.space }
  rows.value = []
  need.value = { missing: false, who: '', kind: 'Person' }
  emit('need', false)
  if (!props.person) return
  const got = await tryCall(() => itemData.tasks.address_need(args))
  if (mine !== asked || !got) return
  need.value = got
  emit('need', !!got.missing)
  if (!got.missing) return
  const local = await tryCall(() => itemData.tasks.address_suggest({ ...args, live: 0 }))
  if (mine !== asked) return
  rows.value = local?.rows || []
  const live = await tryCall(() => itemData.tasks.address_suggest({ ...args, live: 1 }))  // the inboxes take a moment: what is already here stays until they answer
  if (mine === asked && live?.rows) rows.value = live.rows
}
watch(() => [props.person, props.channel], load, { immediate: true })
</script>
