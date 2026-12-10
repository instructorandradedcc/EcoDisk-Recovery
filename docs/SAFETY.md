# Seguridad y alcance

- Trabajar con datos estables, sin aplicaciones que los modifiquen durante la operación. No usar en directorios controlados por terceros durante el escaneo: no protege contra todas las carreras de sustitución de rutas.
- Los enlaces simbólicos y puntos de reanálisis se omiten, incluidos marcadores de nube reconocidos como reparse points.
- No se elimina ni mueve el origen. No se sobrescribe el destino ni los informes existentes.
- El respaldo verifica contenido, no conserva ACL, flujos alternativos NTFS, metadatos completos ni directorios vacíos. No es una imagen de disco.
- Los grupos duplicados son candidatos, no autorización de eliminación. Enlaces duros y compresión impiden inferir espacio físico recuperable.
- Un disco con errores de hardware requiere respaldo prioritario y diagnóstico especializado.
- La versión publicada es una reconstrucción funcional inicial, no los scripts originales ni una certificación de recuperación.
