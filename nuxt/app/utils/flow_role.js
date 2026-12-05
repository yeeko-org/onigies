/**
 * Rol de una persona usuaria en el motor de flujo. Replica `User.is_reviewer`
 * del backend (is_superuser OR is_staff OR reviewer). Vive aparte de
 * `flowRules.js` porque lo leen los stores de flujo y de sesión, y las
 * reglas a su vez leen el store de flujo.
 */
export function flowRoleOf(user) {
  if (!user) return null
  return (user.is_superuser || user.is_staff || user.reviewer)
    ? 'reviewer' : 'ies'
}
