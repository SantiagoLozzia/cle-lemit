<template>
  <div class="container">
    <PageHeader title="En Curso" icon="bi bi-arrow-repeat" />
    <div class="button-container">
      <!-- Mostrar el componente NewCircuit solo si canSeeButton es verdadero -->
      <NewCircuit v-if="canSeeButton" :data="circuitData" />
    </div>
    <div class="table-container">
      <ProgressTable :data="progressData"/>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue';
import NewCircuit from '../components/encurso/NewCircuit';
import ProgressTable from '../components/encurso/ProgressTable';
import PageHeader from '../components/PageHeader.vue';

export default {
  components: {
    NewCircuit,
    ProgressTable,
    PageHeader,
  },
  setup() {
    const circuitData = ref([]);
    const progressData = ref([]);
    const canSeeButton = ref(false);

    onMounted(() => {
      // Obtener el rol del usuario y establecer canSeeButton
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
  gap: 8px;
  margin-left: 0;
  max-width: 100%;
  padding: 0;
  /* Sin altura fija: el contenido puede scrollear en el content-wrapper */
}

.button-container {
  flex-shrink: 0;
}

.table-container {
  /* Sticky: se "pega" al tope del content-wrapper cuando el header + botón scrollean */
  position: sticky;
  top: 0;
  height: calc(100vh - 130px); /* 130px = header + menu fijos */
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
</style>
