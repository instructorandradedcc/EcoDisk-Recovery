# EcoDisk Recovery

![Marca personal](logo%20personal.png)

Herramientas de diagnóstico, inventario, detección de duplicados y respaldo verificado, desarrolladas a partir del proceso de recuperación de un computador Windows por Geovanny Andrade.

## Estado / Status
Versión 0.1.0: implementación inicial reconstruida a partir de los procedimientos realizados. No es una copia de los scripts originales del computador. No recupera sectores dañados ni archivos borrados. No elimina archivos ni sigue enlaces o puntos de reanálisis.

## Uso / Usage
Python 3.10+; sin dependencias externas. Windows y Linux.

```powershell
python -m ecodisk scan "D:\Datos" --output inventario.json
python -m ecodisk duplicates "D:\Datos" --output duplicados.json
python -m ecodisk backup "D:\Datos" "E:\Respaldo" --output respaldo.json
python -m unittest discover -s tests -v
```

Seleccione carpetas específicas, nunca una unidad completa sin revisar. Para respaldar, use un destino nuevo, preferiblemente en otro disco físico. Los informes contienen rutas privadas: no los publique. Revise errores y valide un respaldo independiente antes de cualquier limpieza.

English: dependency-free file inventory, SHA-256 duplicate candidates and verified copy to a new destination. No automatic deletion, no symlink traversal, no disk repair. See docs/SAFETY.md.

La imagen de marca personal existente se conserva. Su presencia no concede derechos de reutilización. Licencia del código pendiente de confirmación del titular.
