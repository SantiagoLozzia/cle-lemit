<template>
  <div class="page-header">
    <div class="page-header-icon">
      <i :class="icon"></i>
    </div>
    <div class="page-header-text">
      <h1 class="page-header-title">{{ title }}</h1>
      <span v-if="subtitle !== undefined" class="page-header-subtitle">{{ subtitle }}</span>
    </div>
  </div>
</template>

<script>
export default {
  props: {
    title:    { type: String, required: true },
    subtitle: { type: String, default: undefined },
    icon:     { type: String, default: 'bi bi-table' },
  },
};
</script>

<style scoped>
.page-header {
  display: flex;
  align-items: baseline;
  gap: 8px;
  padding: 0;
  margin-bottom: 4px;
}
.page-header-icon { display: none; }
.page-header-title {
  font-size: 0.82rem;
  font-weight: 700;
  color: #444;
  margin: 0;
  line-height: 1.3;
  text-transform: uppercase;
  letter-spacing: 0.4px;
}
.page-header-subtitle {
  font-size: 0.78rem;
  color: #888;
  font-weight: 400;
}
</style>
