export async function api(auth, path, { key, body } = {}) {
  const headers = { Authorization: auth };
  if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    headers["Idempotency-Key"] = key;
  }
  let response;
  try {
    response = await fetch(`/api${path}`, {
      method: body === undefined ? "GET" : "POST",
      credentials: "omit",
      headers,
      body: JSON.stringify(body),
    });
  } catch {
    throw new Error("Connexion indisponible. Réessayez la même action.");
  }
  let data;
  try {
    data = await response.json();
  } catch {
    throw new Error(
      "Réponse du serveur indisponible. Réessayez la même action.",
    );
  }
  if (!response.ok) {
    const message =
      response.status === 403 ? `Accès refusé. ${data.message}` : data.message;
    throw Object.assign(new Error(message), { status: response.status });
  }
  return data;
}
