# Reglas locales de recuperación

Los flujos de Planta, Cosecha, Movilidad/Viajes y Salud Clásico leen sus
reglas privadas desde `data/processed/local-retrieval-rules.json`, relativo
a la raíz de Yini. El registro de páginas físicas y las fuentes locales
también son necesarios para verificar las citas.

1. Recupera el JSON de la custodia privada autorizada y coteja el SHA-256
   con el recibo del candidato.
2. Desde la raíz del repositorio, instala una copia con permisos `0600`.
   Si el destino ya existe, coteja su huella antes de modificarlo. Verifica
   el SHA-256 después de copiar.
3. Comprueba con `git check-ignore -- data/processed/local-retrieval-rules.json`
   que Git ignore el JSON y con `git ls-files -- data/processed/local-retrieval-rules.json`
   que el índice no lo contenga.
4. Con el corpus de la instalación, verifica una consulta por producto
   y su página física. Para probar la ausencia de reglas, usa un entorno
   de prueba aislado. La aplicación se abstiene para los flujos afectados
   si faltan las reglas requeridas o el JSON no se puede validar.

Conserva el archivo y el registro de fuentes en custodia local. Ejecuta
las comprobaciones con un completador inerte y los proveedores desactivados.
