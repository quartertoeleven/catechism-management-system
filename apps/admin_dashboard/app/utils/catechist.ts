export interface CatechistDisplayFields {
  title_name?: string | null
  saint_name?: string | null
  full_name?: string | null
  code?: string | null
}

export function catechistLabel(catechist: CatechistDisplayFields): string {
  const fullName = catechist.full_name ?? ''
  const parts = [
    catechist.title_name,
    catechist.saint_name,
    fullName
  ].filter((part): part is string => Boolean(part?.trim()))
  const label = parts.join(' ')
  return catechist.code ? `${label} (${catechist.code})` : label
}
