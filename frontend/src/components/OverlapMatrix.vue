<template>
  <div v-if="codes.length" class="overlap-matrix">
    <table>
      <thead>
        <tr>
          <th></th>
          <th v-for="(code, j) in codes" :key="code" :title="names[j]">{{ shortName(names[j], code) }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(row, i) in matrix" :key="codes[i]">
          <th :title="names[i]">{{ shortName(names[i], codes[i]) }}</th>
          <td
            v-for="(val, j) in row"
            :key="j"
            :class="cellClass(val, i, j)"
          >{{ val }}%</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
const props = defineProps({
  codes: { type: Array, default: () => [] },
  names: { type: Array, default: () => [] },
  matrix: { type: Array, default: () => [] },
})

function shortName(name, code) {
  if (!name) return code
  return name.length > 8 ? `${name.slice(0, 8)}бн` : name
}

function cellClass(val, i, j) {
  if (i === j) return 'diag'
  if (val >= 60) return 'high'
  if (val >= 40) return 'mid'
  return 'low'
}
</script>

<style scoped>
.overlap-matrix {
  overflow-x: auto;
}

table {
  border-collapse: collapse;
  font-size: 11px;
  width: 100%;
}

th, td {
  padding: 6px 8px;
  border: 1px solid var(--border);
  text-align: center;
  white-space: nowrap;
}

th {
  color: var(--text-secondary);
  font-weight: 500;
  max-width: 90px;
  overflow: hidden;
  text-overflow: ellipsis;
}

td.diag {
  background: var(--bg-elevated);
  color: var(--text-secondary);
}

td.high {
  background: rgba(239, 68, 68, 0.25);
  color: var(--red);
  font-weight: 600;
}

td.mid {
  background: rgba(245, 158, 11, 0.15);
  color: var(--gold);
}

td.low {
  color: var(--text-secondary);
}
</style>
