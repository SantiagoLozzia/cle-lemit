<template>
  <div class="modal" :class="{ show: visible }">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">Verificar informe emitido</h5>
          <button type="button" class="btn-close" @click="cerrar"></button>
        </div>

        <div class="modal-body">
          <p class="vi-ayuda">Ingresá el código que figura al pie del informe, subí el PDF, o las dos cosas. Si subís el archivo, se comprueba que sea idéntico al emitido.</p>

          <label class="vi-label" for="vi-codigo">Código del informe</label>
          <input id="vi-codigo" v-model="codigo" type="text" class="form-control" placeholder="Ej. 123/26-P1" @keyup.enter="verificar">

          <label class="vi-label" for="vi-archivo" style="margin-top:14px;">PDF a comprobar (opcional)</label>
          <input id="vi-archivo" ref="inputArchivo" type="file" accept=".pdf" class="form-control" @change="archivo = $event.target.files[0] || null">

          <p v-if="error" class="vi-error">{{ error }}</p>

          <div v-if="resultado" class="vi-resultado" :class="claseResultado">
            <template v-if="!resultado.encontrado">
              <strong>No encontrado.</strong> {{ resultado.mensaje }}
            </template>
            <template v-else>
              <div class="vi-titulo">
                <i :class="icono"></i>
                <span>{{ titulo }}</span>
              </div>
              <div class="vi-datos">
                <div><span>Código</span><strong>{{ resultado.codigo }}</strong></div>
                <div><span>Legajo</span><strong>{{ resultado.legajo || '—' }}</strong></div>
                <div><span>Tipo</span><strong>{{ tipoTexto }}{{ resultado.inter_area ? ' (inter-área)' : '' }}</strong></div>
              </div>
            </template>
          </div>
        </div>

        <div class="modal-footer gap-2">
          <button type="button" class="vi-btn-sec" @click="cerrar">Cerrar</button>
          <button type="button" class="vi-btn-pri" :disabled="cargando" @click="verificar">
            {{ cargando ? 'Verificando…' : 'Verificar' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '@/api.js';

export default {
  name: 'VerificarInformeModal',
  props: { visible: { type: Boolean, default: false } },
  emits: ['cerrar'],
  data() {
    return { codigo: '', archivo: null, cargando: false, error: '', resultado: null };
  },
  computed: {
    tipoTexto() {
      return ({ parcial: 'Parcial', final: 'Final', complementario: 'Complementario', resultado: 'Resultado' })[this.resultado?.tipo] || '—';
    },
    claseResultado() {
      const r = this.resultado;
      if (!r || !r.encontrado) return 'vi-resultado--mal';
      if (r.coincide === false) return 'vi-resultado--mal';
      if (r.coincide === true) return 'vi-resultado--ok';
      return r.firmado ? 'vi-resultado--info' : 'vi-resultado--aviso';
    },
    icono() {
      const c = this.claseResultado;
      return c === 'vi-resultado--ok' ? 'bi bi-patch-check-fill' : c === 'vi-resultado--mal' ? 'bi bi-x-octagon-fill' : 'bi bi-info-circle-fill';
    },
    titulo() {
      const r = this.resultado;
      if (r.coincide === true) return 'El archivo es idéntico al informe emitido';
      if (r.coincide === false) return r.firmado ? 'El archivo NO coincide con el informe emitido: fue modificado o no es el original' : 'Este informe todavía no fue firmado por Dirección';
      return r.firmado ? 'Informe emitido y firmado. Subí el PDF para comprobar que sea idéntico.' : 'Informe registrado, pero todavía no fue firmado por Dirección.';
    },
  },
  watch: {
    visible(v) { if (v) this.reiniciar(); },
  },
  methods: {
    reiniciar() {
      this.codigo = ''; this.archivo = null; this.error = ''; this.resultado = null; this.cargando = false;
      if (this.$refs.inputArchivo) this.$refs.inputArchivo.value = '';
    },
    cerrar() { this.$emit('cerrar'); },
    async verificar() {
      this.error = ''; this.resultado = null;
      if (!this.codigo.trim() && !this.archivo) { this.error = 'Ingresá el código o subí el PDF.'; return; }
      const fd = new FormData();
      if (this.codigo.trim()) fd.append('codigo', this.codigo.trim());
      if (this.archivo) fd.append('archivo', this.archivo);
      this.cargando = true;
      try {
        const res = await api.post('/encurso/verificar_informe/', fd);
        this.resultado = res.data;
      } catch (e) {
        this.error = e?.response?.data?.error || 'No se pudo verificar el informe.';
      } finally {
        this.cargando = false;
      }
    },
  },
};
</script>

<style scoped>
.vi-ayuda { margin: 0 0 14px; font-size: 13px; color: #5F6B7A; }
.vi-label { display: block; margin: 0 0 6px; font-size: 13px; font-weight: 600; color: #1F2933; }
.vi-error { margin: 10px 0 0; font-size: 13px; color: #B02A37; }
.vi-resultado { margin-top: 16px; padding: 12px 14px; border-radius: 8px; border: 1px solid; font-size: 14px; }
.vi-resultado--ok { background: #EAF6EE; border-color: #8CC9A1; color: #14532D; }
.vi-resultado--mal { background: #FBECEC; border-color: #E3A3A3; color: #7F1D1D; }
.vi-resultado--info { background: #EEF5FA; border-color: #A9C9E0; color: #0B4A6F; }
.vi-resultado--aviso { background: #FFF6E5; border-color: #F0CD8A; color: #7A4B00; }
.vi-titulo { display: flex; align-items: center; gap: 8px; font-weight: 600; margin-bottom: 10px; }
.vi-datos { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px 14px; }
.vi-datos span { display: block; font-size: 12px; opacity: .8; }
.vi-datos strong { font-size: 14px; }

/* Botones propios: el modal se usa también en Archivo, sin depender de estilos de otra pantalla */
.vi-btn-sec, .vi-btn-pri { padding: 7px 18px; min-width: 140px; justify-content: center; font-size: 0.9rem; border-radius: 6px; cursor: pointer; display: inline-flex; align-items: center; }
.vi-btn-sec { background: #fff; color: #444; border: 1.5px solid #ccc; transition: border-color .15s, background .15s; }
.vi-btn-sec:hover { border-color: #888; background: #f8f9fa; }
.vi-btn-pri { background: #026290; color: #fff; border: none; font-weight: 600; transition: background .15s; }
.vi-btn-pri:hover { background: #014f73; }
.vi-btn-pri:disabled { opacity: .5; cursor: not-allowed; }
</style>
