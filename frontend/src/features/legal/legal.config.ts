/** Fecha de la última revisión de los textos legales. */
export const LEGAL_LAST_UPDATED = '3 de diciembre de 2026'

/**
 * Correo de contacto para soporte y para ejercer derechos sobre datos personales.
 * Se define con VITE_CONTACT_EMAIL; si no está definido no se muestra ningún correo.
 */
export const CONTACT_EMAIL: string | undefined =
  (import.meta.env.VITE_CONTACT_EMAIL as string | undefined)?.trim() || undefined

/**
 * Número de WhatsApp para soporte directo (ej. 51999888777).
 * Se define con VITE_SUPPORT_WHATSAPP; si no está definido no se muestra el botón.
 */
export const SUPPORT_WHATSAPP: string | undefined =
  (import.meta.env.VITE_SUPPORT_WHATSAPP as string | undefined)?.trim() || undefined
