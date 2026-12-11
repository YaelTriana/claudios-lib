# Orquestación de agentes especialistas

Un orquestador descompone el requerimiento por dominio, delega en agentes especialistas y valida que todos se alineen antes de ensamblar.

**Cuándo usarlo:** Features que cruzan varios dominios (frontend, backend, base de datos, seguridad, devops) y conviene repartir entre especialistas que se validan entre sí.

**Origen:** propia

## Pasos

1. El orquestador recibe el requerimiento y lo descompone por dominio — `app-agents`
2. Definir la arquitectura y contratos entre capas — `app-architecture`
3. Especialistas implementan su parte — `app-database`, `app-backend`, `app-frontend`
4. Auditoría de seguridad cruzada — `app-cybersecurity`
5. Despliegue y entorno — `app-devops`
6. El orquestador valida la alineación y ensambla — `app-agents`

Las skills de cada paso están en `skills/<clase>/<id>/` (ver index.json).
