<template>
  <div class="flex h-full justify-center">
    <div class="flex max-w-[500px] flex-1 flex-col items-center pt-[25vh]">
      <Logo class="mb-5" />
      <SearchInput class="mb-5 shadow-[0_0_20px] shadow-theme-shadow" />
      <LoadingIndicator
        ref="loadingIndicator"
        class="flex min-h-56 flex-col items-center"
        hideLoader
      >
        <p
          v-if="notes.length > 0"
          class="mb-2 text-xs font-bold uppercase text-theme-text-very-muted"
        >
          {{ globalStore.config.quickAccessTitle }}
        </p>
        <RouterLink
          v-for="note in notes.slice(0, globalStore.config.quickAccessLimit)"
          :to="{ name: 'note', params: { title: note.title } }"
          class="mb-1"
        >
          <CustomButton :label="note.title" />
        </RouterLink>
        <RouterLink
          v-if="notes.length > globalStore.config.quickAccessLimit"
          :to="{
            name: 'search',
            query: {
              term: globalStore.config.quickAccessTerm,
              sortBy: searchSortOptions[globalStore.config.quickAccessSort],
            },
          }"
          title="Show more"
          ><CustomButton :iconPath="mdiDotsHorizontal"
        /></RouterLink>
      </LoadingIndicator>

      <!-- Tags -->
      <template v-if="showTags">
        <p
          class="mb-2 mt-2 text-xs font-bold uppercase text-theme-text-very-muted"
        >
          Tags
        </p>
        <div class="flex flex-wrap justify-center gap-1">
          <RouterLink
            v-for="tagCount in visibleTags"
            :key="tagCount.tag"
            :to="{
              name: 'search',
              query: {
                [params.searchTerm]: '#' + tagCount.tag,
                [params.sortBy]: searchSortOptions.lastModified,
              },
            }"
            :title="`Show notes tagged #${tagCount.tag}`"
            class="rounded-full bg-theme-background-elevated px-2 py-0.5 text-sm hover:text-theme-brand"
          >
            #{{ tagCount.tag }}
            <span class="text-theme-text-muted">{{ tagCount.count }}</span>
          </RouterLink>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { mdiDotsHorizontal } from "@mdi/js";
import { useToast } from "primevue/usetoast";
import { computed, onMounted, ref, watch } from "vue";
import { RouterLink } from "vue-router";

import { apiErrorHandler, getNotes, getTagCounts } from "../api.js";
import CustomButton from "../components/CustomButton.vue";
import LoadingIndicator from "../components/LoadingIndicator.vue";
import Logo from "../components/Logo.vue";
import { params, searchSortOptions } from "../constants.js";
import { useGlobalStore } from "../globalStore.js";
import SearchInput from "../partials/SearchInput.vue";

const globalStore = useGlobalStore();
const loadingIndicator = ref();
const notes = ref([]);
const tagCounts = ref([]);
const toast = useToast();

const showTags = computed(
  () => !globalStore.config.homeTagsHide && tagCounts.value.length > 0,
);
const visibleTags = computed(() =>
  tagCounts.value.slice(0, globalStore.config.homeTagsLimit),
);

function loadTags() {
  getTagCounts()
    .then((data) => {
      tagCounts.value = data;
    })
    .catch((error) => {
      apiErrorHandler(error, toast);
    });
}

function init() {
  if (globalStore.config.quickAccessHide) {
    return;
  }
  getNotes(
    globalStore.config.quickAccessTerm,
    globalStore.config.quickAccessSort,
    // Order by ascending if sorting by title, descending otherwise.
    globalStore.config.quickAccessSort === "title"
      ? "asc"
      : "desc",
    // Limit is increased by 1 to check if there are more notes than the limit.
    globalStore.config.quickAccessLimit + 1,
  )
    .then((data) => {
      notes.value = data;
      loadingIndicator.value.setLoaded();
    })
    .catch((error) => {
      loadingIndicator.value.setFailed();
      apiErrorHandler(error, toast);
    });
}

// Watch to allow for delayed config load.
watch(() => globalStore.config.hideRecentlyModified, init);
onMounted(init);
onMounted(loadTags);
</script>
