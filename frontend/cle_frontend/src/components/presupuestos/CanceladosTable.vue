<template>
  <div class="cancelados-container">
    <div class="table-container">
      <div class="filter-bar">
        <div class="toolbar-filtros">
          <select v-model="filterArea" class="filter-ctrl">
            <option value="">Todas las áreas</option>
            <option v-for="area in uniqueAreas" :key="area" :value="area">{{ area }}</option>
          </select>
          <div class="filter-date-range">
            <span class="fdr-label">Desde</span>
            <input type="date" v-model="filterDesde" class="fdr-input">
            <span class="fdr-sep"></span>
            <span class="fdr-label">Hasta</span>
            <input type="date" v-model="filterHasta" class="fdr-input">
          </div>
          <button v-if="filterArea || filterDesde || filterHasta" @click="clearFilters" class="filter-clear">✕ Limpiar</button>
        </div>
      </div>
      <table class="table presupuestos-table">
        <thead>
          <tr>
            <th class="sortable" @click="setSort('nro_presupuesto')">Nro <span class="sort-icon">{{ sortKey === 'nro_presupuesto' ? (sortDir === 'asc' ? '↑' : '↓') : '⇅' }}</span></th>
            <th class="sortable" @click="setSort('fecha_presupuesto')">Fecha <span class="sort-icon">{{ sortKey === 'fecha_presupuesto' ? (sortDir === 'asc' ? '↑' : '↓') : '⇅' }}</span></th>
            <th>Solicitante</th>
            <th>Area Tematica</th>
            <th>Estado</th>
            <th>Motivo</th>
            <th>ST-01 Presupuesto</th>
            <th>Acciones</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(presupuesto, index) in sortedPresupuestos" :key="index">
            <td>{{ presupuesto.nro_presupuesto }}</td>
            <td>{{ presupuesto.fecha }}</td>
            <td class="text-left">{{ presupuesto.nombre_solicitante }}</td>
            <td>{{ presupuesto.area_tematica }}</td>
            <td>{{ presupuesto.estado_presupuesto }}</td>
            <td class="text-left motivo-cell" :title="presupuesto.motivo_descarte_label">{{ presupuesto.motivo_descarte_label || '—' }}</td>
            <td>
              <button class="pres-icon-btn" @click="abrirPresupuesto(presupuesto.nro_presupuesto)" title="Ver ST-01 Presupuesto">
                <i class="bi bi-file-earmark-check"></i>
              </button>
            </td>
            <td>
              <button @click="abrirModalReactivar(presupuesto)" class="btn btn-sm btn-outline-success" title="Reactivar presupuesto">
                <i class="bi bi-arrow-counterclockwise"></i>
              </button>
            </td>
          </tr>
          <!-- Fila para mensaje cuando no hay datos -->
          <tr v-if="presupuestos.length === 0" class="no-results">
            <td colspan="8">No hay resultados para mostrar</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>

  <!-- Modal para mostrar Presupuesto -->
  <div class="modal" :class="{ 'show': mostrarModalPresupuesto}" id="mostrarModalPresupuesto">
      <div class="modal-dialog-a4">
        <div class="modal-content">
          <!-- Modal Header -->
          <div class="modal-header" style="flex-direction: column; align-items: stretch; gap: 6px;">
            <ISOHeader :config="configFormularioPresupuesto" :versionDoc="versionPresupuesto" />
            <div class="d-flex justify-content-end gap-2 no-print">
              <button type="button" class="btn btn-sm btn-outline-secondary" @click="imprimirPresupuesto" title="Imprimir / Guardar como PDF">
                <i class="bi bi-printer"></i>
              </button>
              <button type="button" class="btn-close" @click="cerrarModalPresupuesto" aria-label="Close"></button>
            </div>
          </div>
          <!-- Modal Body -->
          <div class="modal-body">
            <form class="was-validated">
              <div class="d-flex justify-content-between align-items-center mb-3">
                  <h1 class="modal-title fs-5 fw-bold">Presupuesto N° {{ nroPresupuesto }}</h1>
                  <div class="text-right">
                      <span class="d-block"><strong>CUIT: 33-68485414-9</strong></span>
                      <span class="d-block"><strong>I.V.A.: Exento</strong></span>
                      <span class="d-block"><strong>Ingresos Brutos: Exento</strong></span>
                      <span class="d-block"><strong>Ganancias: Exento</strong></span>
                  </div>
              </div>

              <div class="mb-3">
                <label class="form-label text-left">Fecha:</label>
                <span><strong>{{ fechaPresupuesto }}</strong></span>
              </div>

              <div class="mb-3">
                <label class="form-label text-left">Solicitante:</label>
                <span><strong>{{ solicitantePresupuesto }}</strong> (COD {{ nroSolicitantePresupuesto }})</span>
              </div>

              <div class="mb-3">
                <label class="form-label text-left">Contacto:</label>
                <span><strong>{{ contactoPresupuesto }}</strong></span>
              </div>

              <div class="mb-3">
                <label class="form-label text-left">Area Temática:</label>
                <span><strong>{{ areaPresupuesto }}</strong></span>
              </div>

              <div class="mb-3">
                <table class="table">
                  <thead>
                    <tr>
                      <th class="text-center">Cod.</th>
                      <th class="text-center">Nombre Servicio</th>
                      <th class="text-center">Norma</th>
                      <th class="text-center">Cantidad</th>
                      <th class="text-center">Subtotal</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="detalle in detallesPresupuesto" :key="detalle.nro_servicio">
                      <td class="text-center">{{ detalle.nro_servicio }}</td>
                      <td class="text-left">{{ detalle.nombre_servicio }}</td>
                      <td class="text-center">{{ detalle.norma }}</td>
                      <td class="text-center">{{ detalle.cant }}</td>
                      <td class="text-right">{{ formatArancel(detalle.subtotal) }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>

              <div class="d-flex flex-column align-items-end mb-3">
                  <div class="mb-3">
                      <label class="form-label">SubTotal:</label>
                      <span><strong>{{ subTotalPresupuesto }}</strong></span>
                  </div>

                  <div v-if="descuentoPresupuesto > 0" class="mb-3">
                      <label class="form-label">Descuento:</label>
                      <span><strong>{{ descuentoPresupuesto }}%</strong></span>
                  </div>

                  <div class="mb-3">
                      <label class="form-label">Total:</label>
                      <span><strong>{{ arancelPresupuesto }}</strong></span>
                  </div>
              </div>

              <hr> <!-- Línea horizontal para separar del contenido de arriba -->

              <div>
                  <span class="d-block fs-7"><strong>Notas:</strong></span>
                  <span class="d-block fs-7">Los presupuestos tienen una validez de 30 días</span>
                  <span class="d-block fs-7">El valor cotizado es con IVA incluido</span>
              </div>

              <hr> <!-- Línea horizontal para separar del contenido de arriba -->
              
              <div class="mb-3">
                <label for="observacionesPresupuesto" class="form-label text-left">Observaciones:</label>
                <input v-model="observacionesPresupuesto" type="text" class="form-control" id="observacionesPresupuesto" name="observacionesPresupuesto" readonly />
              </div>

              <div v-if="motivoDescartePresupuesto" class="mb-3">
                <label class="form-label text-left fw-bold text-danger">Motivo de descarte:</label>
                <p class="form-control-plaintext border rounded px-2 py-1">{{ motivoDescartePresupuesto }}</p>
              </div>

            </form>
          </div>
          <!-- Historial de revisiones del formulario -->
          <div v-if="configFormularioPresupuesto.revisiones && configFormularioPresupuesto.revisiones.length" class="revision-history-wrapper">
            <table class="revision-history-table">
              <thead>
                <tr>
                  <th colspan="4" class="revision-title">Historial de Revisiones</th>
                </tr>
                <tr>
                  <th>Versión</th>
                  <th>Fecha</th>
                  <th>Descripción</th>
                  <th>Aprobado por</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="rev in configFormularioPresupuesto.revisiones" :key="rev.version">
                  <td class="text-center">{{ rev.version }}</td>
                  <td class="text-center">{{ rev.fecha }}</td>
                  <td>{{ rev.descripcion }}</td>
                  <td>{{ rev.aprobado_por }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <!-- Modal Footer -->
          <div class="modal-footer-a4">
            <div class="footer-image"></div>
          </div>
        </div>
      </div>
    </div>

  <!-- Modal Reactivar Presupuesto -->
  <div class="modal" :class="{ 'show': mostrarModalReactivar }" @click.self="cerrarModalReactivar">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header" style="border-bottom: 2px solid #026290;">
          <h4 class="modal-title"><i class="bi bi-arrow-counterclockwise me-2" style="color:#026290;"></i>Reactivar Presupuesto N° {{ presupuestoAReactivar?.nro_presupuesto }}</h4>
          <button type="button" class="btn-close" @click="cerrarModalReactivar"></button>
        </div>
        <div class="modal-body">
          <p class="mb-2" style="font-size:14px; color:#444;">
            ¿Querés volver este presupuesto al estado <strong>Nuevo</strong>?
          </p>
          <p class="text-muted mb-0" style="font-size:0.78rem;">
            <i class="bi bi-info-circle me-1"></i>El presupuesto volverá a la solapa <strong>Nuevos</strong>.
          </p>
        </div>
        <div class="modal-footer gap-2">
          <button @click="cerrarModalReactivar" class="btn-modal-secundario" :disabled="reactivando">Cancelar</button>
          <button @click="confirmarReactivar" class="btn-modal-confirmar" :disabled="reactivando">
            <span v-if="reactivando" class="spinner-border spinner-border-sm me-1"></span>
            Reactivar
          </button>
        </div>
      </div>
    </div>
  </div>

</template>

<script>
import { ref, computed, onMounted } from 'vue';
import api from '@/api.js';
import { AREAS_TEMATICAS } from '@/constants/areas.js';
import ISOHeader from '@/components/ISOHeader.vue';

export default {
  components: { ISOHeader },
  setup() {
      const presupuestos = ref([]);

      const sortKey = ref('');
      const sortDir = ref('asc');
      const sortedPresupuestos = computed(() => {
        if (!sortKey.value) return filteredPresupuestos.value;
        return [...filteredPresupuestos.value].sort((a, b) => {
          const valA = sortKey.value === 'nro_presupuesto' ? Number(a[sortKey.value]) : a[sortKey.value];
          const valB = sortKey.value === 'nro_presupuesto' ? Number(b[sortKey.value]) : b[sortKey.value];
          if (valA < valB) return sortDir.value === 'asc' ? -1 : 1;
          if (valA > valB) return sortDir.value === 'asc' ? 1 : -1;
          return 0;
        });
      });
      const setSort = (key) => {
        if (sortKey.value === key) sortDir.value = sortDir.value === 'asc' ? 'desc' : 'asc';
        else { sortKey.value = key; sortDir.value = 'asc'; }
      };

      const filterArea = ref('');
      const filterDesde = ref('');
      const filterHasta = ref('');

      const uniqueAreas = AREAS_TEMATICAS;

      const filteredPresupuestos = computed(() => presupuestos.value.filter(p => {
        const areaOk = !filterArea.value || p.area_tematica === filterArea.value;
        const desdeOk = !filterDesde.value || p.fecha_presupuesto >= filterDesde.value;
        const hastaOk = !filterHasta.value || p.fecha_presupuesto <= filterHasta.value;
        return areaOk && desdeOk && hastaOk;
      }));

      const clearFilters = () => { filterArea.value = ''; filterDesde.value = ''; filterHasta.value = ''; };

      const nroPresupuesto = ref();
      const fechaPresupuesto = ref();
      const nroSolicitantePresupuesto = ref();
      const solicitantePresupuesto = ref();
      const contactoPresupuesto = ref();
      const telefonoPresupuesto = ref();
      const telefono2Presupuesto = ref();
      const emailPresupuesto = ref();
      const email2Presupuesto = ref();
      const areaPresupuesto = ref();
      const subTotalPresupuesto = ref();
      const descuentoPresupuesto = ref();
      const arancelPresupuesto = ref();
      const observacionesPresupuesto = ref();
      const motivoDescartePresupuesto = ref('');
      const detallesPresupuesto = ref();
      const versionPresupuesto = ref('01');
      const configFormularioPresupuesto = ref({ nombre: '', codigo: '', version_actual: '', fecha_version_actual: '', revisiones: [] });

      const mostrarModalPresupuesto = ref(false);

      const fetchPresupuestos = async () => {
          try {
          const response = await api.get('/presupuestos/cancelados/');
          presupuestos.value = response.data.map(presupuesto => ({
              ...presupuesto,
              fecha: formatDate(presupuesto.fecha_presupuesto),
              area_tematica: formatAreaTematica(presupuesto.area_tematica),
              estado_presupuesto: formatEstadoPresupuesto(presupuesto.estado_presupuesto),
          }));
          } catch (error) {
          console.error('Error al obtener presupuestos:', error);
          }
      };
      
      // Función para formatear el campo fecha
      const formatDate = (dateString) => {
          const [year, month, day] = dateString.split('-');
          return `${day}/${month}/${year}`;
      };

      // Función para formatear el campo area_tematica
      const formatAreaTematica = (areaTematica) => {
          return areaTematica.replace(/_/g, ' ').replace(/\w\S*/g, function(txt){return txt.charAt(0).toUpperCase() + txt.substr(1).toLowerCase();});
      };

      // Función para formatear el campo estado_presupuesto
      const formatEstadoPresupuesto = (estadoPresupuesto) => {
          return estadoPresupuesto.replace(/_/g, ' ').replace(/\w\S*/g, function(txt){return txt.charAt(0).toUpperCase() + txt.substr(1).toLowerCase();});
      };

      const abrirPresupuesto = async (nro_presupuesto) => {
        try {
          const [resPresupuesto, resConfig] = await Promise.all([
            api.get(`/presupuestos/obtener_presupuesto/${nro_presupuesto}/`),
            api.get('/encurso/config_formulario/presupuesto/'),
          ]);
          const { nro_presupuesto: nro, fecha_presupuesto, contacto, telefono, telefono2, email, email2, area_tematica, subtotal, descuento, arancel_presupuesto, observaciones, nro_solicitante, nombre_solicitante, detalles_presupuesto, version_formulario } = resPresupuesto.data;
          nroPresupuesto.value = nro;
          fechaPresupuesto.value = formatDate(fecha_presupuesto);
          nroSolicitantePresupuesto.value = nro_solicitante;
          solicitantePresupuesto.value = nombre_solicitante;
          contactoPresupuesto.value = contacto;
          telefonoPresupuesto.value = telefono;
          telefono2Presupuesto.value = telefono2;
          emailPresupuesto.value = email;
          email2Presupuesto.value = email2;
          areaPresupuesto.value = formatAreaTematica(area_tematica);
          subTotalPresupuesto.value = formatArancel(subtotal);
          descuentoPresupuesto.value = descuento;
          arancelPresupuesto.value = formatArancel(arancel_presupuesto);
          observacionesPresupuesto.value = observaciones;
          motivoDescartePresupuesto.value = resPresupuesto.data.motivo_descarte || '';
          detallesPresupuesto.value = detalles_presupuesto;
          versionPresupuesto.value = version_formulario || '01';
          configFormularioPresupuesto.value = resConfig.data;
          mostrarModalPresupuesto.value = true;
        } catch (error) {
          console.error('Error al obtener los datos del presupuesto:', error);
        }
      };

      const cerrarModalPresupuesto = () => {
        mostrarModalPresupuesto.value = false;
      };

      const imprimirPresupuesto = () => { window.print(); };

      const formatArancel = (arancel) => {
          // Verificar si arancel es numérico
          if (!isNaN(arancel)) {
              // Convertir a número entero y formatear con signo $ y separación de miles
              return '$ ' + parseFloat(arancel).toLocaleString('es-AR', { minimumFractionDigits: 0, maximumFractionDigits: 0 });
          } else {
              // Si no es numérico, devolver el valor sin formato
              return arancel;
          }
      };

      const mostrarModalReactivar = ref(false);
      const presupuestoAReactivar = ref(null);
      const reactivando = ref(false);

      const abrirModalReactivar = (presupuesto) => {
          presupuestoAReactivar.value = presupuesto;
          mostrarModalReactivar.value = true;
      };

      const cerrarModalReactivar = () => {
          if (reactivando.value) return;
          mostrarModalReactivar.value = false;
          presupuestoAReactivar.value = null;
      };

      const confirmarReactivar = async () => {
          if (!presupuestoAReactivar.value) return;
          reactivando.value = true;
          try {
              const response = await api.put(`/presupuestos/actualizar_estado/${presupuestoAReactivar.value.nro_presupuesto}/`, {
                  estado_presupuesto: 'en_espera',
              });
              if (response.status === 200) {
                  await fetchPresupuestos();
              }
              reactivando.value = false;
              cerrarModalReactivar();
          } catch (error) {
              console.error('Error al reactivar el presupuesto:', error);
              reactivando.value = false;
          }
      };

      onMounted(fetchPresupuestos); // Utilizamos onMounted para llamar a fetchPresupuestos en la creación del componente
  
      return {
        presupuestos,
        sortKey, sortDir, sortedPresupuestos, setSort,
        filterArea, filterDesde, filterHasta, uniqueAreas, clearFilters,
        nroPresupuesto,
        fechaPresupuesto,
        contactoPresupuesto,
        telefonoPresupuesto,
        telefono2Presupuesto,
        emailPresupuesto,
        email2Presupuesto,
        areaPresupuesto,
        subTotalPresupuesto,
        descuentoPresupuesto,
        arancelPresupuesto,
        nroSolicitantePresupuesto,
        solicitantePresupuesto,
        observacionesPresupuesto,
        motivoDescartePresupuesto,
        detallesPresupuesto,
        versionPresupuesto,
        configFormularioPresupuesto,
        formatDate,
        formatAreaTematica,
        formatArancel,
        mostrarModalPresupuesto,
        cerrarModalPresupuesto,
        imprimirPresupuesto,
        abrirPresupuesto,
        mostrarModalReactivar,
        presupuestoAReactivar,
        reactivando,
        abrirModalReactivar,
        cerrarModalReactivar,
        confirmarReactivar,
      };
  }
};
</script>

<style scoped>
.motivo-cell {
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>

<style scoped>
.table-container {
  margin-top: 0;
}
.menu {
  position: absolute;
  z-index: 1;
  background-color: #fff;
  border: 1px solid #ced4da;
  padding: 5px;
  margin-top: -50px;
  border-radius: 5px;
}
.menu select {
  width: auto;
  padding: 6px 25px;
  font-size: 14px;
}
.acciones {
  position: relative;
}

.table tbody tr.no-results td {
  text-align: center; /* Centrar el texto en la celda */
  color: #6c757d; /* Color gris para el texto */
  border-bottom: none; /* Eliminar la línea inferior */
  padding: 50px; /* Ajustar el padding según sea necesario */
  font-size: 2rem; /* Tamaño de la letra, ajustar según sea necesario */
}

.info-separado {
  margin-bottom: 1rem; /* Espacio entre los bloques */
}

.info-contenedor {
  display: flex;
  flex-wrap: wrap; /* Para permitir que los elementos se envuelvan si no caben en una línea */
}

.info-contenedor span {
  margin-right: 1rem;
}

.revision-history-wrapper {
  padding: 0 1rem 0.5rem;
}

.revision-history-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.72rem;
  margin-top: 12px;
}

.revision-history-table th,
.revision-history-table td {
  border: 1px solid #aaa;
  padding: 3px 6px;
  text-align: left;
  vertical-align: middle;
}

.revision-history-table th {
  background-color: #e8f0f7 !important;
  color: #333 !important;
  font-weight: 600;
}

.revision-title {
  text-align: center !important;
  font-weight: 700;
  background-color: #cfe0f0 !important;
  color: #1a3a5c !important;
  padding: 4px !important;
  font-size: 0.75rem;
}
.filter-bar { display: flex; align-items: center; padding: 16px 0 10px; }
.toolbar-filtros { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.filter-ctrl { height: 36px; padding: 0 28px 0 10px; border: 1px solid #ced4da; border-radius: 6px; font-size: 0.84rem; color: #495057; background: #fff; appearance: auto; cursor: pointer; outline: none; }
.filter-ctrl:focus { border-color: #026290; box-shadow: 0 0 0 2px rgba(2,98,144,.15); }
.filter-date-range { display: flex; align-items: center; height: 36px; border: 1px solid #ced4da; border-radius: 6px; background: #fff; padding: 0 10px; gap: 7px; }
.filter-date-range:focus-within { border-color: #026290; box-shadow: 0 0 0 2px rgba(2,98,144,.15); }
.fdr-label { font-size: 0.78rem; color: #6c757d; white-space: nowrap; user-select: none; }
.fdr-sep { width: 1px; height: 55%; background: #ced4da; flex-shrink: 0; }
.fdr-input { border: none; outline: none; font-size: 0.83rem; color: #495057; background: transparent; height: 100%; padding: 0; min-width: 110px; }
.filter-clear { height: 36px; padding: 0 12px; border: 1px solid #ced4da; border-radius: 6px; font-size: 0.83rem; background: #fff; color: #6c757d; cursor: pointer; white-space: nowrap; }
.filter-clear:hover { background: #f8f9fa; color: #343a40; border-color: #adb5bd; }
.pres-icon-btn { width: 30px; height: 30px; border-radius: 50%; border: 1.5px solid #026290; background: white; color: #026290; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; font-size: 13px; padding: 0; transition: background 0.15s, color 0.15s; }
.pres-icon-btn:hover { background: #026290; color: white; }
.presupuestos-table th { font-size: 0.95rem; }
.btn-modal-confirmar { background: #026290; color: #fff; border: none; border-radius: 6px; padding: 7px 18px; font-size: 0.9rem; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; transition: background 0.15s; }
.btn-modal-confirmar:hover { background: #014f73; }
.btn-modal-confirmar:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-modal-secundario { background: #fff; color: #444; border: 1.5px solid #ccc; border-radius: 6px; padding: 7px 18px; font-size: 0.9rem; cursor: pointer; display: inline-flex; align-items: center; transition: border-color 0.15s, background 0.15s; }
.btn-modal-secundario:hover { border-color: #888; background: #f8f9fa; }
.btn-modal-secundario:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
