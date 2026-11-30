<template>
  <div class="flex flex-wrap items-center gap-2" data-page-visibility-row>
    <Dropdown :options="menu">
      <Button size="sm" variant="subtle" :icon-left="ICON[note.visibility]" :label="chip" icon-right="lucide-chevron-down" :disabled="!mine" data-visibility-chip :data-visibility="note.visibility" />
    </Dropdown>
    <span v-if="!mine" class="text-sm text-ink-gray-6">{{ note.owner }} owns this page</span>
    <Dialog v-model:open="choosing" title="Share this page" size="sm" data-share-dialog
      :actions="[{ label: 'Cancel', onClick: ({ close }) => close() }, { label: 'Share', variant: 'solid', disabled: !picked.length, onClick: share }]">
      <div class="flex flex-col gap-2">
        <p class="text-sm text-ink-gray-6">Choose who can read it. They can read it; only you change it.</p>
        <Checkbox v-for="o in options" :key="o.value" :model-value="picked.includes(o.value)" :label="o.label" :data-share-person="o.value" @update:model-value="(v) => toggle(o.value, v)" />
        <p v-if="!options.length" class="text-sm text-ink-gray-6">Nobody else is in this space yet. Add people in Settings first.</p>
      </div>
    </Dialog>
  </div>
</template>
<script setup>
// Who sees a page (issue 173): the chip reads Private, Shared with names, or Everyone; tap it to change. Shared uses Frappe's own sharing.
import { computed, ref } from 'vue'
import { Button, Checkbox, Dialog, Dropdown } from 'frappe-ui'
import { tryCall } from '@/lib/api'
import { itemData } from '@/data/item'
import { store } from '@/lib/store'

const ICON = { Private: 'lucide-lock', Shared: 'lucide-users', Everyone: 'lucide-globe' }
const props = defineProps({ note: Object })
const emit = defineEmits(['changed'])
const choosing = ref(false)
const options = ref([])
const picked = ref([])
const mine = computed(() => props.note.is_owner && !store.isAgent)
const chip = computed(() => props.note.visibility === 'Shared' ? 'Shared with ' + (props.note.shared_with || []).map((p) => p.name).join(', ') : props.note.visibility)
const menu = computed(() => [
  { label: 'Private', icon: 'lucide-lock', onClick: () => set('Private') },
  { label: 'Shared with…', icon: 'lucide-users', onClick: openShare },
  { label: 'Everyone in the space', icon: 'lucide-globe', onClick: () => set('Everyone') },
])
const toggle = (v, on) => { picked.value = on ? [...picked.value, v] : picked.value.filter((x) => x !== v) }
async function set(visibility, people) {
  const res = await tryCall(() => itemData.library.set_visibility({ note: props.note.name, visibility, people: people || [] }))
  if (res) emit('changed', res)
}
async function openShare() {
  options.value = (await tryCall(() => itemData.library.share_options({ note: props.note.name }))) || []
  picked.value = (props.note.shared_with || []).map((p) => p.user)
  choosing.value = true
}
async function share() { choosing.value = false; await set('Shared', picked.value) }
</script>
