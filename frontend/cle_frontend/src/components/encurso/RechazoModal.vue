<template>
  <div class="modal" :class="{ show: visible }">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">{{ titulo }}</h5>
          <button type="button" class="btn-close" @click="$emit('cerrar')"></button>
        </div>

        <div class="modal-body">
          <p v-if="ayuda" class="rz-ayuda">{{ ayuda }}</p>

          <!-- Destino -->
          <template v-if="destinos.length">
            <div class="rz-label">Enviar de vuelta a</div>
            <div class="rz-opciones">
              <template v-for="d in destinos" :key="d.value">
                <label class="rz-opcion" :class="{ 'rz-opcion--sel': destino === d.value }">
                  <input type="radio" :checked="destino === d.value" @change="$emit('update:destino', d.value)">
                  <span>{{ d.label }}</span>
                </label>
                <!-- Qué se rechaza: inmediatamente debajo de "Área" -->
                <div v-if="mostrarTipos && d.value === valorArea && destino === d.value" class="rz-sub">
                  <div class="rz-sub-titulo">¿Qué se rechaza?</div>
                  <div class="rz-tipo">
                    <label class="rz-check">
                      <input type="checkbox" :checked="tipoInforme" @change="$emit('update:tipoInforme', $event.target.checked)">
                      <span>{{ labelInforme }}</span>
                    </label>
                    <textarea v-if="tipoInforme" class="form-control rz-textarea" rows="3" :value="nota"
                              placeholder="Motivo: describí qué hay que corregir en el informe..."
                              @input="$emit('update:nota', $event.target.value)"></textarea>
                  </div>
                  <div class="rz-tipo">
                    <label class="rz-check">
                      <input type="checkbox" :checked="tipoRegistros" @change="$emit('update:tipoRegistros', $event.target.checked)">
                      <span>Registros de ensayo</span>
                    </label>
                    <textarea v-if="tipoRegistros" class="form-control rz-textarea" rows="3" :value="notaRegistros"
                              placeholder="Motivo: describí qué hay que corregir en los registros..."
                              @input="$emit('update:notaRegistros', $event.target.value)"></textarea>
                  </div>
                </div>
              </template>
            </div>
          </template>

          <!-- Sin destino (rechazo del área principal): solo qué se rechaza -->
          <template v-else-if="conTipo && !tipoFijo">
            <div class="rz-label">¿Qué se rechaza?</div>
            <div class="rz-sub rz-sub--plano">
              <div class="rz-tipo">
                <label class="rz-check">
                  <input type="checkbox" :checked="tipoInforme" @change="$emit('update:tipoInforme', $event.target.checked)">
                  <span>{{ labelInforme }}</span>
                </label>
                <textarea v-if="tipoInforme" class="form-control rz-textarea" rows="3" :value="nota"
                          placeholder="Motivo: describí qué debe corregir el inter-área en el informe..."
                          @input="$emit('update:nota', $event.target.value)"></textarea>
              </div>
              <div class="rz-tipo">
                <label class="rz-check">
                  <input type="checkbox" :checked="tipoRegistros" @change="$emit('update:tipoRegistros', $event.target.checked)">
                  <span>Registros de ensayo</span>
                </label>
                <textarea v-if="tipoRegistros" class="form-control rz-textarea" rows="3" :value="notaRegistros"
                          placeholder="Motivo: describí qué debe corregir el inter-área en los registros..."
                          @input="$emit('update:notaRegistros', $event.target.value)"></textarea>
              </div>
            </div>
          </template>

          <!-- Motivo único -->
          <div v-if="!mostrarTipos && !(conTipo && !tipoFijo && !destinos.length)" class="rz-motivo">
            <div v-if="tipoFijo" class="rz-ayuda" style="margin-bottom:8px;">
              Rechazando: <strong>{{ tipoFijo === 'informe' ? labelInforme : 'Registros de ensayo' }}</strong>
            </div>
            <label class="rz-label" :for="idNota">Motivo del rechazo</label>
            <textarea :id="idNota" class="form-control rz-textarea" rows="4" :value="nota"
                      placeholder="Describí los cambios necesarios..."
                      @input="$emit('update:nota', $event.target.value)"></textarea>
          </div>

          <p v-if="error" class="rz-error">{{ error }}</p>
        </div>

        <div class="modal-footer gap-2">
          <button type="button" class="btn-modal-secundario" @click="$emit('cerrar')">Cancelar</button>
          <button type="button" class="btn-modal-rechazar" @click="$emit('confirmar')">{{ confirmLabel }}</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'RechazoModal',
  props: {
    visible: { type: Boolean, default: false },
    titulo: { type: String, required: true },
    ayuda: { type: String, default: 'El informe volverá al paso que elijas.' },
    destinos: { type: Array, default: () => [] },
    destino: { type: String, default: null },
    valorArea: { type: String, default: 'area' },
    conTipo: { type: Boolean, default: false },
    tipoFijo: { type: String, default: null },
    tipoInforme: { type: Boolean, default: false },
    tipoRegistros: { type: Boolean, default: false },
    labelInforme: { type: String, default: 'Informe del área' },
    nota: { type: String, default: '' },
    notaRegistros: { type: String, default: '' },
    error: { type: String, default: '' },
    confirmLabel: { type: String, default: 'Rechazar' },
    idNota: { type: String, default: 'rz-nota' },
  },
  emits: ['cerrar', 'confirmar', 'update:destino', 'update:tipoInforme', 'update:tipoRegistros', 'update:nota', 'update:notaRegistros'],
  computed: {
    // Se piden tipos solo cuando el destino es el área (o si no hay destino que elegir)
    mostrarTipos() {
      return this.conTipo && !this.tipoFijo && this.destinos.length > 0 && this.destino === this.valorArea;
    },
  },
};
</script>

<style scoped>
.rz-ayuda { margin: 0 0 14px; font-size: 13px; color: #5F6B7A; }
.rz-label { display: block; margin: 0 0 8px; font-size: 13px; font-weight: 600; color: #1F2933; }
.rz-opciones { display: flex; flex-direction: column; gap: 8px; margin-bottom: 16px; }
.rz-opcion {
  display: flex; align-items: center; gap: 10px; margin: 0; cursor: pointer;
  padding: 9px 12px; border: 1px solid #C5CED8; border-radius: 8px;
  font-size: 14px; color: #1F2933; background: #fff;
}
.rz-opcion:hover { border-color: #026290; }
.rz-opcion--sel { border-color: #026290; background: #EEF5FA; }
.rz-opcion input { accent-color: #026290; }
.rz-sub { margin: -2px 0 2px 14px; padding: 10px 12px; border-left: 3px solid #026290; background: #F4F6F8; border-radius: 0 8px 8px 0; }
.rz-sub--plano { margin: 0 0 14px; }
.rz-sub-titulo { font-size: 12px; color: #5F6B7A; margin-bottom: 6px; }
.rz-tipo + .rz-tipo { margin-top: 8px; }
.rz-check { display: flex; align-items: center; gap: 8px; margin: 0; cursor: pointer; font-size: 14px; color: #1F2933; }
.rz-check input { accent-color: #026290; width: 16px; height: 16px; }
.rz-textarea { margin-top: 6px; font-size: 14px; border-color: #C5CED8; }
.rz-textarea:focus { border-color: #026290; box-shadow: none; }
.rz-motivo { margin-top: 4px; }
.rz-error { margin: 10px 0 0; font-size: 13px; color: #B02A37; }
</style>
