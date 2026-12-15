<template>
  <div>
    <div>
      <div class="button-container">
        <button class="btn btn-primary btn-toolbar" @click="mostrarFormulario">+ Data Servicio</button>
      </div>

      <div class="modal" :class="{ 'show': mostrarModal }" id="modalNuevoDataServicio">
        <div class="modal-dialog-a4">
          <div class="modal-content">
            <div class="modal-header">
              <h1 class="modal-title fs-5 fw-bold">Nuevo Data Servicio</h1>
              <button type="button" class="btn-close" @click="intentarCerrar" aria-label="Close"></button>
            </div>

            <div class="modal-body">
              <form @submit.prevent novalidate>

                <div class="mb-3">
                  <label class="form-label text-left">Fecha</label>
                  <div class="nc-fecha">{{ fechaVisible }}</div>
                </div>

                <!-- N° Presupuesto (selector con búsqueda) -->
                <div class="mb-3">
                  <label for="nro_presupuesto" class="form-label text-left">N° Presupuesto <span class="nc-req">*</span></label>
                  <div class="nc-combo">
                    <input id="nro_presupuesto" ref="presInputRef" type="text" autocomplete="off"
                           class="nc-input" :class="{ 'nc-invalid': erroresDS.presupuesto }"
                           role="combobox" :aria-expanded="listaPresAbierta" aria-autocomplete="list"
                           placeholder="Buscar por N°, solicitante o área..."
                           v-model="busquedaPres"
                           @click="abrirListaPres"
                           @input="onInputPres"
                           @keydown="onKeyPres"
                           @blur="cerrarListaPres" />
                    <ul v-if="listaPresAbierta" class="nc-list" role="listbox">
                      <li v-for="(p, i) in presFiltrados" :key="p.nro_presupuesto"
                          role="option" :class="{ active: i === presActivo }"
                          @mousedown.prevent="elegirPres(p)" @mousemove="presActivo = i">
                        <strong>{{ p.nro_presupuesto }}</strong> · {{ p.nombre_solicitante }}<template v-if="p.area_tematica"> · {{ formatArea(p.area_tematica) }}</template>
                      </li>
                      <li v-if="cargandoPres" class="nc-list-empty">Cargando presupuestos...</li>
                      <li v-else-if="errorPres" class="nc-list-empty">{{ errorPres }}</li>
                      <li v-else-if="presFiltrados.length === 0" class="nc-list-empty">No hay presupuestos que coincidan</li>
                    </ul>
                  </div>
                  <div v-if="presElegido" class="nc-hint">
                    Solicitante: {{ presElegido.nombre_solicitante }}<template v-if="presElegido.area_tematica"> · Área: {{ formatArea(presElegido.area_tematica) }}</template>
                  </div>
                  <div v-if="erroresDS.presupuesto" class="nc-error">{{ erroresDS.presupuesto }}</div>
                </div>

                <div class="mb-3">
                  <label for="obra" class="form-label text-left">Obra</label>
                  <input v-model="nuevoDataServicio.obra" type="text" class="nc-input" id="obra" maxlength="255" autocomplete="off" />
                </div>

                <div class="mb-3">
                  <label for="muestras" class="form-label text-left">Muestras <span class="nc-req">*</span></label>
                  <textarea v-model="nuevoDataServicio.muestras" id="muestras" rows="3"
                            class="nc-input nc-textarea" :class="{ 'nc-invalid': erroresDS.muestras }"
                            @input="autoAjustar($event); erroresDS.muestras = null"></textarea>
                  <div v-if="erroresDS.muestras" class="nc-error">{{ erroresDS.muestras }}</div>
                </div>

                <div class="mb-3">
                  <label for="plazo_estimado" class="form-label text-left">Plazo Estimado <span class="nc-req">*</span></label>
                  <div class="nc-stepper-row">
                    <div class="nc-stepper" :class="{ 'nc-invalid': erroresDS.plazo }">
                      <button type="button" class="nc-step" tabindex="-1" aria-label="Disminuir"
                              :disabled="!(nuevoDataServicio.plazo_estimado > 1)" @click="cambiarEntero('plazo_estimado', -1, 'plazo')">−</button>
                      <input id="plazo_estimado" type="number" min="1" step="1" inputmode="numeric"
                             class="nc-stepper-input"
                             :value="nuevoDataServicio.plazo_estimado ?? ''" placeholder="Ej. 10"
                             @keydown="bloquearNoNumericos"
                             @input="onEnteroInput('plazo_estimado', $event); erroresDS.plazo = null"
                             @blur="onEnteroBlur('plazo_estimado')" />
                      <button type="button" class="nc-step" tabindex="-1" aria-label="Aumentar" @click="cambiarEntero('plazo_estimado', 1, 'plazo')">+</button>
                    </div>
                    <span class="nc-unit-out">días</span>
                  </div>
                  <div v-if="erroresDS.plazo" class="nc-error">{{ erroresDS.plazo }}</div>
                </div>

                <div class="mb-3">
                  <label for="cant_numLabs" class="form-label text-left">Cantidad N° Laboratorios <span class="nc-req">*</span></label>
                  <div class="nc-stepper-row">
                    <div class="nc-stepper" :class="{ 'nc-invalid': erroresDS.cant_numLabs }">
                      <button type="button" class="nc-step" tabindex="-1" aria-label="Disminuir"
                              :disabled="!(nuevoDataServicio.cant_numLabs > 1)" @click="cambiarEntero('cant_numLabs', -1, 'cant_numLabs')">−</button>
                      <input id="cant_numLabs" type="number" min="1" step="1" inputmode="numeric"
                             class="nc-stepper-input"
                             :value="nuevoDataServicio.cant_numLabs ?? ''" placeholder="Ej. 3"
                             @keydown="bloquearNoNumericos"
                             @input="onEnteroInput('cant_numLabs', $event); erroresDS.cant_numLabs = null"
                             @blur="onEnteroBlur('cant_numLabs')" />
                      <button type="button" class="nc-step" tabindex="-1" aria-label="Aumentar" @click="cambiarEntero('cant_numLabs', 1, 'cant_numLabs')">+</button>
                    </div>
                  </div>
                  <div v-if="erroresDS.cant_numLabs" class="nc-error">{{ erroresDS.cant_numLabs }}</div>
                </div>

                <div class="mb-3">
                  <label for="email_factura" class="form-label text-left">Email factura</label>
                  <input v-model.trim="nuevoDataServicio.email_factura" type="email" id="email_factura"
                         class="nc-input" :class="{ 'nc-invalid': erroresDS.email_factura }"
                         maxlength="100" placeholder="email@ejemplo.com" autocomplete="off"
                         @blur="validarEmail('email_factura')" @input="erroresDS.email_factura = null" />
                  <div v-if="erroresDS.email_factura" class="nc-error">{{ erroresDS.email_factura }}</div>
                </div>

                <div class="mb-3">
                  <label for="email_informe_tecnico" class="form-label text-left">Email informe técnico</label>
                  <input v-model.trim="nuevoDataServicio.email_informe_tecnico" type="email" id="email_informe_tecnico"
                         class="nc-input" :class="{ 'nc-invalid': erroresDS.email_informe_tecnico }"
                         maxlength="100" placeholder="email@ejemplo.com" autocomplete="off"
                         @blur="validarEmail('email_informe_tecnico')" @input="erroresDS.email_informe_tecnico = null" />
                  <div v-if="erroresDS.email_informe_tecnico" class="nc-error">{{ erroresDS.email_informe_tecnico }}</div>
                </div>

                <!-- Concepto de Facturación (selección múltiple) -->
                <div class="mb-3">
                  <label class="form-label text-left" id="lbl-concepto">Concepto de Facturación</label>
                  <div class="nc-combo">
                    <div class="nc-input nc-multi" @click="enfocarBusquedaConcepto">
                      <span v-for="c in conceptosSeleccionados" :key="c.id" class="nc-chip">
                        {{ c.nombre }}
                        <button type="button" class="nc-chip-x" tabindex="-1" :aria-label="'Quitar ' + c.nombre"
                                @mousedown.prevent @click.stop="quitarConcepto(c)">×</button>
                      </span>
                      <input id="concepto_facturacion" ref="conceptoInputRef" type="text" autocomplete="off"
                             class="nc-multi-input"
                             role="combobox" aria-labelledby="lbl-concepto" :aria-expanded="listaConceptoAbierta"
                             :placeholder="conceptosSeleccionados.length === 0 ? 'Seleccionar...' : ''"
                             v-model="busquedaConcepto"
                             @focus="abrirListaConcepto"
                             @input="onInputConcepto"
                             @keydown="onKeyConcepto"
                             @blur="cerrarListaConcepto" />
                      <i class="bi bi-chevron-down nc-caret"></i>
                    </div>
                    <ul v-if="listaConceptoAbierta" class="nc-list" role="listbox" aria-multiselectable="true">
                      <li v-for="(c, i) in conceptosFiltrados" :key="c.id" role="option"
                          :class="{ active: i === conceptoActivo }"
                          @mousedown.prevent="toggleConcepto(c)" @mousemove="conceptoActivo = i">
                        <span class="nc-check" :class="{ on: estaSeleccionado(c) }"><i v-if="estaSeleccionado(c)" class="bi bi-check-lg"></i></span>
                        {{ c.nombre }}
                      </li>
                      <li v-if="catalogoConceptos.length === 0" class="nc-list-empty">No hay conceptos cargados</li>
                      <li v-else-if="conceptosFiltrados.length === 0" class="nc-list-empty">Ningún concepto coincide</li>
                    </ul>
                  </div>
                </div>

                <div class="mb-3">
                  <label for="observaciones" class="form-label text-left">Observaciones</label>
                  <textarea v-model="nuevoDataServicio.observaciones" id="observaciones" rows="2" maxlength="255"
                            class="nc-input nc-textarea" @input="autoAjustar($event)"></textarea>
                </div>

                <div v-if="errorGuardar" class="nc-alert">{{ errorGuardar }}</div>
              </form>
            </div>

            <div class="nc-footer">
              <button type="button" class="btn-modal-secundario" :disabled="guardando" @click="intentarCerrar">Cancelar</button>
              <button type="button" class="btn-modal-confirmar" :disabled="guardando" @click="crearDataServicio">
                <span v-if="guardando" class="spinner-border spinner-border-sm me-2"></span>
                {{ guardando ? 'Guardando…' : 'Guardar' }}
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Confirmación de descarte (va después del formulario para quedar encima) -->
      <div class="modal" :class="{ 'show': mostrarConfirmDescartar }">
        <div class="modal-dialog">
          <div class="modal-content">
            <div class="modal-header">
              <h4 class="modal-title">Hay cambios sin guardar</h4>
              <button type="button" class="btn-close" @click="mostrarConfirmDescartar = false" aria-label="Close"></button>
            </div>
            <div class="modal-body">
              <p class="mb-0" style="font-size:14px; color:#444;">Si salís ahora, se pierde lo que cargaste.</p>
            </div>
            <div class="nc-footer">
              <button type="button" class="btn-modal-secundario nc-btn-descartar" @click="descartar">Descartar</button>
              <button ref="btnSeguirEditando" type="button" class="btn-modal-confirmar" @click="mostrarConfirmDescartar = false">Seguir editando</button>
            </div>
          </div>
        </div>
      </div>

      <div class="alert alert-success" role="alert" v-if="showSuccessAlert">
        ¡Éxito! El Data Servicio se ha creado correctamente.
      </div>

    </div>
  </div>
</template>

<script>
import api from '@/api.js';
import { ref, computed, onMounted, nextTick } from 'vue';

const ORDEN_CAMPOS = [
  ['presupuesto', 'nro_presupuesto'],
  ['muestras', 'muestras'],
  ['plazo', 'plazo_estimado'],
  ['cant_numLabs', 'cant_numLabs'],
  ['email_factura', 'email_factura'],
  ['email_informe_tecnico', 'email_informe_tecnico'],
];
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const TLD_ERRONEOS = ['con', 'cmo', 'vom', 'ocm'];

const normalizar = (s) => (s || '').toString().normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const formatArea = (a) => a ? a.replace(/_/g, ' ').replace(/\w\S*/g, t => t.charAt(0).toUpperCase() + t.substr(1).toLowerCase()) : '';
const vacioANull = (v) => {
  const t = (v ?? '').toString().trim();
  return t === '' ? null : t;
};
const nuevoForm = (fecha) => ({
  fecha_dataServicio: fecha,
  obra: null,
  muestras: null,
  plazo_estimado: null,
  cant_numLabs: null,
  observaciones: null,
  email_factura: null,
  email_informe_tecnico: null,
});

export default {
  setup() {
    const nuevoDataServicio = ref(nuevoForm(null));
    const mostrarModal = ref(false);
    const mostrarConfirmDescartar = ref(false);
    const btnSeguirEditando = ref(null);
    const showSuccessAlert = ref(false);
    const erroresDS = ref({});
    const guardando = ref(false);
    const errorGuardar = ref('');
    const presInputRef = ref(null);

    const fechaVisible = computed(() => {
      const f = nuevoDataServicio.value.fecha_dataServicio;
      if (!f) return '';
      const [y, m, d] = f.split('-');
      return `${d}/${m}/${y}`;
    });

    // ── Selector de presupuesto ────────────────────────────────
    const sugerencias = ref([]);
    const cargandoPres = ref(false);
    const errorPres = ref('');
    const busquedaPres = ref('');
    const presElegido = ref(null);
    const listaPresAbierta = ref(false);
    const presActivo = ref(0);

    const presLabel = (p) => `${p.nro_presupuesto} · ${p.nombre_solicitante}${p.area_tematica ? ' · ' + formatArea(p.area_tematica) : ''}`;

    const presFiltrados = computed(() => {
      const q = presElegido.value ? '' : normalizar(busquedaPres.value).trim();
      if (!q) return sugerencias.value;
      const tokens = q.split(/\s+/);
      return sugerencias.value.filter(p => {
        const t = normalizar(`${p.nro_presupuesto} ${p.nombre_solicitante} ${formatArea(p.area_tematica)}`);
        return tokens.every(k => t.includes(k));
      });
    });

    const mostrarListaVisible = () => {
      nextTick(() => {
        const el = document.querySelector('#modalNuevoDataServicio .nc-list');
        if (el) el.scrollIntoView({ block: 'nearest' });
      });
    };

    const abrirListaPres = () => {
      listaPresAbierta.value = true;
      mostrarListaVisible();
    };
    const cerrarListaPres = () => { listaPresAbierta.value = false; };

    const onInputPres = () => {
      presElegido.value = null;
      nuevoDataServicio.value.nro_presupuesto = null;
      erroresDS.value.presupuesto = null;
      presActivo.value = 0;
      abrirListaPres();
    };

    const elegirPres = (p) => {
      presElegido.value = p;
      busquedaPres.value = presLabel(p);
      nuevoDataServicio.value.nro_presupuesto = p.nro_presupuesto;
      erroresDS.value.presupuesto = null;
      listaPresAbierta.value = false;
    };

    const moverPres = (delta) => {
      const n = presFiltrados.value.length;
      if (!n) return;
      presActivo.value = (presActivo.value + delta + n) % n;
      nextTick(() => {
        const el = document.querySelector('#modalNuevoDataServicio .nc-list li.active');
        if (el) el.scrollIntoView({ block: 'nearest' });
      });
    };

    const onKeyPres = (e) => {
      if (e.key === 'Escape') {
        if (listaPresAbierta.value) {
          e.preventDefault();
          e.stopPropagation();
          cerrarListaPres();
        }
        return;
      }
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        if (!listaPresAbierta.value) abrirListaPres(); else moverPres(1);
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        if (!listaPresAbierta.value) abrirListaPres(); else moverPres(-1);
      } else if (e.key === 'Enter') {
        e.preventDefault();
        if (listaPresAbierta.value && presFiltrados.value[presActivo.value]) elegirPres(presFiltrados.value[presActivo.value]);
      }
    };

    const cargarPresupuestos = () => {
      cargandoPres.value = true;
      errorPres.value = '';
      api.get('/encurso/buscar_presupuestos/')
        .then(res => { sugerencias.value = res.data; })
        .catch(error => {
          console.error('Error al buscar presupuestos:', error);
          errorPres.value = 'No se pudieron cargar los presupuestos.';
        })
        .finally(() => { cargandoPres.value = false; });
    };

    // ── Conceptos de facturación (múltiple) ────────────────────
    const catalogoConceptos = ref([]);
    const conceptosSeleccionados = ref([]);
    const listaConceptoAbierta = ref(false);
    const conceptoActivo = ref(0);

    const busquedaConcepto = ref('');
    const conceptoInputRef = ref(null);

    const conceptosFiltrados = computed(() => {
      const q = normalizar(busquedaConcepto.value).trim();
      if (!q) return catalogoConceptos.value;
      const tokens = q.split(/\s+/);
      return catalogoConceptos.value.filter(c => {
        const t = normalizar(c.nombre);
        return tokens.every(k => t.includes(k));
      });
    });

    const estaSeleccionado = (c) => conceptosSeleccionados.value.some(x => x.id === c.id);
    const toggleConcepto = (c) => {
      if (estaSeleccionado(c)) conceptosSeleccionados.value = conceptosSeleccionados.value.filter(x => x.id !== c.id);
      else conceptosSeleccionados.value = [...conceptosSeleccionados.value, c];
      busquedaConcepto.value = '';
      conceptoActivo.value = 0;
    };
    const quitarConcepto = (c) => {
      conceptosSeleccionados.value = conceptosSeleccionados.value.filter(x => x.id !== c.id);
    };
    const abrirListaConcepto = () => {
      listaConceptoAbierta.value = true;
      mostrarListaVisible();
    };
    const cerrarListaConcepto = () => {
      listaConceptoAbierta.value = false;
      busquedaConcepto.value = '';
    };
    const onInputConcepto = () => {
      conceptoActivo.value = 0;
      abrirListaConcepto();
    };
    const enfocarBusquedaConcepto = () => {
      if (conceptoInputRef.value) conceptoInputRef.value.focus();
      abrirListaConcepto();
    };
    const onKeyConcepto = (e) => {
      const n = conceptosFiltrados.value.length;
      if (e.key === 'Escape') {
        if (listaConceptoAbierta.value) {
          e.preventDefault();
          e.stopPropagation();
          cerrarListaConcepto();
        }
        return;
      }
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        if (!listaConceptoAbierta.value) { abrirListaConcepto(); return; }
        if (!n) return;
        conceptoActivo.value = (conceptoActivo.value + (e.key === 'ArrowDown' ? 1 : -1) + n) % n;
        nextTick(() => {
          const el = document.querySelector('#modalNuevoDataServicio .nc-list li.active');
          if (el) el.scrollIntoView({ block: 'nearest' });
        });
      } else if (e.key === 'Enter') {
        e.preventDefault();
        if (listaConceptoAbierta.value && conceptosFiltrados.value[conceptoActivo.value]) toggleConcepto(conceptosFiltrados.value[conceptoActivo.value]);
      } else if (e.key === 'Backspace' && !busquedaConcepto.value && conceptosSeleccionados.value.length > 0) {
        quitarConcepto(conceptosSeleccionados.value[conceptosSeleccionados.value.length - 1]);
      }
    };

    const fetchCatalogoConceptos = () => {
      api.get('/aranceles/conceptos/').then(res => { catalogoConceptos.value = res.data; }).catch(() => {});
    };

    // ── Campos numéricos y de texto ────────────────────────────
    const bloquearNoNumericos = (e) => {
      if (['e', 'E', '+', '-', '.', ','].includes(e.key)) e.preventDefault();
    };
    const onEnteroInput = (campo, e) => {
      const limpio = String(e.target.value).replace(/\D/g, '');
      nuevoDataServicio.value[campo] = limpio === '' ? null : Number(limpio);
      if (e.target.value !== limpio) e.target.value = limpio;
    };
    const onEnteroBlur = (campo) => {
      const v = nuevoDataServicio.value[campo];
      if (v !== null && v < 1) nuevoDataServicio.value[campo] = 1;
    };
    const cambiarEntero = (campo, delta, claveError) => {
      const actual = nuevoDataServicio.value[campo] || 0;
      nuevoDataServicio.value[campo] = Math.max(1, actual + delta);
      erroresDS.value[claveError] = null;
    };

    const autoAjustar = (e) => {
      const el = e.target;
      el.style.height = 'auto';
      el.style.height = Math.min(el.scrollHeight + 2, 220) + 'px';
    };

    const validarEmail = (campo) => {
      const valor = (nuevoDataServicio.value[campo] || '').trim();
      if (!valor) { erroresDS.value[campo] = null; return; }
      if (!EMAIL_RE.test(valor)) {
        erroresDS.value[campo] = 'Ingresá un email válido (ej: nombre@dominio.com).';
        return;
      }
      const tld = valor.split('.').pop().toLowerCase();
      if (TLD_ERRONEOS.includes(tld)) {
        erroresDS.value[campo] = 'Revisá la terminación del email: ¿quisiste escribir ".com"?';
        return;
      }
      erroresDS.value[campo] = null;
    };

    // ── Apertura, cierre y descarte ────────────────────────────
    const hayCambios = computed(() => {
      const f = nuevoDataServicio.value;
      return !!(presElegido.value || busquedaPres.value.trim() || vacioANull(f.obra) || vacioANull(f.muestras) ||
        f.plazo_estimado || f.cant_numLabs || vacioANull(f.observaciones) ||
        vacioANull(f.email_factura) || vacioANull(f.email_informe_tecnico) ||
        conceptosSeleccionados.value.length > 0);
    });

    const mostrarFormulario = () => {
      const today = new Date();
      const mm = String(today.getMonth() + 1).padStart(2, '0');
      const dd = String(today.getDate()).padStart(2, '0');
      nuevoDataServicio.value = nuevoForm(`${today.getFullYear()}-${mm}-${dd}`);
      conceptosSeleccionados.value = [];
      busquedaConcepto.value = '';
      erroresDS.value = {};
      errorGuardar.value = '';
      guardando.value = false;
      busquedaPres.value = '';
      presElegido.value = null;
      listaPresAbierta.value = false;
      listaConceptoAbierta.value = false;
      mostrarConfirmDescartar.value = false;
      cargarPresupuestos();
      mostrarModal.value = true;
      nextTick(() => {
        document.querySelectorAll('#modalNuevoDataServicio textarea').forEach(t => { t.style.height = ''; });
        if (presInputRef.value) presInputRef.value.focus();
      });
    };

    const cerrarModal = () => {
      mostrarModal.value = false;
      mostrarConfirmDescartar.value = false;
      listaPresAbierta.value = false;
      listaConceptoAbierta.value = false;
    };

    const intentarCerrar = () => {
      if (guardando.value) return;
      if (hayCambios.value) {
        mostrarConfirmDescartar.value = true;
        // Foco en la opción segura: un Enter sin pensar no pierde el formulario
        nextTick(() => { if (btnSeguirEditando.value) btnSeguirEditando.value.focus(); });
        return;
      }
      cerrarModal();
    };

    const descartar = () => { cerrarModal(); };

    // ── Guardado ───────────────────────────────────────────────
    const enfocarPrimerError = () => {
      nextTick(() => {
        const par = ORDEN_CAMPOS.find(([clave]) => erroresDS.value[clave]);
        if (!par) return;
        const el = document.getElementById(par[1]);
        if (!el) return;
        el.scrollIntoView({ block: 'center', behavior: 'smooth' });
        el.focus({ preventScroll: true });
      });
    };

    const crearDataServicio = () => {
      if (guardando.value) return;
      const f = nuevoDataServicio.value;
      const errs = {};
      if (!presElegido.value) {
        errs.presupuesto = busquedaPres.value.trim() ? 'Seleccioná un presupuesto de la lista.' : 'Seleccioná un presupuesto.';
      }
      if (!vacioANull(f.muestras)) errs.muestras = 'Ingresá las muestras.';
      if (!f.plazo_estimado) errs.plazo = 'Ingresá el plazo estimado en días.';
      if (!f.cant_numLabs) errs.cant_numLabs = 'Ingresá la cantidad de laboratorios (mínimo 1).';
      erroresDS.value = errs;
      validarEmail('email_factura');
      validarEmail('email_informe_tecnico');
      if (ORDEN_CAMPOS.some(([clave]) => erroresDS.value[clave])) {
        enfocarPrimerError();
        return;
      }

      const payload = {
        fecha_dataServicio: f.fecha_dataServicio,
        nro_presupuesto: presElegido.value.nro_presupuesto,
        obra: vacioANull(f.obra),
        muestras: f.muestras.trim(),
        plazo_estimado: f.plazo_estimado,
        cant_numLabs: f.cant_numLabs,
        observaciones: vacioANull(f.observaciones),
        email_factura: vacioANull(f.email_factura),
        email_informe_tecnico: vacioANull(f.email_informe_tecnico),
      };

      guardando.value = true;
      errorGuardar.value = '';
      api.post('/encurso/crear_dataServicio/', payload)
        .then(async response => {
          const nroDS = response.data.nro_dataServicio;
          if (conceptosSeleccionados.value.length > 0 && nroDS) {
            try {
              await api.patch(`/encurso/actualizar_conceptos_ds/${nroDS}/`, {
                conceptos_facturacion: conceptosSeleccionados.value.map(c => c.id),
              });
            } catch (e) {
              console.error('Error asignando conceptos:', e);
            }
          }
          guardando.value = false;
          cerrarModal();
          nextTick(() => document.dispatchEvent(new CustomEvent('encurso-refresh')));
          showSuccessAlert.value = true;
          setTimeout(() => { showSuccessAlert.value = false; }, 3000);
        })
        .catch(error => {
          console.error('Error al guardar el Data Servicio:', error);
          guardando.value = false;
          errorGuardar.value = 'No se pudo guardar el Data Servicio. Revisá los datos e intentá de nuevo.';
        });
    };

    onMounted(fetchCatalogoConceptos);

    return {
      nuevoDataServicio, mostrarModal, mostrarConfirmDescartar, btnSeguirEditando, showSuccessAlert,
      erroresDS, guardando, errorGuardar, presInputRef, fechaVisible,
      sugerencias, cargandoPres, errorPres, busquedaPres, presElegido, listaPresAbierta, presActivo,
      presFiltrados, formatArea, abrirListaPres, cerrarListaPres, onInputPres, elegirPres, onKeyPres,
      catalogoConceptos, conceptosSeleccionados, listaConceptoAbierta, conceptoActivo,
      busquedaConcepto, conceptoInputRef, conceptosFiltrados,
      estaSeleccionado, toggleConcepto, quitarConcepto, abrirListaConcepto, cerrarListaConcepto,
      onInputConcepto, enfocarBusquedaConcepto, onKeyConcepto,
      bloquearNoNumericos, onEnteroInput, onEnteroBlur, cambiarEntero, autoAjustar, validarEmail,
      mostrarFormulario, intentarCerrar, descartar, crearDataServicio,
    };
  }
};
</script>

<style scoped>
.nc-req { color: #dc3545; }
.nc-fecha { font-size: 0.9rem; color: #8a939b; padding: 2px 0; }

.nc-input {
  display: block;
  width: 100%;
  height: 38px;
  padding: 6px 12px;
  font-size: 0.9rem;
  line-height: 1.4;
  color: #212529;
  background: #fff;
  border: 1px solid #ced4da;
  border-radius: 6px;
  outline: none;
  box-sizing: border-box;
  transition: border-color 0.15s, box-shadow 0.15s;
}
.nc-input::placeholder { color: #b4bbc2; opacity: 1; }
.nc-input:focus,
.nc-multi:focus-within,
.nc-stepper:focus-within {
  border-color: #026290;
  box-shadow: 0 0 0 2px rgba(2, 98, 144, 0.15);
}
.nc-input.nc-invalid,
.nc-stepper.nc-invalid { border-color: #dc3545; }
.nc-input.nc-invalid:focus,
.nc-stepper.nc-invalid:focus-within { box-shadow: 0 0 0 2px rgba(220, 53, 69, 0.15); }

.nc-textarea { height: auto; resize: vertical; overflow-y: auto; }

.nc-stepper-input::-webkit-outer-spin-button,
.nc-stepper-input::-webkit-inner-spin-button { -webkit-appearance: none; margin: 0; }
.nc-stepper-input { -moz-appearance: textfield; appearance: textfield; }
.nc-stepper-row { display: flex; align-items: center; gap: 8px; }
.nc-unit-out { font-size: 0.88rem; color: #8a939b; }

.nc-stepper {
  display: flex; align-items: stretch; height: 38px; width: 140px;
  border: 1px solid #ced4da; border-radius: 6px; background: #fff; overflow: hidden;
  transition: border-color 0.15s, box-shadow 0.15s;
}
.nc-stepper-input {
  flex: 1; min-width: 0; border: none; outline: none; text-align: center;
  font-size: 0.9rem; color: #212529; background: transparent;
}
.nc-step {
  width: 38px; border: none; background: #eef1f4; color: #026290;
  font-size: 1.2rem; font-weight: 600; line-height: 1; cursor: pointer; transition: background 0.15s;
}
.nc-step:first-child { border-right: 1px solid #ced4da; }
.nc-step:last-child { border-left: 1px solid #ced4da; }
.nc-step:hover:not(:disabled) { background: #dfe6ec; }
.nc-step:disabled { color: #9aa4ad; cursor: not-allowed; }
.nc-stepper-input::placeholder { color: #b4bbc2; opacity: 1; font-size: 0.82rem; }
.nc-btn-descartar { color: #b02a37; border-color: #e3b4b9; }
.nc-btn-descartar:hover:not(:disabled) { border-color: #b02a37; background: #fdf3f4; }

.nc-combo { position: relative; }
.nc-list {
  position: absolute; left: 0; right: 0; top: calc(100% + 4px); z-index: 20;
  margin: 0; padding: 4px 0; list-style: none;
  max-height: 220px; overflow-y: auto;
  background: #fff; border: 1px solid #ced4da; border-radius: 6px;
  box-shadow: 0 6px 18px rgba(0, 0, 0, 0.12);
}
.nc-list li { padding: 7px 12px; font-size: 0.88rem; color: #343a40; cursor: pointer; display: flex; align-items: center; gap: 8px; }
.nc-list li.active { background: #eef4f8; }
.nc-list li.nc-list-empty { color: #8a939b; cursor: default; background: transparent; }

.nc-multi {
  height: auto; min-height: 38px; display: flex; flex-wrap: wrap; align-items: center;
  gap: 6px; padding: 4px 34px 4px 8px; cursor: text; position: relative;
}
.nc-multi-input {
  flex: 1; min-width: 90px; height: 28px; padding: 0 4px;
  border: none; outline: none; background: transparent;
  font-size: 0.9rem; color: #212529;
}
.nc-multi-input::placeholder { color: #b4bbc2; opacity: 1; }
.nc-chip {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 2px 4px 2px 9px; font-size: 0.82rem; color: #343a40;
  background: #eef1f4; border: 1px solid #dde2e6; border-radius: 4px;
}
.nc-chip-x {
  border: none; background: transparent; color: #6c757d; cursor: pointer;
  font-size: 1rem; line-height: 1; padding: 0 4px; border-radius: 3px;
}
.nc-chip-x:hover { color: #dc3545; background: #e3e7ea; }
.nc-caret { position: absolute; right: 12px; top: 50%; transform: translateY(-50%); font-size: 13px; color: #6c757d; pointer-events: none; }
.nc-check {
  width: 16px; height: 16px; flex-shrink: 0; border: 1.5px solid #adb5bd; border-radius: 3px;
  display: inline-flex; align-items: center; justify-content: center; background: #fff;
}
.nc-check.on { background: #026290; border-color: #026290; color: #fff; }
.nc-check .bi { font-size: 12px; }

.nc-hint { margin-top: 4px; font-size: 0.8rem; color: #8a939b; }
.nc-error { color: #dc3545; font-size: 0.82rem; margin-top: 4px; }
.nc-alert {
  padding: 8px 12px; font-size: 0.88rem; color: #842029;
  background: #f8d7da; border: 1px solid #f5c2c7; border-radius: 6px;
}

.nc-footer {
  display: flex; justify-content: flex-end; gap: 8px;
  padding-top: 12px; margin-top: 8px; border-top: 1px solid #dee2e6;
}
.btn-modal-confirmar, .btn-modal-secundario {
  width: 130px; height: 38px; justify-content: center;
  border-radius: 6px; font-size: 0.9rem; cursor: pointer;
  display: inline-flex; align-items: center; transition: background 0.15s, border-color 0.15s;
}
.btn-modal-confirmar { background: #026290; color: #fff; border: none; font-weight: 600; }
.btn-modal-confirmar:hover:not(:disabled) { background: #014f73; }
.btn-modal-secundario { background: #fff; color: #444; border: 1.5px solid #ccc; }
.btn-modal-secundario:hover:not(:disabled) { border-color: #888; background: #f8f9fa; }
.btn-modal-confirmar:disabled, .btn-modal-secundario:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
