# Cómo acceder a Neon y publicar en GitHub Pages (para el Grupo 3)

Hay **tres niveles**, de menos a más dependencia de Paul. Los dos primeros no necesitan Neon.

| Nivel | Qué obtienes | Necesitas |
|---|---|---|
| 0. Solo CSV | Panel local con las corridas del repo | Node 18+ |
| 1. Neon propio | Tu base compartible y tu propio sitio | Cuenta gratuita de Neon |
| 2. Neon de Paul | La base común del grupo (proyecto `mute-tooth-92205761`) | Invitación de Paul |

Nunca subas a git un `.env`, una cadena de conexión ni una clave. Se pasan solo por canal privado o como *secrets* de GitHub.

## Nivel 0: sin Neon (funciona hoy)

```bash
cd _Soluciones/Grupo3/ProyectoFinal/reportes
npm install
python3 etl/sincronizar_registro.py     # copia results/registro_corridas.csv
npm run sources:local
npm run dev                             # http://localhost:3000
```

## Nivel 1: tu propio Neon (independiente de Paul)

1. Crea una cuenta gratuita en https://neon.tech y un proyecto (región cualquiera). No pide tarjeta.
2. En el panel, *Connection details* → copia la cadena de conexión **directa** (no la "pooled").
3. Genera el `.env` sin escribir nada a mano:
   ```bash
   cd reportes
   pbpaste | python3 etl/env_desde_url.py        # macOS: la cadena está en el portapapeles
   ```
   (o `DATABASE_URL='postgresql://…' python3 etl/env_desde_url.py`).
4. Carga el registro y prueba:
   ```bash
   pip install -r etl/requirements.txt
   python3 etl/cargar_registro_neon.py --rama production
   npm install && npm run sources && npm run dev
   ```
   La carga **borra y recrea** `public.registro_corridas` en esa base: úsala solo en la tuya o en tu rama de Neon.

## Nivel 2: la base de Paul (proyecto compartido)

Proyecto `mute-tooth-92205761` (organización `org-solitary-smoke-44323309`). Las ramas de Neon **ya están creadas** a partir de `production`:

| Integrante | Rama de Neon |
|---|---|
| Paul (`G3_PGE`) | `g3-pge` |
| Edwin (`G3_OED`) | `g3-oed` |
| Nataly (`G3_NCO`) | `g3-nco` |
| Ronnie (`G3_RAC`) | `g3-rac` |

**Paul invita** (una vez por persona): consola de Neon → organización → *Settings → Members → Invite*, con el correo de cada integrante y rol *Member*.
Cada quien acepta la invitación por correo. (Alternativa sin invitar: nivel 1.)

**Cada integrante**, una vez aceptada la invitación:

```bash
npm i -g neon@latest
neon login                                   # abre el navegador; entra con la cuenta invitada
neon connection-string <tu-rama> --project-id mute-tooth-92205761 | python3 reportes/etl/env_desde_url.py
python3 reportes/etl/cargar_registro_neon.py --rama <tu-rama>     # opcional: recarga el registro en TU rama
cd reportes && npm install && npm run sources && npm run dev
```

Reglas: cada quien trabaja solo en **su** rama (las ramas de Neon son copias baratas e independientes; lo que hagas ahí no afecta a `production`).
`production` la actualiza solo Paul con `cargar_registro_neon.py --rama production` a partir del CSV versionado. Para volver a empezar,
`neon branches reset <tu-rama> --parent --project-id mute-tooth-92205761` la deja igual que `production`.
Si necesitas una rama extra: `neon branches create --project-id mute-tooth-92205761 --name g3-<iniciales>-prueba --parent production`.

## Publicar en GitHub Pages (en el repositorio de Paul, no en el del curso)

El repositorio del curso es compartido por todos los grupos: ahí **no** se activa ningún flujo.

1. Paul crea el repositorio `VirtualZen/MSDS_6004_ProyectoFinal` (su cuenta de GitHub), **público** (GitHub Pages gratuito exige repositorio público: el sitio y los datos del registro serán visibles para cualquiera; el registro no contiene claves).
2. Copia allí la carpeta `reportes/` (con su `package.json` y `package-lock.json`, sin `.env*`, `node_modules/` ni `.neon`) **conservando el nombre `reportes/`** (así el flujo no necesita cambios), y `deploy.yml.ejemplo` como `.github/workflows/deploy.yml`.
3. *Settings → Secrets and variables → Actions → New repository secret*: crea los seis `EVIDENCE_SOURCE__neon__host`, `__database`, `__user`, `__password`, `__port` (5432) y `__ssl` (true).
   Los valores salen del `.env` local (ábrelo tú; no lo pegues en chats). Para el sitio publicado conviene un **rol de solo lectura** (Neon → *Roles* → nuevo rol, y `GRANT SELECT ON ALL TABLES IN SCHEMA public TO <rol>`), no el dueño.
4. *Settings → Pages → Source: GitHub Actions*.
5. `git push` a `main`: el flujo corre `npm run sources` y `npm run build` y publica en `https://virtualzen.github.io/MSDS_6004_ProyectoFinal/`.
6. El sitio vive en la subruta `/MSDS_6004_ProyectoFinal`: en `evidence.config.yaml` define `deployment: basePath: "/MSDS_6004_ProyectoFinal"` antes de publicar (en local, déjalo vacío).

**Sin Neon**: cambia `npm run sources` por `npm run sources:local` en el flujo, no crees secretos y haz commit de `sources/registro/registro_corridas.csv` actualizado (`python3 etl/sincronizar_registro.py`).

**Cómo actualizar el sitio después de nuevas corridas**: `python3 etl/sincronizar_registro.py` (CSV) y/o `python3 etl/cargar_registro_neon.py --rama production` (Neon), luego `git push`.
Para que otros integrantes publiquen, Paul los agrega como colaboradores de `MSDS_6004_ProyectoFinal` (*Settings → Collaborators*) o ellos hacen un *fork* con sus propios secretos y su propio Pages.

## Verificación rápida

| Comprobación | Comando | Esperado |
|---|---|---|
| Orígenes | `npm run sources` | `neon` y `registro` sin error |
| Filas en Neon | `neon connection-string … ` y `select count(*) from registro_corridas` | igual a las filas de `results/registro_corridas.csv` menos el encabezado |
| Sitio | `npm run build` | carpeta `build/` creada |
