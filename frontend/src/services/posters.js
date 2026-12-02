const POSTER_BASE_URL = "https://br-nameless-breeze-bisrtnew.storage.c-5.ap-southeast-1.aws.neon.tech/cinematch-posters/";

export default function getPosterUrl(path) {
  if (!path || !path.startsWith("/posters/")) {
    return null;
  }

  const key = path
    .slice("/posters/".length)
    .split("/")
    .map((part) => encodeURIComponent(part))
    .join("/");

  return `${POSTER_BASE_URL}${key}`;
}
