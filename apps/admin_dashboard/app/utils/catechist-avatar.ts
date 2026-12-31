export const AVATAR_MAX_SOURCE_BYTES = 10 * 1024 * 1024
export const AVATAR_OUTPUT_SIZE = 256
export const AVATAR_JPEG_QUALITY = 0.8
export const AVATAR_JPEG_MEDIA_TYPE = 'image/jpeg'
export const AVATAR_BACKGROUND_COLOR = '#ffffff'
export const AVATAR_MIN_ZOOM = 1
export const AVATAR_MAX_ZOOM = 4
export const AVATAR_ZOOM_STEP = 0.01

const ALLOWED_SOURCE_TYPES = new Set([
  'image/png',
  'image/jpeg',
  'image/jpg'
])

const ALLOWED_SOURCE_EXTENSIONS = new Set([
  '.png',
  '.jpg',
  '.jpeg'
])

export type CatechistAvatarFileError = 'type' | 'size'

function fileExtension(fileName: string): string {
  const dotIndex = fileName.lastIndexOf('.')
  return dotIndex >= 0 ? fileName.slice(dotIndex).toLowerCase() : ''
}

export function validateCatechistAvatarFile(
  file: File
): CatechistAvatarFileError | null {
  const type = file.type.toLowerCase()
  const extension = fileExtension(file.name)
  const typeAllowed = type === ''
    ? ALLOWED_SOURCE_EXTENSIONS.has(extension)
    : ALLOWED_SOURCE_TYPES.has(type)

  if (!typeAllowed) {
    return 'type'
  }

  if (file.size > AVATAR_MAX_SOURCE_BYTES) {
    return 'size'
  }

  return null
}
