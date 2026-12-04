import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { CONTACT_EMAIL, LEGAL_LAST_UPDATED } from '../legal.config'

export interface LegalSection {
  title: string
  body: ReactNode
}

interface LegalLayoutProps {
  title: string
  intro: string
  sections: LegalSection[]
  otherLink: { to: string; label: string }
}

export const LegalLayout = ({ title, intro, sections, otherLink }: LegalLayoutProps) => (
  <article className="mx-auto max-w-3xl px-4 py-10">
    <h1 className="text-3xl font-bold text-gray-900 dark:text-white">{title}</h1>
    <p className="mt-1 text-sm text-gray-500">Última actualización: {LEGAL_LAST_UPDATED}</p>
    <p className="mt-4 text-gray-700 dark:text-gray-300">{intro}</p>

    <nav aria-label="Contenido" className="mt-6 rounded-2xl border border-gray-100 bg-gray-50 p-4 dark:border-gray-700 dark:bg-gray-800">
      <ol className="list-decimal space-y-1 pl-5 text-sm">
        {sections.map((s, i) => (
          <li key={s.title}>
            <a href={`#seccion-${i + 1}`} className="text-primary hover:underline">{s.title}</a>
          </li>
        ))}
      </ol>
    </nav>

    <div className="mt-8 flex flex-col gap-8">
      {sections.map((s, i) => (
        <section key={s.title} id={`seccion-${i + 1}`} className="scroll-mt-24">
          <h2 className="mb-2 text-xl font-semibold text-gray-900 dark:text-white">{i + 1}. {s.title}</h2>
          <div className="flex flex-col gap-3 text-gray-700 dark:text-gray-300 [&_ul]:list-disc [&_ul]:space-y-1 [&_ul]:pl-5">
            {s.body}
          </div>
        </section>
      ))}
    </div>

    <footer className="mt-10 border-t border-gray-100 pt-6 text-sm text-gray-600 dark:border-gray-700 dark:text-gray-400">
      {CONTACT_EMAIL && (
        <p>
          ¿Dudas sobre este documento? Escríbenos a{' '}
          <a href={`mailto:${CONTACT_EMAIL}`} className="text-primary hover:underline">{CONTACT_EMAIL}</a>.
        </p>
      )}
      <p className="mt-2">
        Ver también: <Link to={otherLink.to} className="text-primary hover:underline">{otherLink.label}</Link>
      </p>
    </footer>
  </article>
)
