import { LegalLayout, type LegalSection } from '../components/LegalLayout'

const sections: LegalSection[] = [
  {
    title: 'Qué es NexU',
    body: (
      <>
        <p>NexU es una plataforma que conecta a estudiantes universitarios que buscan alojamiento (<strong>estudiantes</strong>) con personas que ofrecen habitaciones, estudios o departamentos (<strong>propietarios</strong>) en Lima, Perú.</p>
        <p>NexU es un intermediario tecnológico: <strong>no es propietaria de los inmuebles, no es parte del contrato de alquiler</strong> que acuerden estudiante y propietario, y no garantiza el estado, la disponibilidad ni la calidad de las propiedades publicadas. Actualmente el servicio opera en fase piloto y puede cambiar.</p>
      </>
    ),
  },
  {
    title: 'Tu cuenta',
    body: (
      <>
        <p>Para reservar, publicar, chatear o guardar favoritos necesitas una cuenta como estudiante o como propietario. Al crearla declaras que:</p>
        <ul>
          <li>eres mayor de edad y los datos que entregas son verdaderos y actuales;</li>
          <li>mantendrás tu contraseña en reserva y eres responsable de lo que ocurra con tu cuenta;</li>
          <li>usarás una sola cuenta personal, sin suplantar a otras personas.</li>
        </ul>
      </>
    ),
  },
  {
    title: 'Publicaciones de los propietarios',
    body: (
      <>
        <p>Si publicas una propiedad te comprometes a que:</p>
        <ul>
          <li>tienes derecho a ofrecerla (eres propietario o cuentas con autorización);</li>
          <li>la descripción, el precio, las fotos, la ubicación y las reglas de la casa son verídicos;</li>
          <li>mantienes actualizada su disponibilidad.</li>
        </ul>
        <p>NexU puede retirar publicaciones engañosas, duplicadas o que incumplan estos términos.</p>
      </>
    ),
  },
  {
    title: 'Reservas',
    body: (
      <>
        <p>Cuando un estudiante reserva, envía una <strong>solicitud</strong> que queda pendiente hasta que el propietario la confirme o la rechace. El propietario recibe un aviso en la plataforma. La reserva se considera cerrada cuando el propietario la confirma; después puede marcarse como completada o cancelarse.</p>
        <p>Las condiciones del alquiler (entrega, garantía, convivencia, penalidades, etc.) las acuerdan estudiante y propietario entre ellos. NexU no media en disputas ni devuelve montos que las partes se hayan pagado directamente.</p>
      </>
    ),
  },
  {
    title: 'Comisión y pagos',
    body: (
      <>
        <ul>
          <li><strong>Los estudiantes no pagan comisión</strong> por usar NexU ni por reservar: el total de una reserva es el precio mensual publicado por la duración elegida.</li>
          <li>El <strong>propietario paga a NexU una comisión única del 10%</strong> del total de cada reserva concretada.</li>
          <li>En esta fase piloto <strong>NexU no procesa pagos de alquiler dentro de la plataforma</strong>. No te pediremos datos de tarjeta; desconfía de quien lo haga en nombre de NexU.</li>
        </ul>
        <p>Cualquier cambio en la comisión se comunicará con anticipación y no afectará reservas ya confirmadas.</p>
      </>
    ),
  },
  {
    title: 'Chat y protección de contacto',
    body: (
      <>
        <p>La mensajería interna conserva el historial de las conversaciones. Mientras no exista una reserva confirmada entre estudiante y propietario, <strong>los teléfonos, correos y enlaces escritos en el chat se muestran ocultos</strong> para ambos, y el correo del estudiante no se muestra al propietario. Se revelan cuando el propietario confirma la reserva.</p>
        <p>Esta medida protege a ambas partes. No intentes eludirla (por ejemplo, escribiendo los datos con palabras o separados en varios mensajes) para sacar la negociación de la plataforma antes de reservar.</p>
      </>
    ),
  },
  {
    title: 'Verificación de propietarios',
    body: (
      <>
        <p>Un propietario puede solicitar la verificación enviando su DNI y una propiedad suya. El equipo de NexU revisa la solicitud de forma manual y, si la aprueba, sus propiedades muestran el sello «Verificado».</p>
        <p>El sello indica que se revisó la información entregada; <strong>no es una garantía</strong> sobre la conducta del propietario ni sobre el inmueble. Antes de comprometerte, comprueba por tu cuenta lo que sea importante para ti.</p>
      </>
    ),
  },
  {
    title: 'Reseñas',
    body: (
      <>
        <p>Solo el estudiante que completó una reserva puede reseñar esa propiedad, una vez por reserva. Las reseñas deben reflejar tu experiencia real, sin insultos, datos personales de terceros ni publicidad. NexU puede retirar reseñas que incumplan estas reglas.</p>
      </>
    ),
  },
  {
    title: 'Conductas no permitidas',
    body: (
      <>
        <ul>
          <li>Publicar información falsa, suplantar identidades o crear cuentas para engañar.</li>
          <li>Acosar, discriminar o amenazar a otros usuarios.</li>
          <li>Pedir o enviar pagos fuera de las condiciones acordadas con engaño o con fines de estafa.</li>
          <li>Recolectar datos de otros usuarios, automatizar el uso de la plataforma sin permiso o intentar vulnerar su seguridad.</li>
          <li>Usar NexU para fines ilegales.</li>
        </ul>
      </>
    ),
  },
  {
    title: 'Suspensión y cierre de cuentas',
    body: (
      <p>Podemos limitar, suspender o cerrar una cuenta, y retirar contenido, si incumples estos términos o la ley. Puedes dejar de usar NexU cuando quieras y pedir la eliminación de tu cuenta según la Política de Privacidad.</p>
    ),
  },
  {
    title: 'Responsabilidad',
    body: (
      <>
        <p>NexU ofrece la plataforma «tal cual» y hace esfuerzos razonables por mantenerla disponible y segura, pero no garantiza que funcione sin interrupciones ni errores.</p>
        <p>En la medida permitida por la ley, NexU no responde por los acuerdos, pagos, daños o conflictos entre estudiantes y propietarios, ni por la veracidad de la información que publican los usuarios. Nada de lo anterior limita los derechos que la ley peruana te reconoce como consumidor.</p>
      </>
    ),
  },
  {
    title: 'Contenido que publicas',
    body: (
      <p>Conservas los derechos sobre las fotos y textos que publiques. Nos otorgas una licencia limitada, no exclusiva y gratuita para mostrarlos dentro de NexU con el único fin de prestar el servicio.</p>
    ),
  },
  {
    title: 'Cambios y ley aplicable',
    body: (
      <>
        <p>Podemos actualizar estos términos; publicaremos la nueva versión con su fecha y, si el cambio es importante, te avisaremos en la plataforma. Seguir usando NexU después del aviso implica aceptarlos.</p>
        <p>Estos términos se rigen por las leyes de la República del Perú. Las controversias se someterán a los jueces y tribunales de Lima, sin perjuicio de los fueros que la ley reconozca al consumidor.</p>
      </>
    ),
  },
]

export const TermsPage = () => (
  <LegalLayout
    title="Términos y condiciones"
    intro="Estos términos regulan el uso de NexU. Al crear una cuenta o usar la plataforma aceptas lo que sigue; léelos con calma."
    sections={sections}
    otherLink={{ to: '/privacy', label: 'Política de privacidad' }}
  />
)
