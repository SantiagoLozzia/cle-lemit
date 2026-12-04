<template>
  <div class="aranceles-container">
    <div class="filter-bar">
      <div class="toolbar-filtros">
        <select v-model="filterArea" class="filter-ctrl">
          <option value="">Todas las áreas</option>
          <option v-for="area in uniqueAreas" :key="area" :value="area">{{ area }}</option>
        </select>
        <div class="search-wrap">
          <i class="bi bi-search search-icon"></i>
          <input v-model="filterServicioRaw" type="text" placeholder="Buscar servicio..." class="filter-text" style="min-width:180px">
          <button v-if="filterServicioRaw" @click="filterServicioRaw = ''" class="filter-x" tabindex="-1">✕</button>
        </div>
        <div class="search-wrap">
          <i class="bi bi-search search-icon"></i>
          <input v-model="filterNormaRaw" type="text" placeholder="Buscar norma..." class="filter-text" style="min-width:140px">
          <button v-if="filterNormaRaw" @click="filterNormaRaw = ''" class="filter-x" tabindex="-1">✕</button>
        </div>
        <button v-if="filterArea || filterServicioRaw || filterNormaRaw" @click="clearFilter" class="filter-clear">✕ Limpiar</button>
        <span class="result-count">{{ sortedData.length }} servicios</span>
      </div>
      <div class="toolbar-acciones">
        <slot name="acciones" />
      </div>
    </div>

    <Transition name="fade">
      <button v-if="showScrollTop" class="scroll-top-btn" @click="scrollToTop" title="Volver al inicio">
        <i class="bi bi-arrow-up"></i>
      </button>
    </Transition>

    <div class="table-container" ref="tableContainer" @scroll="onTableScroll">
      <table class="table aranceles-table">
        <colgroup>
          <col class="col-nro">
          <col class="col-categoria">
          <col class="col-subcategoria">
          <col class="col-servicio">
          <col class="col-norma">
          <col class="col-valor">
          <col class="col-area">
          <col v-if="esST" class="col-acciones">
        </colgroup>
        <thead>
          <tr>
            <th class="add-border-right sortable" @click="setSort('nro_servicio')">Nro <span class="sort-icon">{{ sortKey === 'nro_servicio' ? (sortDir === 'asc' ? '↑' : '↓') : '⇅' }}</span></th>
            <th class="add-border-right text-start">Categoría</th>
            <th class="add-border-right text-start">Subcategoría</th>
            <th class="add-border-right text-start">Servicio</th>
            <th class="add-border-right">Norma</th>
            <th class="add-border-right text-end sortable" @click="setSort('arancel')">Valor (M) <span class="sort-icon">{{ sortKey === 'arancel' ? (sortDir === 'asc' ? '↑' : '↓') : '⇅' }}</span></th>
            <th class="add-border-right text-start">Área Temática</th>
            <th v-if="esST"></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(arancel, index) in sortedData" :key="index">
            <td class="add-border-right">{{ arancel.nro_servicio }}</td>
            <td class="text-start add-border-right">{{ arancel.categoria || '—' }}</td>
            <td class="text-start add-border-right">{{ arancel.subcategoria || '—' }}</td>
            <td class="text-start add-border-right">{{ arancel.servicio }}</td>
            <td class="add-border-right">{{ arancel.norma || '—' }}</td>
            <td class="text-end add-border-right" :title="moduleValue ? `$${(arancel.arancel * moduleValue).toLocaleString('es-AR')}` : ''" style="cursor:pointer">{{ arancel.arancel }}</td>
            <td class="text-start add-border-right">{{ formatAreaTematica(arancel.area_tematica) }}</td>
            <td v-if="esST" class="text-center">
              <button class="btn-circle-edit" @click="abrirEditar(arancel)" title="Editar">
                <i class="bi bi-pencil"></i>
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Modal editar arancel -->
    <div v-if="mostrarModalEditar" class="modal show" @click.self="cerrarModalEditar">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h4 class="modal-title">
              <i class="bi bi-pencil-fill me-2" style="color:#026290;"></i>
              Editar servicio #{{ servicioEnEdicion.nro_servicio }}
            </h4>
            <button type="button" class="btn-close" @click="cerrarModalEditar"></button>
          </div>
          <div class="modal-body">
            <div v-if="errorEdicion" class="alert alert-danger py-2">{{ errorEdicion }}</div>
            <div class="mb-3">
              <label class="form-label fw-semibold">Nombre del servicio</label>
              <input v-model="servicioEnEdicion.servicio" type="text" class="form-control" />
            </div>
            <div class="mb-3">
              <label class="form-label fw-semibold">Norma</label>
              <input v-model="servicioEnEdicion.norma" type="text" class="form-control" />
            </div>
            <div class="mb-3">
              <label class="form-label fw-semibold">Categoría</label>
              <input v-model="servicioEnEdicion.categoria" type="text" class="form-control" />
            </div>
            <div class="mb-3">
              <label class="form-label fw-semibold">Subcategoría</label>
              <input v-model="servicioEnEdicion.subcategoria" type="text" class="form-control" />
            </div>
            <div class="mb-3">
              <label class="form-label fw-semibold">Valor (M)</label>
              <input v-model.number="servicioEnEdicion.arancel" type="number" min="0" class="form-control" />
            </div>
            <div class="mb-3">
              <label class="form-label fw-semibold">Área Temática</label>
              <select v-model="servicioEnEdicion.area_tematica" class="form-select">
                <option v-for="opt in areaChoices" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
              </select>
            </div>
          </div>
          <div class="modal-footer" style="gap:8px">
            <button class="btn-modal-cancelar" @click="cerrarModalEditar">Cancelar</button>
            <button class="btn-modal-guardar" :disabled="guardandoEdicion" @click="guardarEdicion">
              {{ guardandoEdicion ? 'Guardando...' : 'Guardar cambios' }}
            </button>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script>
import { ref, computed, watch, onBeforeUnmount } from 'vue';
import api from '@/api.js';
import { AREAS_TEMATICAS } from '@/constants/areas.js';

const areaChoices = [
  { value: 'durabilidad',           label: 'Durabilidad' },
  { value: 'ensayos_mecanicos',     label: 'Ensayos Mecánicos' },
  { value: 'geologia',              label: 'Geología' },
  { value: 'hormigones',            label: 'Hormigones' },
  { value: 'metalurgia',            label: 'Metalurgia' },
  { value: 'patrimonio',            label: 'Patrimonio' },
  { value: 'quimica',               label: 'Química' },
  { value: 'tecnologia_vial',       label: 'Tecnología Vial' },
  { value: 'estudios_especiales',   label: 'Estudios Especiales' },
  { value: 'servicios_tecnologicos',label: 'Servicios Tecnológicos' },
  { value: 'direccion',             label: 'Dirección' },
];

export default {
  components: {},
  props: {
    data:        { type: Array,  required: true },
    moduleValue: { type: Number, default: null },
  },
  emits: ['arancel-editado'],
  setup(props, { emit }) {
    const esST = computed(() => sessionStorage.getItem('role') === 'servicios_tecnologicos');

    // --- Sorting ---
    const sortKey = ref('');
    const sortDir = ref('asc');
    const setSort = (key) => {
      if (sortKey.value === key) sortDir.value = sortDir.value === 'asc' ? 'desc' : 'asc';
      else { sortKey.value = key; sortDir.value = 'asc'; }
    };

    // --- Filters ---
    const filterArea        = ref('');
    const filterServicioRaw = ref('');
    const filterNormaRaw    = ref('');
    const filterServicio    = ref('');
    const filterNorma       = ref('');
    const uniqueAreas       = AREAS_TEMATICAS;

    let _debServ = null, _debNorm = null;
    watch(filterServicioRaw, v => { clearTimeout(_debServ); _debServ = setTimeout(() => { filterServicio.value = v; }, 250); });
    watch(filterNormaRaw,    v => { clearTimeout(_debNorm); _debNorm = setTimeout(() => { filterNorma.value    = v; }, 250); });

    const formatAreaTematica = (areaTematica) => {
      if (!areaTematica) return '—';
      return areaTematica.replace(/_/g, ' ').replace(/\w\S*/g, txt =>
        txt.charAt(0).toUpperCase() + txt.substr(1).toLowerCase()
      );
    };

    const filteredData = computed(() => props.data.filter(a => {
      const areaOk     = !filterArea.value     || formatAreaTematica(a.area_tematica) === filterArea.value;
      const servicioOk = !filterServicio.value || a.servicio.toLowerCase().includes(filterServicio.value.toLowerCase());
      const normaOk    = !filterNorma.value    || (a.norma && a.norma.toLowerCase().includes(filterNorma.value.toLowerCase()));
      return areaOk && servicioOk && normaOk;
    }));

    const sortedData = computed(() => {
      if (!sortKey.value) return filteredData.value;
      return [...filteredData.value].sort((a, b) => {
        const valA = Number.isFinite(Number(a[sortKey.value])) && sortKey.value !== 'norma'
          ? Number(a[sortKey.value]) : a[sortKey.value];
        const valB = Number.isFinite(Number(b[sortKey.value])) && sortKey.value !== 'norma'
          ? Number(b[sortKey.value]) : b[sortKey.value];
        if (valA < valB) return sortDir.value === 'asc' ? -1 : 1;
        if (valA > valB) return sortDir.value === 'asc' ? 1 : -1;
        return 0;
      });
    });

    const clearFilter = () => {
      filterArea.value        = '';
      filterServicioRaw.value = '';
      filterNormaRaw.value    = '';
      filterServicio.value    = '';
      filterNorma.value       = '';
    };

    // --- Edit ---
    const mostrarModalEditar = ref(false);
    const servicioEnEdicion  = ref({});
    const errorEdicion       = ref('');
    const guardandoEdicion   = ref(false);

    const abrirEditar = (arancel) => {
      servicioEnEdicion.value = { ...arancel };
      errorEdicion.value = '';
      mostrarModalEditar.value = true;
    };

    const cerrarModalEditar = () => {
      mostrarModalEditar.value = false;
    };

    const guardarEdicion = async () => {
      const { nro_servicio, servicio, norma, arancel, area_tematica, categoria, subcategoria } = servicioEnEdicion.value;
      if (!servicio?.trim()) { errorEdicion.value = 'El nombre del servicio es obligatorio.'; return; }
      if (arancel === null || arancel === undefined || arancel === '') { errorEdicion.value = 'El valor (M) es obligatorio.'; return; }

      guardandoEdicion.value = true;
      errorEdicion.value = '';
      try {
        await api.patch(`/aranceles/${nro_servicio}/`, { servicio, norma, arancel, area_tematica, categoria, subcategoria });
        mostrarModalEditar.value = false;
        emit('arancel-editado');
      } catch (err) {
        errorEdicion.value = err.response?.data?.detail || 'Error al guardar los cambios.';
      } finally {
        guardandoEdicion.value = false;
      }
    };

    // --- Scroll to top ---
    const tableContainer = ref(null);
    const showScrollTop  = ref(false);
    const onTableScroll  = () => { showScrollTop.value = (tableContainer.value?.scrollTop ?? 0) > 200; };
    const scrollToTop    = () => { tableContainer.value?.scrollTo({ top: 0, behavior: 'smooth' }); };
    onBeforeUnmount(() => { tableContainer.value?.removeEventListener('scroll', onTableScroll); });

    return {
      esST, areaChoices,
      sortKey, sortDir, sortedData, setSort,
      filterArea, filterServicioRaw, filterNormaRaw, uniqueAreas, clearFilter,
      formatAreaTematica,
      mostrarModalEditar, servicioEnEdicion, errorEdicion, guardandoEdicion,
      abrirEditar, cerrarModalEditar, guardarEdicion,
      tableContainer, showScrollTop, onTableScroll, scrollToTop,
    };
  }
};
</script>

<style scoped>
.aranceles-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 0;
}

.table-container {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  overflow-x: auto;
}

.aranceles-table {
  width: 100%;
  table-layout: fixed;
  border-collapse: collapse;
}

.aranceles-table thead th {
  position: sticky;
  top: 0;
  z-index: 2;
  box-shadow: 0 1px 0 rgba(255,255,255,0.25);
}

.aranceles-table td,
.aranceles-table th {
  word-wrap: break-word;
  overflow-wrap: break-word;
}

.col-nro          { width: 55px; }
.col-categoria    { width: 18%; }
.col-subcategoria { width: 18%; }
.col-norma        { width: 140px; }
.col-valor        { width: 80px; }
.col-area         { width: 14%; }
.col-acciones     { width: 44px; }

.add-border-right { border-right: 1px solid gainsboro; }

.modal {
  display: none;
  position: fixed;
  top: 0; left: 0;
  width: 100%; height: 100%;
  background-color: rgba(0,0,0,0.5);
  z-index: 1050;
}
.modal.show {
  display: flex;
  align-items: center;
  justify-content: center;
}

/* ── Filter bar ── */
.filter-bar { display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 6px 0 8px; flex-shrink: 0; }
.toolbar-filtros { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.toolbar-acciones { display: flex; align-items: center; gap: 8px; }
.aranceles-table th { font-size: 0.95rem; }

.filter-ctrl {
  height: 34px; padding: 0 28px 0 10px;
  border: 1px solid #ced4da; border-radius: 6px;
  font-size: 0.84rem; color: #495057; background: #fff;
  appearance: auto; cursor: pointer; outline: none;
}
.filter-ctrl:focus { border-color: #026290; box-shadow: 0 0 0 2px rgba(2,98,144,.15); }

/* Search input with icon + X */
.search-wrap { position: relative; display: inline-flex; align-items: center; }
.search-icon { position: absolute; left: 9px; color: #adb5bd; font-size: 0.78rem; pointer-events: none; z-index: 1; }
.filter-text {
  height: 34px;
  padding: 0 26px 0 28px;
  border: 1px solid #ced4da; border-radius: 6px;
  font-size: 0.84rem; color: #495057; background: #fff;
  outline: none; box-sizing: border-box;
}
.filter-text:focus { border-color: #026290; box-shadow: 0 0 0 2px rgba(2,98,144,.15); }
.filter-x {
  position: absolute; right: 7px;
  border: none; background: transparent;
  color: #adb5bd; cursor: pointer;
  font-size: 0.72rem; padding: 0; line-height: 1;
}
.filter-x:hover { color: #495057; }

.filter-clear {
  height: 34px; padding: 0 12px;
  border: 1px solid #ced4da; border-radius: 6px;
  font-size: 0.83rem; background: #fff; color: #6c757d;
  cursor: pointer; white-space: nowrap;
}
.filter-clear:hover { background: #f8f9fa; color: #343a40; border-color: #adb5bd; }

.result-count { font-size: 0.82rem; color: #6c757d; white-space: nowrap; font-weight: 500; }

/* ── Scroll-to-top button (posición absoluta en aranceles-container) ── */
.scroll-top-btn {
  position: absolute;
  bottom: 20px;
  right: 20px;
  width: 36px; height: 36px;
  border-radius: 50%;
  border: 1.5px solid #ced4da;
  background: #fff;
  color: #6c757d;
  display: flex; align-items: center; justify-content: center;
  font-size: 0.9rem;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(0,0,0,0.14);
  transition: background 0.15s, color 0.15s, border-color 0.15s;
  z-index: 10;
}
.scroll-top-btn:hover { background: #026290; color: #fff; border-color: #026290; }
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

/* ── Modal buttons (estilo archivar) ── */
.btn-modal-guardar {
  background: #026290; color: #fff; border: none; border-radius: 6px;
  padding: 7px 18px; font-size: 0.9rem; font-weight: 600; cursor: pointer;
  display: inline-flex; align-items: center; transition: background 0.15s;
}
.btn-modal-guardar:hover { background: #014f73; }
.btn-modal-guardar:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-modal-cancelar {
  background: #fff; color: #6c757d; border: 1px solid #dee2e6; border-radius: 6px;
  padding: 7px 18px; font-size: 0.9rem; font-weight: 500; cursor: pointer;
  display: inline-flex; align-items: center; transition: background 0.15s, border-color 0.15s;
}
.btn-modal-cancelar:hover { background: #f8f9fa; border-color: #adb5bd; color: #495057; }

/* ── Circle edit button ── */
.btn-circle-edit {
  width: 28px; height: 28px;
  border-radius: 50%;
  border: 1.5px solid #6c8ebf;
  background: #fff;
  color: #6c8ebf;
  display: inline-flex; align-items: center; justify-content: center;
  font-size: 0.72rem;
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
  padding: 0;
}
.btn-circle-edit:hover { background: #6c8ebf; color: #fff; }
</style>
