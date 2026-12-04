# NexU API — Referencia de Endpoints

*(Versión: 1.0.0 — Base URL: `http://localhost:8000/api/v1`)*

> Docs interactivos disponibles en `http://localhost:8000/docs` (Swagger UI)
> y `http://localhost:8000/redoc` (ReDoc) cuando el servidor está corriendo.

---

## Convenciones

- **Auth requerida**: enviar `Authorization: Bearer <access_token>` en el header.
- **JSON**: request y response en camelCase (alias automático vía Pydantic).
- **Errores**: `{ "detail": "mensaje" }` con el HTTP status correspondiente.
- **204**: respuestas vacías — no devuelven body.
- **Autorización (403)**: cada usuario solo accede a lo suyo. El `userId`/`tenantId`/`hostId`/`senderId` de la ruta, query o body debe coincidir con el usuario del token; si no, `403 Forbidden`. Los recursos ajenos que no deben revelarse (p. ej. una notificación de otro usuario) responden `404`.

---

## Auth

### POST /auth/login

Autentica un usuario existente.

**Auth requerida:** No

**Request body:**
```json
{
  "email": "ana.garcia@pucp.pe",
  "password": "password123"
}
```

**Response 200:**
```json
{
  "accessToken": "eyJhbGci...",
  "refreshToken": "eyJhbGci...",
  "tokenType": "bearer",
  "user": {
    "id": 1,
    "email": "ana.garcia@pucp.pe",
    "firstName": "Ana",
    "lastName": "García",
    "role": "tenant",
    "avatarUrl": "https://i.pravatar.cc/150?img=47",
    "phone": "+51 987 654 321",
    "bio": "Estudiante de Ingeniería Civil en la PUCP...",
    "createdAt": "2025-03-10",
    "lifestylePreferences": {
      "sleepSchedule": "early",
      "studyHabits": "intense",
      "noiseLevel": "quiet",
      "cleanliness": "strict",
      "guestsPolicy": "occasionally",
      "smokingPolicy": "no",
      "petsPolicy": "no",
      "targetUniversity": "PUCP",
      "maxMonthlyBudget": 800.0
    }
  }
}
```

**Errores:**
- `401 Unauthorized` — email o password incorrectos.

---

### POST /auth/register

Registra un nuevo usuario.

**Auth requerida:** No

**Request body:**
```json
{
  "firstName": "María",
  "lastName": "López",
  "email": "maria.lopez@uni.pe",
  "password": "MiPassword123",
  "role": "tenant"
}
```

**Response 201:** igual a `/auth/login` pero con el nuevo usuario.

**Errores:**
- `400 Bad Request` — role inválido.
- `409 Conflict` — email ya registrado.

---

### POST /auth/refresh

Renueva el access token usando un refresh token.

**Auth requerida:** Sí (refresh token en Bearer header)

**Response 200:**
```json
{
  "accessToken": "eyJhbGci...",
  "tokenType": "bearer"
}
```

**Errores:**
- `401 Unauthorized` — refresh token inválido o expirado.

---

### GET /auth/me

Devuelve el usuario autenticado actual.

**Auth requerida:** Sí

**Response 200:** `AuthUser` (igual al campo `user` de login).

---

## Districts

### GET /districts/{name}/crime-context

Denuncias registradas en un distrito de Lima Metropolitana o el Callao. **Informativo**: no es un indicador de riesgo ni de la seguridad de una propiedad, y por eso no hay ranking, nivel ni filtro de búsqueda asociado.

**Auth requerida:** No

El nombre ignora mayúsculas y tildes (`Jesús María` = `JESUS MARIA`); `Cercado de Lima` equivale a `Lima`.

**Response 200:**

```json
{
  "district": "Miraflores",
  "reportedRate": 8705,
  "reportedCount": 6044,
  "population": 69434,
  "populationYear": 2025,
  "periodFrom": "2024-10",
  "periodTo": "2025-09",
  "includedCrimes": ["Contra el patrimonio", "Contra la vida, el cuerpo y la salud"],
  "source": "SIDPOL - Ministerio del Interior (denuncias) e INEI (poblacion proyectada)"
}
```

`reportedRate` son denuncias por 100 mil habitantes en los últimos 12 meses de la base. **404** si no hay dato para el distrito.

**Límites del dato:** las denuncias se registran donde ocurre el hecho, no donde vive la persona (los distritos comerciales o turísticos salen inflados) y donde se denuncia menos aparecen menos. La población es una proyección del INEI. La tabla se regenera con `python scripts/build_district_context.py <SIDPOL.xlsx> <poblacion_inei.htm>` (las fuentes están enlazadas en el script y no se versionan).

---

## Properties

### GET /properties

Devuelve todas las propiedades activas.

**Auth requerida:** No

**Response 200:** `Property[]`

```json
[
  {
    "id": 1,
    "hostId": 2,
    "title": "Habitación individual cerca de PUCP",
    "roomType": "room",
    "pricePerMonth": 550.0,
    "district": "San Miguel",
    "nearestUniversity": "PUCP",
    "distanceToUniversityMinutes": 10,
    "availabilityStatus": "available",
    "verifiedHost": true,
    "rating": 4.5,
    "reviewsCount": 2,
    ...
  }
]
```

---

### GET /properties/search

Busca propiedades con filtros.

**Auth requerida:** No

**Query params:**

| Param | Tipo | Descripción |
|---|---|---|
| `district` | string | Filtra por distrito (contains, case-insensitive) |
| `roomType` | string | `room` \| `apartment` \| `shared` \| `studio` |
| `nearestUniversity` | string | Código de universidad: `PUCP`, `UNI`, `UPC`, etc. |
| `minPricePerMonth` | float | Precio mínimo mensual en PEN |
| `maxPricePerMonth` | float | Precio máximo mensual en PEN |
| `capacity` | int | Capacidad mínima de personas |
| `amenities` | string[] | IDs de amenities requeridos (AND lógico). Acepta `?amenities=A&amenities=B` y `?amenities=A,B` |
| `query` | string | Busca en title, district, university, description |
| `petsAllowed` | bool | `true` → requiere `PETS_ALLOWED` amenity |
| `quietHours` | bool | `true` → requiere `QUIET_HOURS` amenity |
| `hasWorkspace` | bool | `true` → requiere `WORKSPACE` amenity |
| `maxDistanceMinutes` | int (≥ 1) | Minutos máximos a la universidad más cercana (`distanceToUniversityMinutes <= valor`) |
| `hasSecurity` | bool | `true` → requiere al menos una medida de seguridad: `SECURITY_24H` (vigilancia 24 h), `CCTV` (cámaras) o `SECURE_ENTRANCE` (acceso controlado) |

> **Sobre la seguridad:** `hasSecurity` filtra por las medidas que el propietario declara en la publicación. NexU no dispone de datos de seguridad de la zona (índices de criminalidad, etc.), por lo que no se muestra ni se filtra una «puntuación de zona».

**Ejemplo:** `GET /properties/search?nearestUniversity=PUCP&maxPricePerMonth=700`

**Response 200:** `Property[]`

---

### GET /properties/{id}

Obtiene una propiedad por ID.

**Auth requerida:** No

**Response 200:** `Property`

**Errores:**
- `404 Not Found` — propiedad no encontrada.

---

### POST /properties

Crea una nueva propiedad.

**Auth requerida:** Sí (el `hostId` se toma del token)

**Request body:**
```json
{
  "title": "Mi habitación cerca de la UPC",
  "description": "Descripción larga...",
  "shortDescription": "Resumen corto",
  "roomType": "room",
  "pricePerMonth": 600.0,
  "location": "Av. Primavera 123",
  "district": "Santiago de Surco",
  "lat": -12.1465,
  "lng": -76.9934,
  "images": ["https://..."],
  "amenities": ["WIFI", "WORKSPACE"],
  "capacity": 1,
  "bedrooms": 1,
  "beds": 1,
  "bathrooms": 1,
  "nearestUniversity": "UPC",
  "distanceToUniversityMinutes": 7,
  "availabilityStatus": "available"
}
```

**Response 201:** `Property`

---

### POST /properties/upload-images

Sube imágenes para una propiedad. Acepta `multipart/form-data`.

**Auth requerida:** Sí

**Request:** `files` (lista de archivos de imagen)

**Response 200:**
```json
{
  "urls": [
    "https://nexu-storage-placeholder.local/images/abc123_foto.jpg"
  ]
}
```

> En la implementación actual (memory), las URLs son placeholders. Con S3/GCS, serán URLs reales.

---

### GET /users/{hostId}/properties

Propiedades publicadas por un host específico.

**Auth requerida:** No

**Response 200:** `Property[]`

---

## Bookings

### GET /bookings

Devuelve reservas. Requiere `tenantId` o `hostId` como query param.

**Auth requerida:** Sí

**Query params:**
- `tenantId` (int) — reservas del inquilino
- `hostId` (int) — reservas del propietario

**Ejemplo:** `GET /bookings?tenantId=1`

**Response 200:** `Booking[]`

```json
[
  {
    "id": 1,
    "propertyId": 1,
    "propertyTitle": "Habitación individual cerca de PUCP",
    "propertyImage": "https://images.unsplash.com/...",
    "tenantId": 1,
    "tenantFirstName": "Ana",
    "tenantLastName": "García",
    "tenantEmail": "ana.garcia@pucp.pe",
    "hostId": 2,
    "startMonth": "2026-03",
    "durationMonths": 6,
    "residentCount": 1,
    "pricePerMonth": 550.0,
    "serviceFee": 462.0,
    "totalAmount": 3762.0,
    "currency": "PEN",
    "status": "confirmed",
    "guestMessage": "Hola...",
    "hostNote": null,
    "createdAt": "2026-02-10"
  }
]
```

Los campos `propertyTitle`, `propertyImage`, `tenantFirstName`, `tenantLastName` y `tenantEmail` son enriquecidos en el servicio mediante JOIN con `properties` y `users`. Devuelven `null` si el recurso relacionado no existe. `tenantEmail` además se devuelve `null` hasta que la reserva esté `confirmed` o `completed` (contacto protegido).

**Errores:**
- `400 Bad Request` — ni `tenantId` ni `hostId` provistos.

---

### POST /bookings

Crea una nueva reserva.

**Auth requerida:** Sí

**Request body:**
```json
{
  "propertyId": 1,
  "tenantId": 1,
  "hostId": 2,
  "startMonth": "2026-08",
  "durationMonths": 3,
  "residentCount": 1,
  "currency": "PEN",
  "guestMessage": "Hola, soy estudiante..."
}
```

**Modelo de ingresos:** el estudiante no paga comisión; el propietario paga a NexU una comisión única del 10% por reserva concretada. El servidor calcula los montos a partir del precio de la propiedad y **ignora** `pricePerMonth`, `serviceFee` y `totalAmount` si el cliente los envía (son opcionales):

> `totalAmount = pricePerMonth × durationMonths` (lo que paga el estudiante)
> `serviceFee = totalAmount × 0.10` (comisión de NexU, a cargo del propietario)
> El propietario recibe `totalAmount − serviceFee`.

**Response 201:** `Booking` con `status: "pending"` (es una solicitud: el propietario debe confirmarla). Crea una notificación `new_booking` para el propietario.

**Errores:**
- `403 Forbidden` — `tenantId` distinto del usuario autenticado.
- `404 Not Found` — la propiedad no existe.
- `400 Bad Request` — `hostId` no es el propietario de la propiedad, o el usuario intenta reservar su propia propiedad.

---

### PATCH /bookings/{id}/status

Actualiza el estado de una reserva.

**Auth requerida:** Sí

**Request body:**
```json
{ "status": "cancelled" }
```

Valores válidos: `pending`, `confirmed`, `completed`, `cancelled`

**Permisos:** el propietario de la reserva puede pasarla a cualquier estado (al confirmar, el estudiante recibe una notificación `booking_confirmed`). El estudiante solo puede cancelar la suya. Cualquier otro usuario recibe `403`.

**Response 204** (sin body)

**Errores:**
- `400 Bad Request` — status inválido.
- `403 Forbidden` — sin permiso sobre esta reserva.
- `404 Not Found` — reserva no encontrada.

---

## Reviews

### GET /properties/{id}/reviews

Reseñas de una propiedad. El reviewer's name y avatar se obtienen por JOIN.

**Auth requerida:** No

**Response 200:**
```json
[
  {
    "id": 1,
    "propertyId": 1,
    "bookingId": 1,
    "reviewerId": 1,
    "reviewerFirstName": "Ana",
    "reviewerLastName": "García",
    "reviewerAvatar": "https://i.pravatar.cc/150?img=47",
    "rating": 5,
    "comment": "Excelente habitación...",
    "createdAt": "2026-01-15"
  }
]
```

---

### POST /properties/{id}/reviews

El estudiante reseña una propiedad a partir de una reserva suya **completada**. Una sola reseña por reserva.

**Auth requerida:** Sí

**Request body:**
```json
{ "bookingId": 12, "rating": 5, "comment": "Excelente cuarto, muy tranquilo" }
```

`rating` de 1 a 5; `comment` de 1 a 1000 caracteres.

**Response 201:** `Review` (con nombre y avatar del autor). Crea una notificación `new_review` para el propietario.

**Errores:**
- `400 Bad Request` — la reserva no está `completed`.
- `403 Forbidden` — la reserva no es del usuario autenticado.
- `404 Not Found` — propiedad no encontrada, o la reserva no existe o es de otra propiedad.
- `409 Conflict` — la reserva ya tiene una reseña.
- `422 Unprocessable Entity` — calificación fuera de 1–5 o comentario vacío.

---

### GET /reviews

Reseñas de múltiples propiedades.

**Auth requerida:** No

**Query params:**
- `propertyIds` (string) — IDs separados por coma: `1,2,3`

**Ejemplo:** `GET /reviews?propertyIds=1,2,5`

**Response 200:** `Review[]`

---

## Host Dashboard

### GET /host/stats

Estadísticas del panel de propietario.

**Auth requerida:** Sí

**Query params:**
- `hostId` (int, requerido)

**Response 200:**
```json
{
  "totalBookings": 3,
  "totalRevenue": 15624.0,
  "averageRating": 4.7,
  "averageTicket": 5208.0,
  "totalCommission": 1562.4,
  "netRevenue": 14061.6
}
```

> `totalBookings`: reservas no canceladas
> `totalRevenue`: suma de `totalAmount` de reservas `completed`
> `averageRating`: promedio de todas las reviews de propiedades del host
> `averageTicket`: `totalRevenue / completedBookings`
> `totalCommission`: suma de `serviceFee` (10%) de las reservas completadas · `netRevenue`: `totalRevenue − totalCommission`

---

### GET /host/activity

Últimas 4 reservas del propietario (para `ActivityFeed`).

**Auth requerida:** Sí

**Query params:**
- `hostId` (int, requerido)

**Response 200:** `Booking[]` (máx 4, ordenadas por `createdAt` desc)

Los campos enriquecidos (`propertyTitle`, `propertyImage`, `tenantFirstName`, `tenantLastName`) están siempre presentes, igual que en `GET /bookings`. `tenantEmail` es `null` mientras la reserva no esté `confirmed` o `completed`.

---

## Users

### GET /users/{id}

Devuelve el perfil **público** de un usuario. Usado para mostrar la información del host en la página de detalle de una propiedad.

**Auth requerida:** No

**Privacidad:** no incluye `email`, `phone`, `lifestylePreferences` ni nada sensible. Los datos de contacto solo los ve el propio usuario (`GET /auth/me`) y, para el correo del estudiante, el propietario con la reserva confirmada.

**Response 200:** `PublicUser`

```json
{
  "id": 2,
  "firstName": "Carlos",
  "lastName": "Mendoza",
  "role": "host",
  "avatarUrl": "https://i.pravatar.cc/150?img=52",
  "bio": "Propietario con más de 5 años alquilando habitaciones...",
  "createdAt": "2024-08-20"
}
```

**Errores:**
- `404 Not Found` — usuario no encontrado.

---

### PATCH /users/{id}/profile

Actualiza el perfil público del usuario.

**Auth requerida:** Sí

**Request body:**
```json
{
  "firstName": "Ana",
  "lastName": "García Ríos",
  "phone": "+51 987 654 321",
  "bio": "Estudiante de la PUCP, ciclo 2026-2."
}
```

**Response 200:** `AuthUser`

---

### PATCH /users/{id}/personal-info

Actualiza email y teléfono.

**Auth requerida:** Sí

**Request body:**
```json
{
  "email": "ana.garcia2@pucp.pe",
  "phone": "+51 999 888 777"
}
```

**Response 200:** `AuthUser`

**Errores:**
- `409 Conflict` — email ya usado por otro usuario.

---

### PATCH /users/{id}/preferences

Guarda las preferencias de convivencia del estudiante.

**Auth requerida:** Sí

**Request body:**
```json
{
  "lifestylePreferences": {
    "sleepSchedule": "early",
    "studyHabits": "intense",
    "noiseLevel": "quiet",
    "cleanliness": "strict",
    "guestsPolicy": "occasionally",
    "smokingPolicy": "no",
    "petsPolicy": "no",
    "targetUniversity": "PUCP",
    "maxMonthlyBudget": 800.0
  }
}
```

**Response 200:** `AuthUser` (con `lifestylePreferences` actualizado)

---

### GET /users/{id}/notifications

Notificaciones del usuario.

**Auth requerida:** Sí

**Response 200:**
```json
[
  {
    "id": 1,
    "userId": 2,
    "type": "new_booking",
    "title": "Nueva solicitud de alquiler",
    "message": "Ana García quiere alquilar tu habitación...",
    "read": false,
    "createdAt": "2026-02-10T09:30:00"
  }
]
```

---

### PATCH /notifications/{id}/read

Marca una notificación como leída.

**Auth requerida:** Sí

**Response 204** (sin body)

---

### GET /users/{id}/conversations

Conversaciones del usuario con sus mensajes.

**Auth requerida:** Sí

**Response 200:** `Conversation[]`

```json
[
  {
    "id": 1,
    "propertyId": 1,
    "propertyTitle": "Habitación individual cerca de PUCP",
    "participants": [1, 2],
    "participantsInfo": [
      { "id": 1, "firstName": "Ana", "lastName": "García", "avatarUrl": "https://..." },
      { "id": 2, "firstName": "Carlos", "lastName": "Mendoza", "avatarUrl": "https://..." }
    ],
    "messages": [...],
    "lastMessageAt": "2026-06-20T14:30:00",
    "contactProtected": false
  }
]
```

**Chat protegido:** en conversaciones de una propiedad (estudiante–propietario), los teléfonos (9+ dígitos), correos y enlaces dentro de los mensajes se devuelven reemplazados por marcadores (`[teléfono oculto hasta confirmar la reserva]`, etc.) y `contactProtected` es `true`, **hasta que exista una reserva `confirmed` o `completed` entre ambos para esa propiedad**; entonces se muestran los textos originales. Los chats entre roommates (sin propiedad) no se enmascaran. Es un filtro de mejor esfuerzo: no detecta números escritos con palabras. Aplica también a la respuesta de `POST /conversations/{id}/messages` y de `POST /properties/{id}/contact`.

`participantsInfo` incluye nombre y avatar de cada participante, para que el frontend pueda mostrar el nombre del interlocutor sin un request adicional a `GET /users/{id}`.

---

### POST /conversations/{id}/messages

Envía un mensaje en una conversación.

**Auth requerida:** Sí

**Request body:**
```json
{
  "senderId": 1,
  "text": "Hola, ¿sigue disponible la habitación?"
}
```

**Response 201:** `Message`

**Errores:** `403` si el usuario no participa en la conversación o `senderId` no es el usuario autenticado; `404` si no existe.

---

### POST /properties/{id}/contact

El estudiante escribe al propietario de una propiedad. Crea la conversación (participantes: estudiante y propietario, con `propertyId`) o reutiliza la existente, y añade el mensaje.

**Auth requerida:** Sí

**Request body:**
```json
{ "text": "Hola, ¿sigue disponible? Me gustaría coordinar una visita." }
```

**Response 201:** `Conversation` (con el mensaje incluido)

**Errores:**
- `400 Bad Request` — mensaje vacío, o el usuario es el propietario de la propiedad.
- `404 Not Found` — propiedad no encontrada.

---

## Amenities

### GET /amenities

Catálogo completo de amenidades agrupadas por categoría.

**Auth requerida:** No

**Response 200:**
```json
[
  {
    "title": "Destacados",
    "amenities": [
      { "id": "WIFI", "name": "WiFi de alta velocidad", "icon": "Wifi" },
      { "id": "POOL", "name": "Piscina", "icon": "Waves" }
    ]
  }
]
```

---

## Health

### GET /health

Verificación de estado del servidor.

**Auth requerida:** No

**Response 200:**
```json
{ "status": "ok", "version": "1.0.0" }
```

---

## Favoritos

Los favoritos pertenecen a la cuenta del usuario autenticado (tabla `favorites`). Todos los endpoints requieren sesión.

### GET /favorites

**Response 200:** `number[]` — IDs de propiedades favoritas, en el orden en que se agregaron.

### PUT /favorites/{propertyId}

Agrega la propiedad a favoritos. Es idempotente.

**Response 204:** sin contenido.

**Errores:** `404 Not Found` — la propiedad no existe.

### DELETE /favorites/{propertyId}

Quita la propiedad de favoritos. Si no estaba, no falla.

**Response 204:** sin contenido.

> El frontend guarda los favoritos en el navegador mientras no hay sesión y los sube a la cuenta al iniciar sesión.

---

## Verificación de propietarios

El propietario solicita verificar su identidad (DNI) y una de sus propiedades; el equipo de NexU revisa la solicitud **a mano**. Al aprobarla, todas sus propiedades (y las que publique después) muestran `verifiedHost: true`. La revisión no usa servicios de identidad externos (RENIEC) ni documentos subidos: el DNI se contrasta manualmente y la evidencia es un enlace opcional.

### POST /verifications

**Auth requerida:** Sí (rol `host` o `both`)

```json
{ "dni": "12345678", "propertyId": 9, "evidenceUrl": "https://…", "notes": "Partida registral" }
```

`dni`: exactamente 8 dígitos. `evidenceUrl`: opcional, solo `http(s)`.

**Response 201:** `Verification` con `status: "pending"`. El DNI se devuelve enmascarado (`dniMasked: "••••5678"`).

**Errores:** `403` (no es propietario o la propiedad es de otro), `404` (propiedad inexistente), `409` (ya verificado o ya hay una solicitud en revisión), `422` (DNI o enlace inválidos).

### GET /verifications/me

Solicitudes del usuario autenticado, de la más reciente a la más antigua. `status`: `pending` | `approved` | `rejected`; si fue rechazada, `reviewNote` explica el motivo y el propietario puede volver a solicitar.

### GET /admin/verifications?status=pending

### PATCH /admin/verifications/{id}

Panel interno del equipo. Requiere iniciar sesión con la **cuenta de administrador** (rol `admin`): cualquier otro usuario recibe `403`. El rol se lee de la base de datos en cada petición. Frontend: `/admin/verifications` (el admin entra ahí directamente tras el login).

**Cuenta de administrador:** se crea al arrancar la API a partir de `ADMIN_EMAIL` y `ADMIN_PASSWORD` (mínimo 12 caracteres; ambas o ninguna). Es idempotente (no pisa la contraseña de un admin existente) y **nunca promueve** a un usuario ya registrado con ese correo. No se puede crear un admin por `POST /auth/register` ni cambiar el rol desde el perfil.

`GET` devuelve el DNI completo, el nombre y el correo del propietario. `PATCH` recibe:

```json
{ "decision": "approved" }
{ "decision": "rejected", "note": "El DNI no coincide con el titular" }
```

Rechazar exige `note`. Una solicitud solo se resuelve una vez (`409` si ya fue resuelta). Ambas decisiones notifican al propietario (`verification_approved` / `verification_rejected`).

> **Datos sensibles:** el DNI se guarda en la tabla `verifications` y solo lo expone el panel de revisión; nunca aparece en el perfil público, en las propiedades ni en `/auth/me`.

---

## Métricas

### GET /metrics/pilot

Métricas agregadas del piloto (RF07): cuartos verificados y conversión de chats a reservas cerradas. Solo datos agregados, sin información personal.

**Auth requerida:** Sí

**Response 200:**
```json
{
  "activeRooms": 8,
  "verifiedRooms": 6,
  "verifiedRate": 0.75,
  "chatsStarted": 12,
  "chatsConverted": 3,
  "conversionRate": 0.25,
  "closedBookings": 3,
  "commissionEarned": 1080.0
}
```

> `chatsStarted`: pares estudiante–propiedad con un chat iniciado (los chats entre roommates no cuentan; contactar varias veces la misma propiedad cuenta una vez).
> `chatsConverted`: de esos pares, los que tienen una reserva `confirmed` o `completed`.
> `commissionEarned`: suma de `serviceFee` (10%) de reservas `completed`.
