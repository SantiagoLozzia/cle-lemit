<template>
  <div class="container">
    <div class="table-container">
      <ProgressTable :data="progressData">
        <template v-if="canSeeButton" #action>
          <NewCircuit :data="circuitData" />
        </template>
      </ProgressTable>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue';
import NewCircuit from '../components/encurso/NewCircuit';
import ProgressTable from '../components/encurso/ProgressTable';

export default {
  components: {
    NewCircuit,
    ProgressTable,
  },
  setup() {
    const circuitData = ref([]);
    const progressData = ref([]);
    const canSeeButton = ref(false);

    onMounted(() => {
      const userRole = sessionStorage.getItem('role');
      canSeeButton.value = userRole === 'servicios_tecnologicos';
    });

    return {
      circuitData,
      progressData,
      canSeeButton
    };
  }
}
</script>

<style scoped>
.container {
  display: flex;
  flex-direction: column;
  margin-left: 0;
  max-width: 100%;
  padding: 0;
  /* 92px navbar + 8px padding-top + 16px padding-bottom = 116px */
  height: calc(100vh - 116px);
  overflow: hidden;
}

.table-container {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
</style>
