<template>
  <Skeleton v-if="!f" class="h-48 w-full" />
  <div v-else class="flex flex-col gap-5" data-file-pane :data-file-name="f.name">
    <FileView :file="{ file_name: f.name, file_url: f.url, file_size: f.size }" />
    <div v-if="f.preview === 'audio' && f.transcript" data-file-transcript>
      <SectionHead>Transcript</SectionHead>
      <p class="mt-1 whitespace-pre-wrap break-words text-base text-ink-gray-8">{{ f.transcript }}</p>
    </div>
    <p v-if="f.preview === 'other'" class="text-sm text-ink-gray-6" data-file-no-preview>{{ KIND[f.type] }} · {{ fileSize(f.size) }}. There is no preview for this kind of file; Download keeps a copy.</p>

    <section data-file-came-from>
      <SectionHead :count="f.came_from.length">Where it came from</SectionHead>
      <Row v-for="c in f.came_from" :key="c.ref" class="!items-center" data-file-source :data-ref="c.ref">
        <Badge size="sm" theme="gray" :label="c.kind" />
        <span class="min-w-0 flex-1 truncate text-base text-ink-gray-8">{{ c.title }}<span class="text-ink-gray-6">{{ via(c) }}</span></span>
        <Button variant="ghost" size="sm" label="Open" data-file-source-open @click="openRef(c.ref)" />
      </Row>
      <p v-if="!f.came_from.length" class="text-sm text-ink-gray-6">Kept from a job's input.</p>
    </section>

    <section data-file-filed>
      <SectionHead>Filed under</SectionHead>
      <div class="mt-1 flex flex-wrap gap-1.5">
        <Badge v-for="a in f.areas" :key="a.name" theme="blue" :label="a.title" data-file-area />
        <LinkButton v-for="g in f.goals" :key="g.name" class="!text-ink-blue-8" data-file-goal @click="openRef(g.ref)">{{ g.title }}</LinkButton>
        <LinkButton v-for="p in f.people" :key="p.name" class="!text-ink-blue-8" data-file-person @click="openRef(p.ref)">{{ p.title }}</LinkButton>
        <span v-if="!f.areas.length && !f.goals.length && !f.people.length" class="text-sm text-ink-gray-6">Not filed under an area, goal or person yet.</span>
      </div>
    </section>

    <section v-if="f.version_count > 1">
      <SectionHead :count="f.version_count">Versions</SectionHead>
      <ul class="mt-1 flex flex-col gap-1 text-sm">
        <li v-for="v in f.versions" :key="v.url" class="flex flex-wrap gap-x-2">
          <a class="text-ink-blue-8 hover:underline" :href="v.url" target="_blank" rel="noopener">{{ v.current ? 'Latest' : 'Earlier' }}, {{ short(v.date) }}</a>
          <span class="text-ink-gray-6">{{ fileSize(v.size) }}</span>
        </li>
      </ul>
    </section>

    <div class="flex flex-wrap items-center gap-2 border-t border-outline-gray-1 pt-3">
      <a class="inline-flex h-8 items-center gap-1.5 rounded bg-surface-gray-7 px-3 text-sm-medium text-ink-white focus-visible:focus-ring" :href="f.url" :download="f.name" data-file-pane-download>
        <span class="lucide-download size-4" aria-hidden="true"></span>Download
      </a>
      <span class="text-sm text-ink-gray-6">{{ fileSize(f.size) }} · {{ short(f.date, true) }}</span>
    </div>
  </div>
</template>
<script setup>
// A stored file as a layer of the Drawer (issue 177): its preview (PDF, image, audio with its transcript, otherwise name and size), where it came
// from (each record that holds it, one click to open), what it is filed under, and Download.
import { onMounted, ref } from 'vue'
import { Badge, Button, Skeleton } from 'frappe-ui'
import FileView from '@/components/item/FileView.vue'
import LinkButton from '@/components/ui/LinkButton.vue'
import Row from '@/components/ui/Row.vue'
import SectionHead from '@/components/ui/SectionHead.vue'
import { tryCall } from '@/lib/api'
import { itemData } from '@/data/item'
import { short } from '@/lib/dates'
import { openRef } from '@/lib/pane'
import { store } from '@/lib/store'
import { fileSize } from '@/lib/upload'

const props = defineProps({ name: String, type: String })
const emit = defineEmits(['meta', 'missing', 'changed', 'close'])
const f = ref(null)
const KIND = { documents: 'Document', images: 'Image', slides: 'Slides', audio: 'Audio', other: 'File' }
const via = (c) => {
  const bits = [c.system ? c.system.charAt(0).toUpperCase() + c.system.slice(1) : c.source_type, c.sender, c.date && short(c.date, true)].filter(Boolean)
  return bits.length ? ' · ' + bits.join(' · ') : ''
}
onMounted(async () => {
  const res = await tryCall(() => itemData.files.get({ file: props.name, space: store.space }))
  if (!res) return emit('missing')
  f.value = res
  emit('meta', { title: res.name, sub: `${KIND[res.type]} · ${fileSize(res.size)}`, kind: 'File' })
})
</script>
