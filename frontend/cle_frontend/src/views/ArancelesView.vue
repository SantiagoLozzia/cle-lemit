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
      <div class="submenu-item" :class="{ active: tabActivo === 'historial' }" @click="tabActivo = 'historial'">
        Historial de Módulo
      </div>
    </nav>

    <div class="aranceles-content">
      <!-- Tab: Libro de Aranceles -->
      <template v-if="tabActivo === 'libro'">
        <ArancelesTable :data="arancelesData" :module-value="moduloActual ? moduloActual.valor : null" @arancel-editado="fetchAranceles">
          <template v-if="!isAdmin" #acciones>
            <UpdateModule :modulo-actual="moduloActual" @modulo-actualizado="() => { fetchModulo(); if (historialModulo.length > 0) fetchHistorialModulo(); }" />
            <NewService @arancel-creado="fetchAranceles" />
          </template>
        </ArancelesTable>
      </template>

      <!-- Tab: Historial de Módulo -->
      <template v-else-if="tabActivo === 'historial'">
        <div class="historial-container">
          <div v-if="historialLoading" class="text-center text-muted py-5" style="font-size:0.9rem">Cargando historial...</div>
          <table v-else class="table table-bordered historial-table">
            <thead>
              <tr>
                <th style="width:36px">#</th>
                <th>Fecha</th>
                <th class="text-end">Valor del Módulo</th>
                <th class="text-end" style="width:110px">Variación</th>
                <th style="width:130px">Vigencia</th>
                <th>Modificado por</th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="historialModulo.length === 0">
                <td colspan="6" class="text-center text-muted py-3">Sin historial registrado.</td>
              </tr>
              <tr v-for="(h, i) in historialModulo" :key="i" :class="{ 'fila-vigente': i === 0 }">
                <td class="text-muted" style="font-size:0.8rem">{{ i + 1 }}</td>
                <td>{{ formatFechaHistorial(h.fecha) }}</td>
                <td class="text-end"><strong>${{ h.valor.toLocaleString('es-AR') }}</strong></td>
                <td class="text-end">
                  <template v-if="i < historialModulo.length - 1">
                    <span :class="calcVariacion(h, historialModulo[i + 1]) >= 0 ? 'var-pos' : 'var-neg'">
                      {{ calcVariacion(h, historialModulo[i + 1]) >= 0 ? '+' : '' }}{{ calcVariacion(h, historialModulo[i + 1]) }}%
                    </span>
                  </template>
                  <span v-else class="text-muted">—</span>
                </td>
                <td>
                  <span v-if="i === 0" class="badge-vigente">vigente</span>
                  <span v-else class="text-muted" style="font-size:0.82rem">{{ diasVigente(historialModulo, i) }} días</span>
                </td>
                <td style="font-size:0.88rem">{{ h.usuario || '—' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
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
import { ref, watch, onMounted } from 'vue';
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

    const historialModulo  = ref([]);
    const historialLoading = ref(false);

    const fetchHistorialModulo = async () => {
      historialLoading.value = true;
      try {
        const res = await api.get('/aranceles/historial_modulo/');
        historialModulo.value = res.data;
      } catch (err) {
        console.error('Error cargando historial módulo:', err.message);
      } finally {
        historialLoading.value = false;
      }
    };

    watch(tabActivo, (val) => {
      if (val === 'historial') fetchHistorialModulo();
    });

    const formatFechaHistorial = (iso) => {
      if (!iso) return '—';
      return new Date(iso).toLocaleString('es-AR', {
        day: '2-digit', month: '2-digit', year: 'numeric',
        hour: '2-digit', minute: '2-digit',
      });
    };

    const calcVariacion = (current, previous) => {
      if (!previous) return 0;
      return Math.round(((current.valor - previous.valor) / previous.valor) * 100);
    };

    const diasVigente = (entries, i) => {
      if (i === 0) return null;
      const ms = new Date(entries[i - 1].fecha) - new Date(entries[i].fecha);
      return Math.round(ms / 86400000);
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
      historialModulo, historialLoading, formatFechaHistorial, calcVariacion, diasVigente,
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

.historial-container {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
}

.historial-table {
  width: 100%;
  font-size: 0.9rem;
}

.fila-vigente td {
  background-color: #e8f4fd !important;
}

.badge-vigente {
  display: inline-block;
  font-size: 0.72rem;
  font-weight: 600;
  color: #0a6640;
  background: #d1f0e0;
  border-radius: 4px;
  padding: 2px 7px;
  letter-spacing: 0.03em;
}

.var-pos { color: #198754; font-weight: 600; }
.var-neg { color: #dc3545; font-weight: 600; }
</style>
