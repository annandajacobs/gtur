const BASE_URL = "http://localhost:8000";

export function getImageUrl(foto) {
  if (!foto) return "/placeholder-image.jpg";

  const path = typeof foto === "string" ? foto : (foto.caminho || foto.imagem);

  if (!path) return "/placeholder-image.jpg";

  if (path.startsWith("http://") || path.startsWith("https://")) {
    return path;
  }

  if (path.startsWith("/media/")) {
    return `${BASE_URL}${path}`;
  }

  const clean = path.replace(/^\//, "").replace(/^uploads\//, "");

  return `${BASE_URL}/uploads/${clean}`;
}

export function getImageUrls(fotos = []) {
  return fotos.map(getImageUrl);
}