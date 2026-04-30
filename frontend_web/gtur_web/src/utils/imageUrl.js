const BASE_URL = "http://localhost:8000";

/**
 * Normaliza uma foto retornada pelo LugarSerializer do Django.
 *
 * O serializer retorna fotos como objetos: { id: 1, caminho: "lugares/lazer/foto.webp" }
 * mas também aceita strings por segurança.
 *
 * Sempre retorna: "http://localhost:8000/uploads/lugares/lazer/foto.webp"
 */
export function getImageUrl(foto) {
  if (!foto) return "/placeholder-image.jpg";

  // Extrai o caminho — objeto {id, caminho} ou string direta
  const path = typeof foto === "string" ? foto : (foto.caminho || foto.imagem);

  if (!path) return "/placeholder-image.jpg";

  // Já é URL completa
  if (path.startsWith("http://") || path.startsWith("https://")) {
    return path;
  }

  // Remove barra inicial e prefixo "uploads/" duplicado se houver
  const clean = path.replace(/^\//, "").replace(/^uploads\//, "");

  return `${BASE_URL}/uploads/${clean}`;
}

/**
 * Converte um array de fotos (objetos ou strings) em URLs completas.
 */
export function getImageUrls(fotos = []) {
  return fotos.map(getImageUrl);
}