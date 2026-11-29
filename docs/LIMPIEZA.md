# Limpieza del proyecto — Fase 1

## Elementos eliminados

| Elemento | Motivo y verificación |
| --- | --- |
| `html_tuevento/` | Prototipo HTML antiguo. La búsqueda en README, backend, frontend, base de datos y scripts no encontró referencias desde la aplicación actual; sus enlaces solo conectaban páginas dentro del propio prototipo. |
| `Frontend/src/pages/ResenasPage.jsx` | Página obsoleta sin importaciones ni carga dinámica. La ruta `/resenas` usa `RutaResenas` definido en `Frontend/src/routes/AppRoutes.jsx`. |
| `package-lock.json` en la raíz | Archivo vacío de dependencias, sin `package.json` raíz. La aplicación frontend mantiene su propio `Frontend/package-lock.json`. |

## Elementos locales conservados y excluidos de Git

- `.env` y `Frontend/.env`: se conservan en este equipo para no interrumpir la configuración local; se retiraron del índice de Git y se ignoran. Se añadieron plantillas sin credenciales en `.env.example` y `Frontend/.env.example`.
- `Frontend/node_modules/`: no se borró del equipo. Se excluyó del índice y se ignora para evitar versionar dependencias instaladas.
- `backend/.coverage`: artefacto local de pruebas; se eliminó después de guardar la copia previa y se ignora.
- `.venv/` y `node_modules/` se conservaron. Las cachés de Python y `Frontend/dist/` se limpiaron después de ejecutar las pruebas y el build. `backend/uploads/` se dejó intacto para no eliminar posibles archivos del usuario.

## Criterio aplicado

No se eliminaron módulos de backend, páginas activas, estilos ni imágenes: el grafo de imports del frontend solo identificó la página obsoleta indicada arriba, y los assets restantes están referenciados. Los scripts SQL históricos se conservaron porque forman parte del historial de migraciones y documentación de base de datos.

La copia previa a la limpieza está fuera del repositorio. Contiene la configuración local original; mantenerla privada y cambiar las credenciales SMTP que hayan estado dentro de ella.
