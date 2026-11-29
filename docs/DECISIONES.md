# Decisiones técnicas

- El backend conserva la estructura existente en `app/` aunque varios documentos
  históricos mencionen `src/`; `backend/app/` es la raíz funcional del código Python.
- La recuperación de contraseña usa códigos HMAC de seis dígitos con vencimiento,
  intento máximo y eliminación al consumirlos.
- Las contraseñas nuevas se almacenan con bcrypt costo 12. Los valores antiguos que
  no sean bcrypt deben migrarse mediante `backend/scripts/migrate_plaintext_passwords.py`.
- La clave SMTP no debe conservarse en archivos versionados ni en copias zip.
- El registro público crea siempre `cliente`; empresa y administrador son creados
  por sus flujos administrativos o scripts directos.
