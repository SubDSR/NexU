import { useEffect, useState } from 'react'
import { Info } from 'lucide-react'
import { districtService, type DistrictCrimeContext } from '../services/district.service'

const MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']

const formatPeriodo = (ym: string): string => {
  const [anio, mes] = ym.split('-')
  return `${MESES[Number(mes) - 1]} ${anio}`
}

const formatNumero = (n: number): string => n.toLocaleString('es-PE')

interface DistrictContextProps {
  district: string
}

/**
 * Dato informativo de denuncias registradas en el distrito. No es una calificación del cuarto:
 * se muestra sin ranking ni colores y aclara sus límites, porque las denuncias se registran donde
 * ocurre el hecho (los distritos comerciales o turísticos salen inflados).
 */
export const DistrictContext = ({ district }: DistrictContextProps) => {
  const [data, setData] = useState<DistrictCrimeContext | null>(null)

  useEffect(() => {
    let activo = true
    setData(null)
    districtService.getCrimeContext(district).then((d) => {
      if (activo) setData(d)
    })
    return () => {
      activo = false
    }
  }, [district])

  if (!data) return null

  return (
    <section aria-labelledby="district-context-title">
      <h2 id="district-context-title" className="mb-2 text-lg font-semibold text-gray-900 dark:text-white">
        Contexto del distrito
      </h2>
      <p className="text-sm leading-relaxed text-gray-700 dark:text-gray-300">
        Entre {formatPeriodo(data.periodFrom)} y {formatPeriodo(data.periodTo)} se registraron{' '}
        <strong>{formatNumero(data.reportedCount)}</strong> denuncias en {data.district} por delitos contra el
        patrimonio y contra la vida, el cuerpo y la salud (<strong>{formatNumero(data.reportedRate)}</strong> por
        cada 100 mil habitantes).
      </p>
      <p className="mt-2 flex gap-2 rounded-xl bg-gray-50 p-3 text-xs leading-relaxed text-gray-600 dark:bg-gray-800 dark:text-gray-400">
        <Info className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
        <span>
          Son denuncias registradas en el distrito, no miden qué tan seguro es este cuarto ni el riesgo de vivir
          aquí. Los distritos con mucho comercio, turismo o tránsito suelen registrar más denuncias, y donde se
          denuncia menos aparecen menos. Fuente: SIDPOL (Ministerio del Interior) y proyección de población{' '}
          {data.populationYear} del INEI.
        </span>
      </p>
    </section>
  )
}
