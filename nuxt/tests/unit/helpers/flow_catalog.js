// El catálogo de status tal como lo sirve `GET /flow/statuses/`, volcado de
// `api/flow/seed.py` por `python manage.py dump_flow_catalog` (sin
// `admin_targets`: el test que los necesita los declara sobre su copia). Un
// test del backend falla si el fixture se queda atrás del seed; nunca se
// edita a mano.
import rows from '../fixtures/flow_catalog.json'

// Catálogo como lo guarda el store (`byName`), una copia nueva por llamada
// para que un test pueda alterarla sin contaminar a otro.
export function seedCatalog() {
  const map = {}
  for (const row of rows) map[row.name] = structuredClone(row)
  return map
}
