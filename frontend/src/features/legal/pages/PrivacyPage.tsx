import { LegalLayout, type LegalSection } from '../components/LegalLayout'

const sections: LegalSection[] = [
  {
    title: 'Quién trata tus datos',
    body: (
      <p>NexU es la responsable del tratamiento de los datos personales que entregas en la plataforma, conforme a la Ley N.º 29733, Ley de Protección de Datos Personales, y su reglamento. Esta política explica qué datos usamos, para qué y qué derechos tienes.</p>
    ),
  },
  {
    title: 'Qué datos recopilamos',
    body: (
      <ul>
        <li><strong>Cuenta:</strong> nombre, apellido, correo electrónico, rol (estudiante o propietario) y contraseña. La contraseña se guarda cifrada (hash), nunca en texto legible.</li>
        <li><strong>Perfil (opcional):</strong> teléfono, biografía y foto de avatar.</li>
        <li><strong>Preferencias de convivencia:</strong> horarios, hábitos, universidad y presupuesto, para sugerirte habitaciones y compañeros compatibles.</li>
        <li><strong>Verificación de propietarios:</strong> DNI, propiedad asociada y un enlace opcional a un documento.</li>
        <li><strong>Actividad en la plataforma:</strong> reservas, mensajes del chat, reseñas, favoritos y notificaciones.</li>
        <li><strong>Datos técnicos mínimos:</strong> los necesarios para mantener tu sesión y la seguridad del servicio.</li>
      </ul>
    ),
  },
  {
    title: 'Para qué los usamos',
    body: (
      <ul>
        <li>Crear tu cuenta, iniciar sesión y mantener tu sesión segura.</li>
        <li>Gestionar publicaciones, reservas, mensajes, reseñas y favoritos.</li>
        <li>Calcular la compatibilidad y recomendarte espacios y compañeros.</li>
        <li>Verificar la identidad de los propietarios y mostrar el sello «Verificado».</li>
        <li>Avisarte de lo que pasa con tus reservas y verificaciones.</li>
        <li>Generar métricas agregadas del servicio, sin datos personales.</li>
        <li>Prevenir fraudes y cumplir obligaciones legales.</li>
      </ul>
    ),
  },
  {
    title: 'Con quién los compartimos',
    body: (
      <>
        <ul>
          <li><strong>Con la otra parte de una reserva o conversación,</strong> solo lo necesario: tu nombre y foto. El teléfono y el correo se mantienen ocultos en el chat, y tu correo no se muestra al propietario, hasta que la reserva esté confirmada.</li>
          <li><strong>En tu perfil público</strong> se muestran únicamente tu nombre, foto, biografía, rol y fecha de alta; nunca tu correo, teléfono, preferencias ni DNI.</li>
          <li><strong>Proveedores que nos ayudan a operar</strong> (alojamiento de servidores y base de datos) y, para redactar las explicaciones de compatibilidad, un <strong>servicio de inteligencia artificial</strong> al que enviamos únicamente el nombre de pila del compañero sugerido (o el título de la habitación) y razones generales de compatibilidad. <strong>No enviamos</strong> correo, teléfono, DNI ni mensajes de chat.</li>
          <li><strong>Autoridades,</strong> cuando una ley o una orden válida lo exija.</li>
        </ul>
        <p>No vendemos tus datos personales.</p>
      </>
    ),
  },
  {
    title: 'Tu DNI',
    body: (
      <p>El DNI solo se usa para verificar la identidad del propietario. Lo ve únicamente el equipo de revisión de NexU; tú lo ves enmascarado (solo los últimos 4 dígitos) y nunca se muestra a otros usuarios, ni en tu perfil, ni en tus propiedades.</p>
    ),
  },
  {
    title: 'Datos guardados en tu navegador',
    body: (
      <>
        <p>NexU no usa cookies de seguimiento ni de publicidad. Guarda en tu navegador (almacenamiento local) lo estrictamente necesario para funcionar: tu sesión, tu preferencia de modo oscuro, tus filtros de búsqueda recientes y, si no has iniciado sesión, tus favoritos hasta que los sincronices con tu cuenta.</p>
        <p>Puedes borrarlos cuando quieras desde la configuración de tu navegador; si lo haces tendrás que volver a iniciar sesión.</p>
      </>
    ),
  },
  {
    title: 'Cuánto tiempo los conservamos',
    body: (
      <p>Conservamos tus datos mientras tengas una cuenta activa y el tiempo adicional necesario para cumplir obligaciones legales o atender reclamos sobre reservas. Cuando pidas eliminar tu cuenta, borraremos o anonimizaremos tus datos, salvo los que debamos conservar por ley.</p>
    ),
  },
  {
    title: 'Tus derechos',
    body: (
      <>
        <p>Puedes ejercer, de forma gratuita, tus derechos de <strong>acceso, rectificación, cancelación y oposición</strong> sobre tus datos personales, y retirar tu consentimiento. Puedes corregir muchos de tus datos desde tu perfil. Para el resto, o para pedir la eliminación de tu cuenta, escríbenos al correo de contacto indicado al final de esta página.</p>
        <p>Si consideras que no atendimos bien tu solicitud, puedes acudir a la Autoridad Nacional de Protección de Datos Personales.</p>
      </>
    ),
  },
  {
    title: 'Cómo protegemos tus datos',
    body: (
      <ul>
        <li>Contraseñas cifradas con hash y sesiones firmadas con expiración.</li>
        <li>Acceso por rol: cada usuario solo ve y modifica lo suyo; el panel de revisión es solo para cuentas de administración.</li>
        <li>Ocultamiento de datos de contacto hasta confirmar la reserva.</li>
      </ul>
    ),
  },
  {
    title: 'Menores de edad',
    body: (
      <p>NexU está dirigida a personas mayores de edad. Si crees que un menor creó una cuenta sin autorización de sus representantes, avísanos para eliminarla.</p>
    ),
  },
  {
    title: 'Cambios en esta política',
    body: (
      <p>Si cambiamos cómo tratamos tus datos, actualizaremos esta página con su fecha y, si el cambio es importante, te avisaremos en la plataforma.</p>
    ),
  },
]

export const PrivacyPage = () => (
  <LegalLayout
    title="Política de privacidad"
    intro="Tu información es tuya. Aquí te contamos, en simple, qué datos usa NexU, para qué y cómo puedes controlarlos."
    sections={sections}
    otherLink={{ to: '/terms', label: 'Términos y condiciones' }}
  />
)
