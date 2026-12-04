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
      <div class="toolbar-right">
        <div class="col-picker-wrap" ref="colPickerRef">
          <button class="btn-toolbar-icon" @click="showColPicker = !showColPicker" title="Columnas visibles">
            <i class="bi bi-layout-three-columns"></i>
          </button>
          <div v-if="showColPicker" class="col-picker-dropdown">
            <div class="col-picker-title">Columnas visibles</div>
            <label v-for="(col, key) in cols" :key="key" class="col-picker-item">
              <input type="checkbox" v-model="col.visible" />
              <span>{{ col.label }}</span>
            </label>
          </div>
        </div>
        <button class="btn-toolbar-icon" @click="printTable" title="Imprimir">
          <i class="bi bi-printer"></i>
        </button>
        <slot name="acciones" />
      </div>
    </div>

    <!-- Encabezado solo visible al imprimir -->
    <div class="print-header">
      <div class="print-header-top">
        <span class="print-header-title">Libro de Aranceles</span>
        <span class="print-header-date">{{ printDate }}</span>
      </div>
      <div class="print-header-filters">
        <span v-if="filterArea">Área: <strong>{{ filterArea }}</strong></span>
        <span v-if="filterServicio">Servicio: <strong>"{{ filterServicio }}"</strong></span>
        <span v-if="filterNorma">Norma: <strong>"{{ filterNorma }}"</strong></span>
        <span v-if="moduleValue">Módulo: <strong>${{ moduleValue.toLocaleString('es-AR') }}</strong></span>
        <span>{{ sortedData.length }} servicios</span>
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
          <col v-if="cols.nro.visible" class="col-nro">
          <col v-if="cols.categoria.visible" class="col-categoria">
          <col v-if="cols.subcategoria.visible" class="col-subcategoria">
          <col v-if="cols.servicio.visible" class="col-servicio">
          <col v-if="cols.norma.visible" class="col-norma">
          <col v-if="cols.valor_m.visible" class="col-valor">
          <col v-if="cols.valor_pesos.visible" class="col-valor-pesos">
          <col v-if="cols.area.visible" class="col-area">
          <col v-if="esST" class="col-acciones">
        </colgroup>
        <thead>
          <tr>
            <th v-if="cols.nro.visible" class="add-border-right sortable" @click="setSort('nro_servicio')">Nro <span class="sort-icon">{{ sortKey === 'nro_servicio' ? (sortDir === 'asc' ? '↑' : '↓') : '⇅' }}</span></th>
            <th v-if="cols.categoria.visible" class="add-border-right text-start">Categoría</th>
            <th v-if="cols.subcategoria.visible" class="add-border-right text-start">Subcategoría</th>
            <th v-if="cols.servicio.visible" class="add-border-right text-start">Servicio</th>
            <th v-if="cols.norma.visible" class="add-border-right">Norma</th>
            <th v-if="cols.valor_m.visible" class="add-border-right text-end sortable" @click="setSort('arancel')">Valor (M) <span class="sort-icon">{{ sortKey === 'arancel' ? (sortDir === 'asc' ? '↑' : '↓') : '⇅' }}</span></th>
            <th v-if="cols.valor_pesos.visible" class="add-border-right text-end">Valor ($)</th>
            <th v-if="cols.area.visible" class="add-border-right text-start">Área Temática</th>
            <th v-if="esST"></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(arancel, index) in sortedData" :key="index">
            <td v-if="cols.nro.visible" class="add-border-right">{{ arancel.nro_servicio }}</td>
            <td v-if="cols.categoria.visible" class="text-start add-border-right">{{ arancel.categoria || '—' }}</td>
            <td v-if="cols.subcategoria.visible" class="text-start add-border-right">{{ arancel.subcategoria || '—' }}</td>
            <td v-if="cols.servicio.visible" class="text-start add-border-right">{{ arancel.servicio }}</td>
            <td v-if="cols.norma.visible" class="add-border-right">{{ arancel.norma || '—' }}</td>
            <td v-if="cols.valor_m.visible" class="text-end add-border-right" :title="moduleValue ? `$${(arancel.arancel * moduleValue).toLocaleString('es-AR')}` : ''" style="cursor:pointer">{{ arancel.arancel }}</td>
            <td v-if="cols.valor_pesos.visible" class="text-end add-border-right">{{ moduleValue ? `$${(arancel.arancel * moduleValue).toLocaleString('es-AR')}` : '—' }}</td>
            <td v-if="cols.area.visible" class="text-start add-border-right">{{ formatAreaTematica(arancel.area_tematica) }}</td>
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
import { ref, reactive, computed, watch, onBeforeUnmount } from 'vue';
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

    // --- Column visibility ---
    const cols = reactive({
      nro:          { label: 'Nro',           visible: true },
      categoria:    { label: 'Categoría',     visible: true },
      subcategoria: { label: 'Subcategoría',  visible: true },
      servicio:     { label: 'Servicio',      visible: true },
      norma:        { label: 'Norma',         visible: true },
      valor_m:      { label: 'Valor (M)',     visible: true },
      valor_pesos:  { label: 'Valor ($)',     visible: false },
      area:         { label: 'Área Temática', visible: true },
    });

    const showColPicker  = ref(false);
    const colPickerRef   = ref(null);
    const closeColPicker = (e) => {
      if (colPickerRef.value && !colPickerRef.value.contains(e.target)) {
        showColPicker.value = false;
      }
    };
    watch(showColPicker, (val) => {
      if (val) document.addEventListener('mousedown', closeColPicker);
      else     document.removeEventListener('mousedown', closeColPicker);
    });

    const printDate = computed(() =>
      new Date().toLocaleDateString('es-AR', { day: '2-digit', month: '2-digit', year: 'numeric' })
    );

    const printTable = () => {
      document.body.classList.add('print-aranceles');
      const pageStyle = document.createElement('style');
      pageStyle.id = 'print-aranceles-page';
      pageStyle.textContent = '@page { size: A4 landscape; margin: 1cm; }';
      document.head.appendChild(pageStyle);
      window.print();
      const cleanup = () => {
        document.body.classList.remove('print-aranceles');
        document.getElementById('print-aranceles-page')?.remove();
        window.removeEventListener('afterprint', cleanup);
      };
      window.addEventListener('afterprint', cleanup);
    };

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

    onBeforeUnmount(() => {
      tableContainer.value?.removeEventListener('scroll', onTableScroll);
      document.removeEventListener('mousedown', closeColPicker);
    });

    return {
      esST, areaChoices,
      cols, showColPicker, colPickerRef,
      printTable, printDate,
      sortKey, sortDir, sortedData, setSort,
      filterArea, filterServicioRaw, filterNormaRaw, filterServicio, filterNorma, uniqueAreas, clearFilter,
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
  position: relative;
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
.col-valor-pesos  { width: 90px; }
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
.toolbar-right   { display: flex; align-items: center; gap: 8px; flex-shrink: 0; }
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

/* ── Column picker + print buttons ── */
.btn-toolbar-icon {
  width: 34px; height: 34px;
  border: 1px solid #ced4da; border-radius: 6px;
  background: #fff; color: #6c757d;
  display: inline-flex; align-items: center; justify-content: center;
  font-size: 0.88rem; cursor: pointer; padding: 0;
  transition: background 0.15s, color 0.15s, border-color 0.15s;
}
.btn-toolbar-icon:hover { background: #f8f9fa; color: #343a40; border-color: #adb5bd; }

.col-picker-wrap { position: relative; }
.col-picker-dropdown {
  position: absolute;
  top: calc(100% + 4px);
  right: 0;
  background: #fff;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  box-shadow: 0 4px 16px rgba(0,0,0,0.12);
  padding: 8px 0;
  min-width: 170px;
  z-index: 100;
}
.col-picker-title {
  font-size: 0.72rem;
  color: #6c757d;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  padding: 0 14px 6px;
  border-bottom: 1px solid #f0f0f0;
  margin-bottom: 4px;
}
.col-picker-item {
  display: flex; align-items: center; gap: 8px;
  padding: 5px 14px;
  font-size: 0.84rem; color: #495057;
  cursor: pointer;
  user-select: none;
}
.col-picker-item:hover { background: #f8f9fa; }
.col-picker-item input[type="checkbox"] { margin: 0; cursor: pointer; }

/* ── Print header (oculto en pantalla, visible al imprimir) ── */
.print-header { display: none; }

/* ── Scroll-to-top button ── */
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

<!-- Estilos globales solo para impresión (no scoped) -->
<style>
@media print {
  /* Ocultar chrome de la app */
  body.print-aranceles .header-fixed,
  body.print-aranceles .menu-fixed,
  body.print-aranceles .aranceles-submenu,
  body.print-aranceles .filter-bar,
  body.print-aranceles .scroll-top-btn,
  body.print-aranceles .btn-circle-edit,
  body.print-aranceles .btn-toolbar-icon,
  body.print-aranceles .modal { display: none !important; }

  /* Aplanar el layout flex a flujo de bloque natural */
  body.print-aranceles .content-wrapper {
    display: block !important;
    margin-top: 0 !important;
    padding: 0 !important;
    height: auto !important;
    overflow: visible !important;
    scrollbar-gutter: unset !important;
  }
  body.print-aranceles .aranceles-view    { display: block !important; height: auto !important; }
  body.print-aranceles .aranceles-content { display: block !important; height: auto !important; overflow: visible !important; }
  body.print-aranceles .aranceles-container { display: block !important; height: auto !important; overflow: visible !important; position: static !important; }
  body.print-aranceles .table-container   { display: block !important; overflow: visible !important; height: auto !important; max-height: none !important; }

  /* Encabezado de impresión */
  body.print-aranceles .print-header {
    display: block !important;
    margin-bottom: 10pt;
    padding-bottom: 6pt;
    border-bottom: 1pt solid #aaa;
  }
  body.print-aranceles .print-header-top {
    display: flex !important;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 3pt;
  }
  body.print-aranceles .print-header-title { font-size: 12pt; font-weight: 700; color: #000 !important; }
  body.print-aranceles .print-header-date  { font-size: 8pt; color: #555 !important; }
  body.print-aranceles .print-header-filters {
    display: flex !important;
    gap: 10pt;
    flex-wrap: wrap;
    font-size: 8pt;
    color: #333 !important;
  }

  /* Tabla */
  body.print-aranceles .aranceles-table { font-size: 8pt; width: 100% !important; }
  body.print-aranceles .aranceles-table thead th {
    position: static !important;
    box-shadow: none !important;
    background-color: #dee2e6 !important;
    color: #000 !important;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  body.print-aranceles .aranceles-table th,
  body.print-aranceles .aranceles-table td {
    padding: 3px 5px !important;
    color: #000 !important;
  }
}
</style>
