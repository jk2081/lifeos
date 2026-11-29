<template>
  <div class="flex flex-col gap-3 px-4 py-4" data-ask-history>
    <TextInput :model-value="q" placeholder="Search your earlier chats" aria-label="Search history" @update:model-value="(v) => { q = v; load() }" />
    <Row bare v-for="t in rows" :key="t.name" class="flex items-center gap-2 py-2" data-history-row>
      <div class="min-w-0 flex-1"><a href="#" class="break-words text-base text-ink-gray-9 hover:underline focus-visible:focus-ring" @click.prevent="open(t.name)">{{ t.title }}</a>
        <div class="text-sm text-ink-gray-6">{{ [t.channel ? 'on ' + t.channel : t.scope_label, t.questions + (t.channel ? ' message' : ' question') + (t.questions === 1 ? '' : 's'), t.last_message_on].filter(Boolean).join(' · ') }}</div></div>
      <Button variant="ghost" icon="lucide-trash-2" :label="'Delete ' + t.title" data-history-delete @click="remove(t)" />
    </Row>
    <EmptyState line="No earlier chats. What you chat about is kept here, for you only." v-if="!rows.length" />
  </div>
</template>
<script setup>
import Row from '@/components/ui/Row.vue'
// Earlier conversations: searchable, openable, deletable. The one ongoing conversation is the newest.
import { onMounted, ref } from 'vue'
import { Button, TextInput, dialog } from 'frappe-ui'
import EmptyState from '@/components/ui/EmptyState.vue'
import { brainData } from '@/data/brain'
import { ask, loadThread, newChat } from '@/lib/ask'
import { store } from '@/lib/store'

const rows = ref([])
const q = ref('')
async function load() {
  try { rows.value = (await brainData.chat.threads({ space: store.space, q: q.value || undefined, about_doctype: ask.about?.doctype, about_name: ask.about?.name })).rows } catch (e) { rows.value = [] }
}
const open = (name) => loadThread(name)
function remove(t) {
  dialog.danger({ title: 'Delete this chat?', message: `“${t.title}” and its answers are deleted for good.`, confirmLabel: 'Delete',
    onConfirm: async () => { await brainData.chat.delete_thread({ name: t.name }); if (ask.thread === t.name) newChat(); ask.view = 'history'; load() } })
}
onMounted(load)
</script>
