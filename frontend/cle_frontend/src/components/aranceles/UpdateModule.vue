<template>
  <div class="modulo-wrapper">
    <span v-if="moduloActual" class="modulo-info">
      Módulo: <strong>${{ moduloActual.valor.toLocaleString('es-AR') }}</strong>
      <span class="modulo-fecha"> · vigente desde {{ formatFecha(moduloActual.fecha) }}</span>
    </span>

    <button class="btn btn-outline-primary btn-toolbar" style="background:#fff" @click="abrirModal">
      Actualizar Módulo
    </button>

    <div class="modal" :class="{ show: mostrarModal }" @click.self="cerrarModal">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Actualizar Módulo</h5>
            <button type="button" class="btn-close" @click="cerrarModal"></button>
          </div>
          <div class="modal-body">
            <div v-if="error"   class="alert alert-danger  py-2">{{ error }}</div>
            <div v-if="success" class="alert alert-success py-2">{{ success }}</div>

            <!-- Actual vs Nuevo -->
            <div class="modulo-compare">
              <div class="modulo-compare-col">
                <div class="modulo-compare-label">Valor actual</div>
                <div class="modulo-compare-value">${{ moduloActual?.valor?.toLocaleString('es-AR') ?? '—' }}</div>
              </div>
              <div class="modulo-compare-arrow">→</div>
              <div class="modulo-compare-col">
                <div class="modulo-compare-label">Valor nuevo</div>
                <input v-model.number="nuevoModulo" type="number" min="1" class="form-control modulo-input" placeholder="Ej: 1400" />
              </div>
            </div>

            <!-- % cambio -->
            <div v-if="moduloActual?.valor && nuevoModulo && nuevoModulo !== moduloActual.valor" class="modulo-diff">
              <i class="bi bi-arrow-right me-1"></i>
              <span :class="cambioPct >= 0 ? 'text-success' : 'text-danger'">
                ${{ moduloActual.valor.toLocaleString('es-AR') }} → ${{ Number(nuevoModulo).toLocaleString('es-AR') }}
                ({{ cambioPct >= 0 ? '+' : '' }}{{ cambioPct }}%)
              </span>
            </div>

            <!-- Nota -->
            <div class="modulo-nota">
              <i class="bi bi-info-circle me-1"></i>
              Los presupuestos ya emitidos conservan el valor con el que fueron calculados al momento de su emisión.
            </div>

            <!-- Historial -->
            <div class="modulo-historial-toggle" @click="toggleHistorial">
              <i class="bi bi-clock-history me-1"></i>
              Historial de cambios
              <i :class="showHistorial ? 'bi bi-chevron-up' : 'bi bi-chevron-down'" class="ms-1" style="font-size:0.72rem"></i>
            </div>
            <div v-if="showHistorial" class="modulo-historial-list">
              <div v-if="historialLoading" class="text-muted text-center py-2" style="font-size:0.82rem">Cargando...</div>
              <template v-else-if="historial.length">
                <div v-for="(h, i) in historial" :key="i" class="modulo-historial-item">
                  <strong>${{ h.valor.toLocaleString('es-AR') }}</strong>
                  <span class="text-muted">{{ formatFecha(h.fecha) }}</span>
                  <span v-if="h.usuario" class="text-muted" style="font-size:0.76rem">{{ h.usuario }}</span>
                </div>
              </template>
              <div v-else class="text-muted" style="font-size:0.82rem">Sin historial.</div>
            </div>
          </div>
          <div class="modal-footer" style="gap:8px">
            <button type="button" class="btn btn-secondary" style="flex:1" @click="cerrarModal">Cancelar</button>
            <button
              type="button"
              class="btn btn-primary"
              style="flex:1"
              :disabled="!nuevoModulo || nuevoModulo <= 0 || guardando"
              @click="actualizarModulo"
            >
              {{ guardando ? 'Aplicando...' : 'Aplicar nuevo valor' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue';
import api from '@/api.js';

export default {
  props: {
    moduloActual: { type: Object, default: null },
  },
  emits: ['modulo-actualizado'],
  setup(props, { emit }) {
    const nuevoModulo     = ref(null);
    const mostrarModal    = ref(false);
    const error           = ref('');
    const success         = ref('');
    const guardando       = ref(false);
    const showHistorial   = ref(false);
    const historial       = ref([]);
    const historialLoading = ref(false);

    const cambioPct = computed(() => {
      if (!props.moduloActual?.valor || !nuevoModulo.value) return 0;
      return Math.round(((nuevoModulo.value - props.moduloActual.valor) / props.moduloActual.valor) * 100);
    });

    const formatFecha = (iso) => {
      if (!iso) return '—';
      return new Date(iso).toLocaleDateString('es-AR', { day: '2-digit', month: '2-digit', year: 'numeric' });
    };

    const abrirModal = () => {
      nuevoModulo.value  = null;
      error.value        = '';
      success.value      = '';
      showHistorial.value = false;
      historial.value    = [];
      mostrarModal.value = true;
    };

    const cerrarModal = () => { mostrarModal.value = false; };

    const toggleHistorial = async () => {
      showHistorial.value = !showHistorial.value;
      if (showHistorial.value && historial.value.length === 0) {
        historialLoading.value = true;
        try {
          const res = await api.get('/aranceles/historial_modulo/');
          historial.value = res.data;
        } catch { historial.value = []; }
        finally   { historialLoading.value = false; }
      }
    };

    const actualizarModulo = async () => {
      if (!nuevoModulo.value || nuevoModulo.value <= 0) return;
      guardando.value = true;
      error.value = '';
      try {
        await api.post('/aranceles/actualizar_modulo/', { nuevo_valor: nuevoModulo.value });
        success.value = 'Módulo actualizado correctamente.';
        emit('modulo-actualizado');
        setTimeout(() => { success.value = ''; cerrarModal(); }, 1500);
      } catch (err) {
        error.value = err.response?.data?.error || 'Error al contactar al servidor.';
        setTimeout(() => { error.value = ''; }, 3000);
      } finally { guardando.value = false; }
    };

    return {
      nuevoModulo, mostrarModal, error, success, guardando,
      showHistorial, historial, historialLoading,
      cambioPct, formatFecha,
      abrirModal, cerrarModal, toggleHistorial, actualizarModulo,
    };
  },
};
</script>

<style scoped>
.modulo-wrapper { display: inline-flex; align-items: center; gap: 10px; }
.modulo-info { font-size: 0.82rem; color: #6c757d; white-space: nowrap; }
.modulo-fecha { color: #6c757d; font-size: 0.82rem; }

/* Modal */
.modal { display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.5); z-index: 1050; }
.modal.show { display: flex; align-items: center; justify-content: center; }

/* Compare section */
.modulo-compare {
  display: flex;
  align-items: center;
  gap: 16px;
  background: #f8f9fa;
  border-radius: 8px;
  padding: 14px 16px;
  margin-bottom: 12px;
}
.modulo-compare-col    { flex: 1; }
.modulo-compare-label  { font-size: 0.72rem; color: #6c757d; text-transform: uppercase; letter-spacing: 0.04em; margin-bottom: 4px; }
.modulo-compare-value  { font-size: 1.25rem; font-weight: 700; color: #212529; }
.modulo-compare-arrow  { font-size: 1.1rem; color: #adb5bd; flex-shrink: 0; }
.modulo-input          { font-size: 1rem; font-weight: 600; }

.modulo-diff { font-size: 0.84rem; margin-bottom: 12px; }

.modulo-nota {
  font-size: 0.8rem;
  color: #6c757d;
  background: #fff8e1;
  border-left: 3px solid #ffc107;
  padding: 8px 10px;
  border-radius: 0 4px 4px 0;
  margin-bottom: 12px;
}

/* Historial */
.modulo-historial-toggle {
  display: inline-flex;
  align-items: center;
  font-size: 0.82rem;
  color: #026290;
  cursor: pointer;
  margin-bottom: 6px;
  user-select: none;
}
.modulo-historial-toggle:hover { text-decoration: underline; }

.modulo-historial-list {
  background: #f8f9fa;
  border-radius: 6px;
  padding: 6px 10px;
  max-height: 160px;
  overflow-y: auto;
}
.modulo-historial-item {
  display: flex;
  gap: 10px;
  font-size: 0.8rem;
  padding: 4px 0;
  border-bottom: 1px solid #e9ecef;
}
.modulo-historial-item:last-child { border-bottom: none; }
</style>
