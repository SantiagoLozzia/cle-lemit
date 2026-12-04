<template>
  <div class="aranceles-view">

    <!-- Submenú estilo Presupuestos -->
    <nav class="aranceles-submenu">
      <div class="submenu-item" :class="{ active: tabActivo === 'libro' }" @click="tabActivo = 'libro'">
        Libro de Aranceles
      </div>
      <div class="submenu-item" :class="{ active: tabActivo === 'conceptos' }" @click="tabActivo = 'conceptos'">
        Concepto de Facturación
      </div>
    </nav>

    <div class="aranceles-content">
      <!-- Tab: Libro de Aranceles -->
      <template v-if="tabActivo === 'libro'">
        <ArancelesTable :data="arancelesData" :module-value="moduloActual ? moduloActual.valor : null" @arancel-editado="fetchAranceles">
          <template v-if="!isAdmin" #acciones>
            <UpdateModule :modulo-actual="moduloActual" @modulo-actualizado="fetchModulo" />
            <NewService @arancel-creado="fetchAranceles" />
          </template>
        </ArancelesTable>
      </template>

      <!-- Tab: Concepto de Facturación -->
      <template v-else>
        <div v-if="isST" class="concepto-toolbar">
          <div></div>
          <button class="btn btn-primary btn-toolbar" @click="abrirModalNuevoConcepto">
            <i class="bi bi-plus-circle me-1"></i> Nuevo Concepto
          </button>
        </div>

        <table class="table table-bordered table-hover">
          <thead>
            <tr>
              <th>Nombre</th>
              <th v-if="isST" style="width:120px">Acciones</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="catalogoConceptos.length === 0">
              <td :colspan="isST ? 2 : 1" class="text-center text-muted">Sin conceptos registrados.</td>
            </tr>
            <tr v-for="c in catalogoConceptos" :key="c.id">
              <td class="text-start">{{ c.nombre }}</td>
              <td v-if="isST">
                <button class="btn btn-sm btn-outline-secondary me-1" @click="abrirModalEditarConcepto(c)">
                  <i class="bi bi-pencil" style="font-size:0.9rem"></i>
                </button>
                <button class="btn btn-sm btn-outline-danger" @click="eliminarConcepto(c)">
                  <i class="bi bi-trash" style="font-size:0.9rem"></i>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </template>
    </div>

    <!-- Modal Nuevo / Editar Concepto -->
    <div class="modal" :class="{ show: modalConceptoAbierto }" tabindex="-1" @click.self="modalConceptoAbierto = false">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ editandoConcepto ? 'Editar' : 'Nuevo' }} Concepto de Facturación</h5>
            <button type="button" class="btn-close" @click="modalConceptoAbierto = false"></button>
          </div>
          <div class="modal-body">
            <label class="form-label fw-semibold">Nombre</label>
            <input v-model="formConcepto.nombre" type="text" class="form-control" placeholder="Ej: Informe técnico" maxlength="200" />
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="modalConceptoAbierto = false">Cancelar</button>
            <button class="btn btn-primary" :disabled="!formConcepto.nombre.trim()" @click="guardarConcepto">
              {{ editandoConcepto ? 'Guardar cambios' : 'Crear' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue';
import api from '@/api.js';
import UpdateModule     from '../components/aranceles/UpdateModule.vue';
import ArancelesTable   from '../components/aranceles/ArancelesTable.vue';
import NewService       from '../components/aranceles/NewService.vue';

export default {
  components: { UpdateModule, NewService, ArancelesTable },

  setup() {
    const moduloData    = ref([]);
    const servicioData  = ref([]);
    const arancelesData = ref([]);
    const moduloActual  = ref(null);

    const tabActivo = ref('libro');
    const userRole = sessionStorage.getItem('role') || '';
    const isST = ref(userRole === 'servicios_tecnologicos');
    const isAdmin = ref(userRole === 'administracion');

    const catalogoConceptos = ref([]);
    const modalConceptoAbierto = ref(false);
    const editandoConcepto = ref(null);
    const formConcepto = ref({ nombre: '' });

    const fetchAranceles = async () => {
      try {
        const response = await api.get('/aranceles/todos/');
        arancelesData.value = response.data;
      } catch (err) {
        console.error('Fetch error:', err.message);
      }
    };

    const fetchModulo = async () => {
      try {
        const res = await api.get('/aranceles/obtener_modulo/');
        moduloActual.value = res.data;
      } catch (err) {
        console.error('Error fetching modulo:', err.message);
      }
    };

    const fetchConceptos = async () => {
      try {
        const response = await api.get('/aranceles/conceptos/');
        catalogoConceptos.value = response.data;
      } catch (err) {
        console.error('Error cargando conceptos:', err.message);
      }
    };

    const abrirModalNuevoConcepto = () => {
      editandoConcepto.value = null;
      formConcepto.value = { nombre: '' };
      modalConceptoAbierto.value = true;
    };

    const abrirModalEditarConcepto = (c) => {
      editandoConcepto.value = c;
      formConcepto.value = { nombre: c.nombre };
      modalConceptoAbierto.value = true;
    };

    const guardarConcepto = async () => {
      const nombre = formConcepto.value.nombre.trim();
      if (!nombre) return;
      try {
        if (editandoConcepto.value) {
          await api.patch(`/aranceles/conceptos/${editandoConcepto.value.id}/`, { nombre });
        } else {
          await api.post('/aranceles/conceptos/', { nombre });
        }
        await fetchConceptos();
        modalConceptoAbierto.value = false;
      } catch (err) {
        console.error('Error guardando concepto:', err.message);
      }
    };

    const eliminarConcepto = async (c) => {
      if (!confirm(`¿Eliminar concepto "${c.nombre}"?`)) return;
      try {
        await api.delete(`/aranceles/conceptos/${c.id}/`);
        await fetchConceptos();
      } catch (err) {
        console.error('Error eliminando concepto:', err.message);
      }
    };

    const initSocket = () => {
      const token = sessionStorage.getItem('token');
      if (!token) return;
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const socket = new WebSocket(`${protocol}//${window.location.host}/ws/mi_canal/`, ['jwt', token]);
      socket.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.aranceles_action === 'add' && data.servicio) {
            arancelesData.value.push(data.servicio);
          }
        } catch (err) {
          console.error('Error parseando mensaje WebSocket:', err);
        }
      };
      socket.onclose = () => setTimeout(initSocket, 5000);
    };

    onMounted(() => {
      fetchAranceles();
      fetchConceptos();
      fetchModulo();
      initSocket();
    });

    return {
      moduloData, servicioData, arancelesData, fetchAranceles, moduloActual, fetchModulo,
      tabActivo, isST, isAdmin,
      catalogoConceptos, modalConceptoAbierto, editandoConcepto, formConcepto,
      abrirModalNuevoConcepto, abrirModalEditarConcepto, guardarConcepto, eliminarConcepto,
    };
  }
};
</script>

<style scoped>
.aranceles-view {
  display: flex;
  flex-direction: column;
  height: 100%;
  gap: 16px;
}

.aranceles-content {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.aranceles-submenu {
  background-color: #fff;
  border-bottom: 1px solid #dee2e6;
  display: flex;
  height: 36px;
  align-items: stretch;
  position: sticky;
  top: 8px;
  z-index: 10;
}

.submenu-item {
  color: #6c757d;
  padding: 0 14px;
  display: flex;
  align-items: center;
  cursor: pointer;
  font-size: 1rem;
  border-bottom: 2px solid transparent;
  transition: color 0.15s, border-color 0.15s;
}

.submenu-item:hover {
  color: #026290;
  border-bottom-color: rgba(2,98,144,0.4);
  background-color: transparent;
}

.submenu-item.active {
  color: #026290;
  font-weight: 600;
  border-bottom: 2px solid #026290;
  background-color: transparent;
}

.concepto-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 0 8px;
}
</style>
